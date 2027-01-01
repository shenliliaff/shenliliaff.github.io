"""Phase 4 unit tests: Colab notebooks validity, NotebookLM monthly exporter, and Cutover/Ops guide."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[2]


def _load_exporter():
    spec = importlib.util.spec_from_file_location(
        "export_notebooklm_pack", REPO_ROOT / "scripts" / "export-notebooklm-pack.py"
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class Phase4ColabAndOpsTest(unittest.TestCase):
    def test_three_colab_notebooks_are_valid_nbformat4_json(self) -> None:
        notebooks = [
            "01_flux_backfill_covers.ipynb",
            "02_tts_whisper_alignment.ipynb",
            "03_clip_visual_dedup.ipynb",
        ]
        for name in notebooks:
            path = REPO_ROOT / "colab" / name
            self.assertTrue(path.is_file(), f"Missing notebook: {path}")
            nb = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(nb.get("nbformat"), 4)
            self.assertGreaterEqual(len(nb.get("cells") or []), 3)

    def test_notebooklm_exporter_packs_real_month_data(self) -> None:
        mod = _load_exporter()
        with tempfile.TemporaryDirectory() as tmp:
            out_md = Path(tmp) / "2026-12-pack.md"
            rc = mod.main(["--month", "2026-12", "--out", str(out_md)])
            self.assertEqual(rc, 0)
            text = out_md.read_text(encoding="utf-8")
            self.assertIn("fengsKB 2026-12 月度溯源素材包", text)
            self.assertIn("一手热点榜单清单", text)
            self.assertIn("博客文章全文汇编", text)
            self.assertGreater(out_md.stat().st_size, 5000)

    def test_cutover_and_oauth_guide_present(self) -> None:
        guide = (REPO_ROOT / "infra" / "phase2.5-cutover-and-ops-guide.md").read_text(encoding="utf-8")
        self.assertIn("split-hot-ranking.py --git-ref origin/main", guide)
        self.assertIn("2027-04-01", guide)
        self.assertIn("PUBLISH APP", guide)
        self.assertIn("sitemap.xml", guide)


if __name__ == "__main__":
    unittest.main()
