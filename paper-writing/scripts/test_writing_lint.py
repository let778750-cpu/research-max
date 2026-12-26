"""Synthetic paired outcomes. No external tools or project data."""
import sys
from pathlib import Path
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import writing_lint as lint


class ResultChecks(unittest.TestCase):
    def test_parity_and_source(self):
        with tempfile.TemporaryDirectory() as tmp:
            original, edited, data = [Path(tmp) / f for f in ("a.md", "b.md", "rows.csv")]
            data.write_text("x,y\n1,1\n0,1\n0,0\n0,0\n", encoding="utf-8")
            text = "基线为 1/4（25%），方法乙为 2/4（50%），高出 25 个百分点。另有 2 个参照。"
            original.write_text(text, encoding="utf-8")
            for draft, ok in [(text.replace("高出", "增加了"), True),
                              (text.replace("2/4", "1/4"), False),
                              (text.replace("高出", "低了"), False)]:
                edited.write_text(draft, encoding="utf-8")
                self.assertEqual(lint.cmd_parity(original, edited)["判定"] == "通过", ok)
                result = lint.cmd_rates(edited, data, "基线=x", "方法乙=y")
                self.assertEqual(result["判定"], "通过" if ok else "失败")

            for change, verdict in [("基线比方法乙低了", "通过"), ("基线比方法乙高出", "失败")]:
                edited.write_text(text.replace("高出", change), encoding="utf-8")
                self.assertEqual(lint.cmd_rates(edited, data, "基线=x", "方法乙=y")["判定"], verdict)

            data.write_text("x,y\n1,\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                lint.cmd_rates(original, data, "基线=x", "方法乙=y")
