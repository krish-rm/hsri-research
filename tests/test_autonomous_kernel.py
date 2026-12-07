"""Unit tests for Frozen HSRI Autonomous Horizon Kernel, Hash Chain & Sandbox."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

import pytest

from autonomous.kernel.constitution import (
    MAX_TIER_A_DIFF_LINES,
    scan_for_sensitive_content,
    validate_changed_paths,
    validate_diff_budget,
    validate_rule12_tags,
)
from autonomous.kernel.memory import (
    CycleRecord,
    append_cycle_record,
    build_status_summary,
    count_consecutive_verification_failures,
    count_rejection_streak,
    is_circuit_breaker_tripped,
    load_ledger,
    verify_ledger_chain,
)
from autonomous.kernel.quota import (
    GeminiQuotaClient,
    PromptPrivacyError,
    QuotaConfig,
    QuotaExhaustedError,
)
from autonomous.kernel.sandbox import run_in_sandbox
from autonomous.kernel.verifier import verify_cycle
from autonomous.orchestrator import _extract_hypothesis, _parse_skeptic_rejected, get_autonomous_mode, run_daily


class _FakeResponse:
    def __init__(self, status_code: int, payload: Dict[str, Any], headers: Dict[str, str] | None = None):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers or {}
        self.text = json.dumps(payload)

    def json(self) -> Dict[str, Any]:
        return self._payload

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def test_constitution_blocks_protected_empirical_and_kernel_paths():
    protected = [
        "AUDIT.md",
        "DECISIONS.md",
        ".github/workflows/deploy.yml",
        "autonomous/kernel/constitution.py",
        "autonomous/kernel/verifier.py",
        "autonomous/kernel/quota.py",
        "autonomous/kernel/memory.py",
        "autonomous/kernel/sandbox.py",
        "data/country_scores.csv",
        "scripts/sovereignty_engine.py",
        "research/country_profiles/norway.md",
        "tests/test_agents.py",
        "tests/test_kernel_frozen.py",
    ]
    for path in protected:
        res_a = validate_changed_paths([path], tier="A")
        assert not res_a.passed, f"Expected Tier A to block {path}"
        res_b = validate_changed_paths([path], tier="B")
        assert not res_b.passed, f"Expected Tier B to block {path}"


def test_constitution_allows_frontier_tiers():
    res_a = validate_changed_paths(
        ["data/frontier/ledger.jsonl", "research/frontier/dispatch_2026-12-06.md"],
        tier="A",
    )
    assert res_a.passed

    res_b = validate_changed_paths(
        [
            "autonomous/experiments/exp_01.py",
            "autonomous/plugins/shock_01.py",
            "site-astro/src/components/frontier/ObserverPanel.svelte",
            "site-astro/src/pages/frontier.astro",
            "tests/test_autonomous_crucible.py",
        ],
        tier="B",
    )
    assert res_b.passed


def test_rule12_and_sensitive_content_guards():
    assert not validate_rule12_tags("Plain output without marker").passed
    assert validate_rule12_tags("CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\nDetails").passed

    bad_key = "AIza" + "SyDummySecretKeyValue1234567890"
    assert not scan_for_sensitive_content(bad_key).passed
    assert not scan_for_sensitive_content("Mentions intuvara private hardware").passed
    assert scan_for_sensitive_content("Public HSRI telemetry summary").passed
    assert validate_diff_budget(MAX_TIER_A_DIFF_LINES, tier="A").passed
    assert not validate_diff_budget(MAX_TIER_A_DIFF_LINES + 1, tier="A").passed


def test_quota_request_cap_and_429_backoff_abort():
    client = GeminiQuotaClient(
        provider_mode="mock",
        config=QuotaConfig(max_requests_per_run=2, max_input_tokens_per_run=10000, max_output_tokens_per_run=5000),
    )
    client.generate("proposal", "Public system", "Public user")
    client.generate("critique", "Public system", "Public user")
    with pytest.raises(QuotaExhaustedError):
        client.generate("dispatch", "Public system", "Public user")

    sleeps: list[float] = []
    calls = {"n": 0}

    def always_429(*args: Any, **kwargs: Any) -> _FakeResponse:
        calls["n"] += 1
        return _FakeResponse(429, {"error": {"message": "RESOURCE_EXHAUSTED"}}, headers={"Retry-After": "1"})

    live_client = GeminiQuotaClient(
        provider_mode="google",
        api_key="dummy-test-key",
        config=QuotaConfig(
            model="gemini-3.8-flash",
            fallback_model="gemini-3.5-flash-lite",
            max_requests_per_run=5,
            max_retries=2,
            base_backoff_seconds=0.5,
            max_backoff_seconds=2.0,
        ),
        sleep_fn=sleeps.append,
        post_fn=always_429,
    )
    with pytest.raises(QuotaExhaustedError):
        live_client.generate("proposal", "Public system", "Public prompt")
    assert calls["n"] == 3
    assert len(sleeps) == 2
    assert live_client.usage.retries_429 == 3


def test_quota_client_falls_back_on_503_to_secondary_model():
    urls_called: list[str] = []

    def fallback_on_503(url: str, **kwargs: Any) -> _FakeResponse:
        urls_called.append(url)
        if "gemini-3.8-flash" in url:
            return _FakeResponse(503, {"error": {"code": 503, "status": "UNAVAILABLE"}})
        return _FakeResponse(
            200,
            {
                "candidates": [{"content": {"parts": [{"text": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\nOK"}]}}],
                "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 12},
            },
        )

    client = GeminiQuotaClient(
        provider_mode="google",
        api_key="dummy-test-key",
        config=QuotaConfig(
            model="gemini-3.8-flash",
            fallback_model="gemini-3.5-flash-lite",
            max_requests_per_run=7,
            max_retries=2,
            base_backoff_seconds=0.1,
            max_backoff_seconds=0.2,
        ),
        sleep_fn=lambda _: None,
        post_fn=fallback_on_503,
    )
    out = client.generate("proposal", "Public system", "Public prompt")
    assert "OK" in out
    assert client.usage.model == "gemini-3.5-flash-lite"
    assert client.usage.retries_503 == 1
    assert len(urls_called) == 2

    out2 = client.generate("critique", "Public system", "Public prompt")
    assert "OK" in out2
    assert "gemini-3.5-flash-lite" in urls_called[-1]
    assert len(urls_called) == 3


def test_quota_client_uses_low_thinking_and_retries_max_tokens_empty():
    payloads: list[dict[str, Any]] = []

    def empty_then_ok(url: str, **kwargs: Any) -> _FakeResponse:
        payloads.append(kwargs["json"])
        if len(payloads) == 1:
            return _FakeResponse(
                200,
                {
                    "candidates": [{"content": {"parts": [{"text": ""}]}, "finishReason": "MAX_TOKENS"}],
                    "usageMetadata": {"promptTokenCount": 50, "thoughtsTokenCount": 600},
                },
            )
        return _FakeResponse(
            200,
            {
                "candidates": [{"content": {"parts": [{"text": "HYPOTHESIS: Verified"}]}, "finishReason": "STOP"}],
                "usageMetadata": {"promptTokenCount": 50, "candidatesTokenCount": 40, "thoughtsTokenCount": 120},
            },
        )

    client = GeminiQuotaClient(
        provider_mode="google",
        api_key="dummy-test-key",
        config=QuotaConfig(model="gemini-4-hydrogen", max_requests_per_run=8, max_output_tokens_per_run=12000),
        sleep_fn=lambda _: None,
        post_fn=empty_then_ok,
    )
    out = client.generate("proposal", "Public system", "Public prompt", max_output_tokens=600)
    assert out == "HYPOTHESIS: Verified"
    assert payloads[0]["generationConfig"]["thinkingConfig"] == {"thinkingLevel": "low"}
    assert payloads[1]["generationConfig"]["maxOutputTokens"] >= 2048
    assert client.usage.output_tokens_used == 160


def test_quota_client_blocks_private_prompts_before_network():
    def fail_if_called(*args: Any, **kwargs: Any) -> _FakeResponse:
        raise AssertionError("Network should never be called for private prompts")

    client = GeminiQuotaClient(
        provider_mode="google",
        api_key="dummy-test-key",
        post_fn=fail_if_called,
    )
    with pytest.raises(PromptPrivacyError):
        client.generate("proposal", "Public system", "Leak intuquant trading secret")


def test_circuit_breaker_excludes_quota_and_tracks_stagnation_streak():
    records = [
        CycleRecord("1", "t1", "2026-12-01", "active", "Track A", "A", "h1", "m1", verdict="REJECTED", rejection_category="verification_failed"),
        CycleRecord("2", "t2", "2026-12-02", "active", "Track A", "A", "h2", "m2", verdict="REJECTED", rejection_category="quota_exhausted"),
        CycleRecord("3", "t3", "2026-12-03", "active", "Track A", "A", "h3", "m3", verdict="REJECTED", rejection_category="verification_failed"),
    ]
    assert count_consecutive_verification_failures(records) == 2
    assert not is_circuit_breaker_tripped(records)

    records.append(
        CycleRecord("4", "t4", "2026-12-04", "active", "Track A", "A", "h4", "m4", verdict="REJECTED", rejection_category="constitution_violation")
    )
    assert count_consecutive_verification_failures(records) == 3
    assert is_circuit_breaker_tripped(records)

    records.append(
        CycleRecord("5", "t5", "2026-12-05", "active", "Track A", "A", "h5", "m5", verdict="ACCEPTED", rejection_category="none")
    )
    assert count_consecutive_verification_failures(records) == 0
    assert not is_circuit_breaker_tripped(records)


def test_ledger_hash_chain_detects_tampering(tmp_path: Path):
    ledger = tmp_path / "ledger.jsonl"
    status = tmp_path / "status.json"

    append_cycle_record(
        CycleRecord("C1", "t1", "2026-12-06", "active", "Track A", "A", "h1", "m1", verdict="ACCEPTED"),
        ledger_path=ledger,
        status_path=status,
        configured_mode="active",
    )
    summary = append_cycle_record(
        CycleRecord("C2", "t2", "2026-12-07", "active", "Track A", "A", "h2", "m2", verdict="ACCEPTED"),
        ledger_path=ledger,
        status_path=status,
        configured_mode="active",
    )
    assert summary["ledger_chain_valid"] is True

    recs = load_ledger(ledger)
    ok, errs = verify_ledger_chain(recs)
    assert ok and not errs

    # Tamper with hypothesis on entry 0
    recs[0].hypothesis = "TAMPERED"
    ok_bad, errs_bad = verify_ledger_chain(recs)
    assert not ok_bad
    assert len(errs_bad) >= 1


def test_orchestrator_modes_and_quota_abort_logging(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("HSRI_AUTONOMOUS_MODE", raising=False)
    assert get_autonomous_mode() == "dry_run"

    ledger = tmp_path / "data" / "frontier" / "ledger.jsonl"
    status = tmp_path / "data" / "frontier" / "status.json"
    latest = tmp_path / "data" / "frontier" / "latest_cycle.json"
    research_dir = tmp_path / "research" / "frontier"

    dry_rec = run_daily(
        mode="dry_run",
        provider_mode="mock",
        ledger_path=ledger,
        status_path=status,
        latest_cycle_path=latest,
        research_dir=research_dir,
        repo_root=tmp_path,
    )
    assert dry_rec.verdict == "DRY_RUN"
    assert not ledger.exists()

    active_rec = run_daily(
        mode="active",
        provider_mode="mock",
        ledger_path=ledger,
        status_path=status,
        latest_cycle_path=latest,
        research_dir=research_dir,
        repo_root=tmp_path,
    )
    assert active_rec.verdict == "ACCEPTED"
    loaded = load_ledger(ledger)
    assert len(loaded) == 1
    ok, _ = verify_ledger_chain(loaded)
    assert ok

    tight_client = GeminiQuotaClient(
        provider_mode="mock",
        config=QuotaConfig(max_requests_per_run=1),
    )
    quota_rec = run_daily(
        mode="active",
        client=tight_client,
        ledger_path=ledger,
        status_path=status,
        latest_cycle_path=latest,
        research_dir=research_dir,
        repo_root=tmp_path,
    )
    assert quota_rec.verdict == "REJECTED"
    assert quota_rec.rejection_category == "quota_exhausted"
    loaded2 = load_ledger(ledger)
    assert len(loaded2) == 2
    summary = build_status_summary(loaded2, configured_mode="active")
    assert summary["rejected_quota_count"] == 1
    assert summary["consecutive_verification_failures"] == 0
    assert summary["ledger_chain_valid"] is True
    assert not summary["circuit_breaker_tripped"]


def test_verifier_catches_constitution_and_passes_clean_frontier():
    bad = verify_cycle(
        changed_paths=["data/country_scores.csv"],
        generated_texts={"doc": "No rule 12 tag"},
        tier="A",
    )
    assert not bad.passed
    assert bad.rejection_category == "constitution_violation"

    good = verify_cycle(
        changed_paths=["data/frontier/ledger.jsonl"],
        generated_texts={"doc": "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT\nClean hypothesis."},
        tier="A",
        diff_lines=20,
    )
    assert good.passed
    assert good.rejection_category == "none"


def test_extract_hypothesis_handles_markdown_headings():
    md_block = "**Hypothesis:**\nCoupled financial clearing shocks compress T_half below 10h.\n"
    assert _extract_hypothesis(md_block) == "Coupled financial clearing shocks compress T_half below 10h."
    inline_block = "### HYPOTHESIS: Grid failure dominates at hour 6."
    assert _extract_hypothesis(inline_block) == "Grid failure dominates at hour 6."

    long_words = "HYPOTHESIS: " + (" ".join(["sovereignty"] * 70))
    extracted = _extract_hypothesis(long_words)
    assert len(extracted) <= 600
    assert extracted.endswith("...")
    assert not extracted[:-3].endswith("sovereignt")


def test_skeptic_rejection_stagnation_streak_without_tripping_breaker():
    assert _parse_skeptic_rejected("**Verdict:** REJECT. Unsupported claim.")
    assert _parse_skeptic_rejected("VERDICT: REJECTED")
    assert not _parse_skeptic_rejected("Verdict: APPROVE")
    assert not _parse_skeptic_rejected("CRITIQUE VERDICT: BOUNDED_PASS")

    records = [
        CycleRecord("1", "t1", "2026-12-01", "active", "Track A", "A", "h1", "m1", verdict="REJECTED", rejection_category="skeptic_rejected"),
        CycleRecord("2", "t2", "2026-12-02", "active", "Track A", "A", "h2", "m2", verdict="REJECTED", rejection_category="skeptic_rejected"),
        CycleRecord("3", "t3", "2026-12-03", "active", "Track A", "A", "h3", "m3", verdict="REJECTED", rejection_category="skeptic_rejected"),
    ]
    assert count_consecutive_verification_failures(records) == 0
    assert not is_circuit_breaker_tripped(records)
    assert count_rejection_streak(records) == 3
    summary = build_status_summary(records, configured_mode="active")
    assert summary["rejected_skeptic_count"] == 3
    assert summary["stagnation_warning"] is True


def test_sandbox_strips_env_and_blocks_network(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "secret-should-not-leak")
    res_env = run_in_sandbox(
        "import os\nassert 'GOOGLE_API_KEY' not in os.environ\nprint(json.dumps({'ok': True}))",
        timeout_seconds=10,
    )
    assert res_env.passed
    assert res_env.parsed_json == {"ok": True}

    res_net = run_in_sandbox(
        "import socket\nsocket.socket()\n",
        timeout_seconds=10,
    )
    assert not res_net.passed
    assert "Network access is disabled" in res_net.stderr
