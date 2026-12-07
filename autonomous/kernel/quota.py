"""Google Gemini Free-Tier Quota Guard, Token Accounting, and 429/503 Backoff (Frozen Kernel)."""

from __future__ import annotations

import logging
import os
import random
import time
from dataclasses import asdict, dataclass
from typing import Any, Callable, Dict, Optional

import requests

from autonomous.kernel.constitution import audit_prompt_inputs
from hsri_agents.config import DEFAULT_MODELS

logger = logging.getLogger("autonomous.kernel.quota")

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_GEMINI_MODEL = os.getenv("HSRI_GEMINI_MODEL", DEFAULT_MODELS.get("google", "gemini-3.8-flash"))
DEFAULT_FALLBACK_MODEL = os.getenv("HSRI_GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")


class QuotaExhaustedError(RuntimeError):
    """Raised when per-run quota caps are reached or Google API returns persistent 429/503."""


class PromptPrivacyError(ValueError):
    """Raised when a prompt fails the public-inputs-only constitutional audit."""


@dataclass(frozen=True)
class QuotaConfig:
    """Quota budget and backoff settings for free-tier Gemini execution."""

    model: str = DEFAULT_GEMINI_MODEL
    fallback_model: str = DEFAULT_FALLBACK_MODEL
    max_requests_per_run: int = 8
    max_input_tokens_per_run: int = 25000
    max_output_tokens_per_run: int = 12000
    max_retries: int = 3
    base_backoff_seconds: float = 2.0
    max_backoff_seconds: float = 30.0
    request_timeout_seconds: int = 30

    @classmethod
    def from_env(cls) -> "QuotaConfig":
        """Build QuotaConfig using environment variable overrides when present."""
        return cls(
            model=os.getenv("HSRI_GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL,
            fallback_model=os.getenv("HSRI_GEMINI_FALLBACK_MODEL", DEFAULT_FALLBACK_MODEL).strip(),
            max_requests_per_run=int(os.getenv("HSRI_MAX_REQUESTS_PER_RUN", "8")),
            max_input_tokens_per_run=int(os.getenv("HSRI_MAX_INPUT_TOKENS", "25000")),
            max_output_tokens_per_run=int(os.getenv("HSRI_MAX_OUTPUT_TOKENS", "12000")),
            max_retries=int(os.getenv("HSRI_GEMINI_MAX_RETRIES", "3")),
            base_backoff_seconds=float(os.getenv("HSRI_GEMINI_BACKOFF_BASE", "2.0")),
            max_backoff_seconds=float(os.getenv("HSRI_GEMINI_BACKOFF_MAX", "30.0")),
        )


@dataclass
class QuotaUsage:
    """Mutable per-run request and token usage counters."""

    model: str
    requests_used: int = 0
    input_tokens_used: int = 0
    output_tokens_used: int = 0
    retries_429: int = 0
    retries_503: int = 0

    def to_dict(self) -> Dict[str, object]:
        """Serialize quota usage for ledger persistence."""
        return asdict(self)


def estimate_tokens(text: str) -> int:
    """Conservative ~4 chars/token estimate used for pre-flight budget checks and mock runs."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


def _get_google_api_key() -> Optional[str]:
    """Read Google AI Studio API key from environment (`GOOGLE_API_KEY` primary)."""
    return os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")


class GeminiQuotaClient:
    """Single-provider Gemini client with strict per-run request/token caps and 429/503 backoff."""

    def __init__(
        self,
        provider_mode: str = "mock",
        config: Optional[QuotaConfig] = None,
        api_key: Optional[str] = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        post_fn: Callable[..., requests.Response] = requests.post,
    ):
        mode = provider_mode.lower().strip()
        if mode not in ("mock", "google"):
            raise ValueError(f"Unsupported provider_mode '{provider_mode}'. Expected 'mock' or 'google'.")

        self.provider_mode = mode
        self.config = config or QuotaConfig.from_env()
        self.api_key = api_key if api_key is not None else _get_google_api_key()
        self.sleep_fn = sleep_fn
        self.post_fn = post_fn
        self._active_model = self.config.model
        self.usage = QuotaUsage(model=self._active_model if mode == "google" else "mock-frontier-engine")

        if self.provider_mode == "google" and not self.api_key:
            raise RuntimeError(
                "Missing GOOGLE_API_KEY for live Gemini execution. "
                "Add GOOGLE_API_KEY to environment/GitHub Secrets or run in mock mode."
            )

    def _preflight_budget_check(self, system_prompt: str, user_prompt: str, max_output_tokens: int) -> int:
        """Enforce public-inputs-only audit and per-run request/token caps before making a call."""
        combined_prompt = f"{system_prompt}\n\n{user_prompt}"
        audit = audit_prompt_inputs(combined_prompt)
        if not audit.passed:
            raise PromptPrivacyError("; ".join(audit.violations))

        if self.usage.requests_used >= self.config.max_requests_per_run:
            raise QuotaExhaustedError(
                f"Per-run request cap reached ({self.usage.requests_used}/{self.config.max_requests_per_run})."
            )

        est_in = estimate_tokens(combined_prompt)
        if self.usage.input_tokens_used + est_in > self.config.max_input_tokens_per_run:
            raise QuotaExhaustedError(
                f"Per-run input token cap would be exceeded "
                f"({self.usage.input_tokens_used + est_in}/{self.config.max_input_tokens_per_run})."
            )

        if self.usage.output_tokens_used >= self.config.max_output_tokens_per_run:
            raise QuotaExhaustedError(
                f"Per-run output token cap reached "
                f"({self.usage.output_tokens_used}/{self.config.max_output_tokens_per_run})."
            )

        remaining_out = self.config.max_output_tokens_per_run - self.usage.output_tokens_used
        return min(max_output_tokens, remaining_out)

    def generate(
        self,
        role: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 1200,
    ) -> str:
        """Execute a bounded LLM call under request/token caps and 429/503 exponential backoff."""
        capped_output_tokens = self._preflight_budget_check(system_prompt, user_prompt, max_output_tokens)

        if self.provider_mode == "mock":
            return self._mock_generate(role, system_prompt, user_prompt, capped_output_tokens)

        return self._call_google(system_prompt, user_prompt, temperature, capped_output_tokens)

    def _compute_backoff(self, attempt: int, retry_after_header: Optional[str]) -> float:
        """Compute jittered exponential backoff duration, respecting Retry-After when numeric."""
        if retry_after_header:
            try:
                parsed = float(retry_after_header.strip())
                if parsed > 0:
                    return min(parsed, self.config.max_backoff_seconds)
            except ValueError:
                pass
        raw = self.config.base_backoff_seconds * (2 ** attempt)
        jitter = random.uniform(0.0, 0.5)
        return min(self.config.max_backoff_seconds, raw + jitter)

    def _maybe_switch_to_fallback(self, reason: str) -> None:
        """Persistently switch this client run to fallback_model if available."""
        if self.config.fallback_model and self._active_model != self.config.fallback_model:
            logger.warning(
                "Gemini model '%s' failed (%s); switching sticky run model to fallback '%s'.",
                self._active_model,
                reason,
                self.config.fallback_model,
            )
            self._active_model = self.config.fallback_model
            self.usage.model = self._active_model

    def _build_payload(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_output_tokens: int,
        include_thinking_config: bool = True,
    ) -> Dict[str, Any]:
        """Build Gemini generateContent payload with low thinkingLevel for Gemini 4 models."""
        gen_cfg: Dict[str, Any] = {
            "temperature": temperature,
            "maxOutputTokens": max_output_tokens,
        }
        if include_thinking_config and self._active_model.startswith("gemini-4"):
            gen_cfg["thinkingConfig"] = {"thinkingLevel": "low"}
        return {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": gen_cfg,
        }

    def _call_google(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float,
        max_output_tokens: int,
    ) -> str:
        """Call Google AI Studio generateContent API with 429/503 backoff and sticky fallback."""
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key or "",
        }

        last_error: Optional[str] = None
        use_thinking_cfg = True
        for attempt in range(self.config.max_retries + 1):
            if self.usage.requests_used >= self.config.max_requests_per_run:
                raise QuotaExhaustedError(
                    f"Per-run request cap reached ({self.usage.requests_used}/{self.config.max_requests_per_run})."
                )
            url = f"{GEMINI_API_BASE}/{self._active_model}:generateContent"
            payload = self._build_payload(
                system_prompt,
                user_prompt,
                temperature,
                max_output_tokens,
                include_thinking_config=use_thinking_cfg,
            )
            self.usage.requests_used += 1
            try:
                resp = self.post_fn(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.config.request_timeout_seconds,
                )
            except requests.RequestException as exc:
                last_error = f"Network error calling Gemini API: {exc}"
                if attempt < self.config.max_retries:
                    self._maybe_switch_to_fallback("network_error")
                    self.sleep_fn(self._compute_backoff(attempt, None))
                    continue
                raise RuntimeError(last_error) from exc

            if resp.status_code == 400 and use_thinking_cfg and "thinking" in resp.text.lower():
                use_thinking_cfg = False
                last_error = f"HTTP 400 thinkingConfig rejected ({resp.text[:150]})"
                continue

            if resp.status_code in (429, 503, 404):
                if resp.status_code == 429:
                    self.usage.retries_429 += 1
                elif resp.status_code == 503:
                    self.usage.retries_503 += 1
                last_error = f"HTTP {resp.status_code} from Gemini API ({resp.text[:200]})"
                if attempt < self.config.max_retries:
                    self._maybe_switch_to_fallback(f"HTTP {resp.status_code}")
                    delay = self._compute_backoff(attempt, resp.headers.get("Retry-After"))
                    logger.warning("Gemini transient status (%s). Backing off %.2fs.", resp.status_code, delay)
                    self.sleep_fn(delay)
                    continue
                raise QuotaExhaustedError(f"Gemini quota exhausted after {attempt + 1} attempts: {last_error}")

            if resp.status_code >= 400:
                body_lower = resp.text.lower()
                if "resource_exhausted" in body_lower or "quota" in body_lower:
                    raise QuotaExhaustedError(f"Gemini quota exhausted ({resp.status_code}): {resp.text[:250]}")
                resp.raise_for_status()

            data = resp.json()
            usage_meta = data.get("usageMetadata", {})
            in_tok = int(usage_meta.get("promptTokenCount") or estimate_tokens(f"{system_prompt}\n\n{user_prompt}"))
            cand_tok = int(usage_meta.get("candidatesTokenCount") or 0)
            thought_tok = int(usage_meta.get("thoughtsTokenCount") or 0)
            out_tok = cand_tok + thought_tok

            candidates = data.get("candidates", [])
            if not candidates:
                raise ValueError(f"Gemini API returned no candidates: {data}")
            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(part.get("text", "") for part in parts).strip()
            if not text:
                finish_reason = candidates[0].get("finishReason", "")
                if finish_reason == "MAX_TOKENS" and attempt < self.config.max_retries:
                    max_output_tokens = min(
                        self.config.max_output_tokens_per_run - self.usage.output_tokens_used,
                        max(max_output_tokens * 2, 2048),
                    )
                    logger.warning(
                        "Gemini returned empty text at MAX_TOKENS on '%s'; retrying with maxOutputTokens=%s.",
                        self._active_model,
                        max_output_tokens,
                    )
                    continue
                raise ValueError(f"Gemini API returned empty text payload: {data}")

            if out_tok == 0:
                out_tok = estimate_tokens(text)

            self.usage.model = self._active_model
            self.usage.input_tokens_used += in_tok
            self.usage.output_tokens_used += out_tok
            return text

        raise QuotaExhaustedError(last_error or "Gemini quota exhausted.")

    def _mock_generate(
        self,
        role: str,
        system_prompt: str,
        user_prompt: str,
        max_output_tokens: int,
    ) -> str:
        """Deterministic offline generator for mock tests and local dry runs."""
        self.usage.requests_used += 1
        in_tok = estimate_tokens(f"{system_prompt}\n\n{user_prompt}")

        role_key = role.lower().strip()
        if role_key == "proposal":
            text = (
                "HYPOTHESIS: Coupled financial-clearing and grid-telemetry interruptions "
                "produce super-linear collapse in Archetype B decoupling half-life when "
                "triggered within a 6-hour window.\n"
                "TRACK: Track A (Crucible Co-Evolution)\n"
                "METRIC: Delta T_half (hours) and Leontief floor collapse step."
            )
        elif role_key == "critique":
            text = (
                "CRITIQUE VERDICT: BOUNDED_PASS\n"
                "CHECK: Hypothesis makes no empirical country-score claim and remains strictly "
                "scoped to synthetic simulation crucibles under Rule 12.\n"
                "REQUIREMENT: Report exact baseline vs. perturbed parameter bounds and retain any "
                "null/negative results in the frontier ledger."
            )
        else:
            text = (
                "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\n\n"
                "## Frontier Daily Dispatch\n"
                "- **Signal Observed:** Telemetry wedge and prior frontier ledger baseline verified.\n"
                "- **Hypothesis Tested:** Coupled multi-sector cascade sensitivity under bounded decoupling.\n"
                "- **Outcome:** Baseline kernel verification cycle completed cleanly under quota budget."
            )

        out_tok = min(max_output_tokens, estimate_tokens(text))
        self.usage.input_tokens_used += in_tok
        self.usage.output_tokens_used += out_tok
        return text
