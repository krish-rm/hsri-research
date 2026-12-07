"""Tests for Phase 4 /frontier/ Autonomous Horizon UI & Phase 5 Workflow."""

from __future__ import annotations

from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def test_frontier_page_and_component_exist_with_boundary_and_graveyard():
    page_path = REPO_ROOT / "site-astro" / "src" / "pages" / "frontier.astro"
    comp_path = REPO_ROOT / "site-astro" / "src" / "components" / "frontier" / "AutonomousHorizon.svelte"
    assert page_path.exists()
    assert comp_path.exists()

    page_text = page_path.read_text(encoding="utf-8")
    comp_text = comp_path.read_text(encoding="utf-8")

    assert "Autonomous Horizon" in page_text
    assert "CLASS: AUTONOMOUS_RECURSIVE_OUTPUT" in comp_text
    assert "Epistemic Boundary" in comp_text
    assert "Mutation Graveyard" in comp_text
    assert "Pure-Python Crucible Trajectory" in comp_text
    assert "Humanity Readiness Guide" in comp_text
    assert "Self-Play League" in comp_text


def test_autonomous_workflow_defaults_to_dry_run_and_excludes_auto_merge():
    wf_path = REPO_ROOT / ".github" / "workflows" / "autonomous-horizon.yml"
    assert wf_path.exists()
    text = wf_path.read_text(encoding="utf-8")
    assert "GOOGLE_API_KEY" in text
    assert "dry_run" in text
    assert "auto-merge" not in text.lower()
    assert "HSRI Autonomous Horizon" in (REPO_ROOT / ".github" / "workflows" / "deploy.yml").read_text(encoding="utf-8")
