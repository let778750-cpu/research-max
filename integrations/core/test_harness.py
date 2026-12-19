"""Unit tests for integrations.core.harness."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import harness as h
else:
    CORE_DIR = Path(__file__).resolve().parent
    if str(CORE_DIR) not in sys.path:
        sys.path.insert(0, str(CORE_DIR))
    import harness as h  # noqa: E402

VALID_BRIEF = """# 核实问题
## 要解决的问题
比较两种方案。
## 已知情况与材料
只有公开汇总数据。
## 请你完成的工作
给出反例与最小判别检查。
## 工作边界
只基于所给公开材料。
## 期望得到的结果
一段结构化结论。
"""


class TestHarnessCore(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.root = Path(self._tmp.name).resolve()

    def test_inside_and_safe_name(self):
        p = h.inside(self.root, "a/b.txt")
        self.assertEqual(p, self.root / "a" / "b.txt")
        for bad in ("../x", "/abs", "D:/x", "a\\b", "a:b", ""):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                h.inside(self.root, bad)
        for bad_name in ("..", "a/b", "CON", "NUL.txt", "trail."):
            with self.subTest(bad_name=bad_name), self.assertRaises(ValueError):
                h.safe_name(bad_name)

    def test_atomic_write_json_and_sha256(self):
        target = self.root / "sub" / "data.json"
        h.write_json(target, {"k": "值", "n": 1})
        self.assertEqual(h.read_json(target), {"k": "值", "n": 1})
        self.assertEqual(h.sha256_file(target), h.sha256_bytes(target.read_bytes()))
        with self.assertRaises(FileExistsError):
            h.atomic_write(target, "dup", exclusive=True)

    def test_load_modes_accepts_seven_and_rejects_duplicates(self):
        modes = h.load_modes()
        self.assertIn("manuscript", modes)
        self.assertGreaterEqual(len(modes), 7)

        dup_tpl = self.root / "dup.md"
        dup_tpl.write_text(
            "<!-- modes:start -->\n- idea | a\n- idea | b\n<!-- modes:end -->\n",
            encoding="utf-8",
        )
        with self.assertRaises(ValueError):
            h.load_modes(dup_tpl)

    def test_check_brief_and_privacy_scan(self):
        self.assertEqual(h.check_brief(VALID_BRIEF), [])
        self.assertTrue(h.check_brief(VALID_BRIEF.replace("一段结构化结论。", "待填")))
        self.assertTrue(h.check_brief("# 缺栏\n## 要解决的问题\nx\n"))
        self.assertTrue(h.check_brief(VALID_BRIEF + ("a" * 130_000)))

        self.assertEqual(h.privacy_scan(VALID_BRIEF), [])
        for leak in (r"C:\secret\a.txt", "user@example.org", "api_key=12345", "sk-abcdefghijklmno"):
            with self.subTest(leak=leak):
                self.assertTrue(h.privacy_scan(leak))

    def test_new_run_record_and_find_runs_dual_layout(self):
        rid, rdir = h.new_run(self.root, "probe_case")
        self.assertTrue(rid.endswith("_probe_case"))
        rec = h.RunRecord(tool="codex", model="gpt-6.3-astra", mode="verify", blind=True, status="prepared")
        rec.save(rdir)
        saved = h.read_json(rdir / "run.json")
        self.assertNotIn("accepted", saved)
        self.assertEqual(saved["status"], "prepared")
        with self.assertRaises(ValueError):
            h.new_run(self.root, "probe_case", run_id=rid)

        # Add legacy run
        leg = self.root / ".research-harness" / "runs" / "legacy01"
        leg.mkdir(parents=True)
        (leg / "receipt.json").write_text(json.dumps({"state": "returned"}), encoding="utf-8")

        runs = h.find_runs(self.root)
        layouts = {r["id"]: r["layout"] for r in runs}
        self.assertEqual(layouts[rid], "new")
        self.assertEqual(layouts["legacy01"], "legacy")


if __name__ == "__main__":
    unittest.main()
