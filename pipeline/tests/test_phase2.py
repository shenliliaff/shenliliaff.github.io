"""Phase 2 unit tests: unified .agents/ rules presence and 7-gate hot-ranking PR evaluator."""

from __future__ import annotations

import importlib.util
from pathlib import Path
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]


def _load_gates_mod():
    spec = importlib.util.spec_from_file_location("check_hot_pr_gates", REPO_ROOT / "scripts" / "check-hot-pr-gates.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class Phase2RulesAndGatesTest(unittest.TestCase):
    def test_unified_agents_rules_and_automations_exist(self) -> None:
        required = [
            REPO_ROOT / ".agents" / "rules" / "00-core-safety.md",
            REPO_ROOT / ".agents" / "rules" / "10-editorial-and-hot.md",
            REPO_ROOT / ".agents" / "rules" / "20-video-and-delivery.md",
            REPO_ROOT / ".agents" / "automations" / "morning-brief.md",
            REPO_ROOT / ".agents" / "automations" / "evening-brief.md",
            REPO_ROOT / ".agents" / "automations" / "monthly-review.md",
            REPO_ROOT / ".agents" / "automations" / "SETUP-CLOUD-AUTOMATIONS.md",
            REPO_ROOT / ".github" / "workflows" / "hot-ranking-automerge.yml",
        ]
        for path in required:
            self.assertTrue(path.is_file(), f"Missing Phase 2 file: {path}")

    def test_knowledge_md_includes_prepare_hot_and_monthly_json(self) -> None:
        text = (REPO_ROOT / ".github" / "jarvis" / "knowledge.md").read_text(encoding="utf-8")
        self.assertIn("data/hot/", text)
        self.assertIn("prepare-hot.mjs", text)
        self.assertIn(".agents/rules/", text)

    def test_pr_gate_accepts_hot_only_allowlisted_same_repo(self) -> None:
        gates = _load_gates_mod()
        ok, reasons = gates.evaluate_pr_scope(
            changed_files=["data/hot/2027-01.json"],
            author="shenliliaff",
            same_repo=True,
        )
        self.assertTrue(ok)
        self.assertEqual(reasons, [])

    def test_pr_gate_rejects_fork_untrusted_author_and_mixed_files(self) -> None:
        gates = _load_gates_mod()
        # External fork rejected
        ok_fork, r_fork = gates.evaluate_pr_scope(["data/hot/2027-01.json"], "shenliliaff", same_repo=False)
        self.assertFalse(ok_fork)
        self.assertTrue(any("fork" in r for r in r_fork))

        # Untrusted author rejected
        ok_auth, r_auth = gates.evaluate_pr_scope(["data/hot/2027-01.json"], "random-user", same_repo=True)
        self.assertFalse(ok_auth)
        self.assertTrue(any("allowlist" in r for r in r_auth))

        # Mixed article + hot PR rejected from auto-merge
        ok_mix, r_mix = gates.evaluate_pr_scope(
            ["data/hot/2027-01.json", "docs/blog/2027-01-02-demo.md"],
            "shenliliaff",
            same_repo=True,
        )
        self.assertFalse(ok_mix)
        self.assertTrue(any("outside data/hot/YYYY-MM.json" in r for r in r_mix))

        # Protected workflow modification rejected
        ok_wf, _ = gates.evaluate_pr_scope(
            [".github/workflows/main.yml"],
            "shenliliaff",
            same_repo=True,
        )
        self.assertFalse(ok_wf)


if __name__ == "__main__":
    unittest.main()
