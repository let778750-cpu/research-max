"""Offline tests for integrations.codex.bridge using a fake CLI script replaying JSONL fixtures."""

from __future__ import annotations

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import bridge as cb
else:
    CODEX_DIR = Path(__file__).resolve().parent
    INTEGRATIONS_DIR = CODEX_DIR.parent
    for p in (str(CODEX_DIR), str(INTEGRATIONS_DIR)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import bridge as cb  # noqa: E402

VALID_BRIEF = """# 跨轨道可比性测试
## 要解决的问题
配平窗口与资源后，是否抹平了轨道本身造成的差异？
## 已知情况与材料
仅提供公开汇总统计，不含未发表原件。
## 请你完成的工作
给出反例与最小判别检查。
## 工作边界
只基于所给公开材料作答。
## 期望得到的结果
结构化判断与判别方法。
"""

FAKE_CLI_SRC = r"""
import json, os, sys, time
from pathlib import Path

args = sys.argv[1:]
if "--version" in args:
    print("codex-cli 0.179.0")
    raise SystemExit(0)

out_path = Path(args[args.index("-o") + 1]) if "-o" in args else None
_ = sys.stdin.read()
scenario = os.environ.get("FAKE_SCENARIO", "ok")

if scenario == "timeout":
    print(json.dumps({"type": "thread.started", "thread_id": "t1"}), flush=True)
    time.sleep(10)
    raise SystemExit(0)

events = [
    {"type": "thread.started", "thread_id": "t1"},
    {"type": "turn.started"},
]
if scenario == "blind_cmd":
    events.append({"type": "item.started", "item": {"id": "item_1", "type": "tool_call", "tool": "exec"}})
    events.append({"type": "item.started", "item": {"id": "item_2", "type": "command_execution", "command": "dir", "status": "in_progress"}})
elif scenario == "outside_path":
    cmd = r'"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe" -Command "Get-Content C:\outside_secret\data.csv"'
    events.append({"type": "item.started", "item": {"id": "item_1", "type": "tool_call", "tool": "exec"}})
    events.append({"type": "item.started", "item": {"id": "item_2", "type": "command_execution", "command": cmd, "status": "in_progress"}})
    events.append({"type": "item.completed", "item": {"id": "item_2", "type": "command_execution", "command": cmd, "exit_code": 0, "status": "completed"}})
    events.append({"type": "item.completed", "item": {"id": "item_1", "type": "tool_call", "tool": "exec"}})

events.append({"type": "item.completed", "item": {"id": "item_9", "type": "agent_message", "text": "复核结论：成立。", "phase": "final_answer"}})
events.append({"type": "turn.completed", "usage": {"input_tokens": 100, "output_tokens": 10}})

for ev in events:
    print(json.dumps(ev, ensure_ascii=False), flush=True)
    if scenario == "blind_cmd" and ev.get("type") == "item.started":
        time.sleep(0.5)

if out_path is not None and scenario != "blind_cmd":
    out_path.write_text("复核结论：成立。\n", encoding="utf-8")
"""


class TestCodexBridge(unittest.TestCase):
    def setUp(self):
        self._tmp = TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name).resolve()
        self.runs_root = self.base / "runs"
        self.home = self.base / "home"
        self.workspace_root = self.base / "workspace"
        self.tmp_root = self.base / "tmp"
        self.profile_root = self.base / "profile"
        for d in (self.runs_root, self.home, self.workspace_root, self.tmp_root, self.profile_root):
            d.mkdir(parents=True, exist_ok=True)
        (self.home / "config.toml").write_text('model = "gpt-6.3-astra"\n', encoding="utf-8")
        (self.home / "auth.json").write_text('{"tokens": {}}\n', encoding="utf-8")
        self.brief = self.base / "BRIEF.md"
        self.brief.write_text(VALID_BRIEF, encoding="utf-8")
        self.fake_cli = self.base / "fake_codex.py"
        self.fake_cli.write_text(FAKE_CLI_SRC, encoding="utf-8")

    def _run(self, scenario="ok", **kwargs):
        orig_build = cb.build_env

        def _env_with_scenario(**kw):
            env = orig_build(**kw)
            env["FAKE_SCENARIO"] = scenario
            return env

        cb_orig = cb.build_env
        cb.build_env = _env_with_scenario
        try:
            return cb.run_task(
                root=self.runs_root,
                slug=kwargs.pop("slug", "case1"),
                mode=kwargs.pop("mode", "verify"),
                brief_path=kwargs.pop("brief_path", self.brief),
                authorized=kwargs.pop("authorized", True),
                codex_exe=str(self.fake_cli),
                home=self.home,
                workspace_root=self.workspace_root,
                tmp_root=self.tmp_root,
                profile_root=self.profile_root,
                **kwargs,
            )
        finally:
            cb.build_env = cb_orig

    def test_1_normal_return(self):
        mat = self.base / "sample.csv"
        mat.write_text("a,b\n1,2\n", encoding="utf-8")
        res = self._run(scenario="ok", materials=[mat], blind=False)
        self.assertEqual(res["status"], "returned")
        self.assertNotIn("accepted", res)
        self.assertTrue(res["report_sha256"])
        rdir = Path(res["dir"])
        self.assertEqual(sorted(p.name for p in rdir.iterdir()), ["BRIEF.md", "REPORT.md", "run.json"])
        self.assertTrue((self.workspace_root / res["run_id"] / "sample.csv").is_file())

    def test_2_blind_tool_use_fails(self):
        res = self._run(scenario="blind_cmd", blind=True)
        self.assertEqual(res["status"], "failed")
        self.assertEqual(res["reason"], "tool_use_in_blind")

    def test_3_non_blind_outside_path_flagged(self):
        res = self._run(scenario="outside_path", blind=False)
        self.assertEqual(res["status"], "returned")
        self.assertEqual(len(res["commands"]), 1)
        self.assertTrue(any(f.startswith("outside_path:C:\\outside_secret\\data.csv") for f in res["flags"]))

    def test_4_brief_missing_section_rejected(self):
        bad = self.base / "bad_brief.md"
        bad.write_text("# 缺少栏目\n## 要解决的问题\n测试\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            self._run(brief_path=bad)
        self.assertEqual(list(self.runs_root.iterdir()), [])

    def test_5_missing_image_rejected(self):
        with self.assertRaises(ValueError):
            self._run(images=[self.base / "missing.png"])
        self.assertEqual(list(self.runs_root.iterdir()), [])

    def test_6_unauthorized_rejected(self):
        with self.assertRaises(ValueError):
            self._run(authorized=False)
        self.assertEqual(list(self.runs_root.iterdir()), [])

    def test_7_timeout_fails(self):
        res = self._run(scenario="timeout", timeout=1)
        self.assertEqual(res["status"], "failed")
        self.assertEqual(res["reason"], "timeout")

    def test_8_inspect_reads_legacy_layout(self):
        leg = self.runs_root / ".research-harness" / "runs" / "orbit01"
        leg.mkdir(parents=True)
        (leg / "receipt.json").write_text(json.dumps({"state": "returned", "path": "REPORT.md"}), encoding="utf-8")
        insp = cb.inspect_runs(self.runs_root, "orbit01")
        self.assertEqual(insp["layout"], "legacy")
        self.assertEqual(insp["status"], "returned")
        self.assertEqual(insp["report_integrity"], "missing")

    def test_session_lookup_and_report_integrity(self):
        for session in ("a", "b"):
            folder = self.runs_root / session / "same"
            folder.mkdir(parents=True)
            report = folder / "REPORT.md"
            report.write_bytes(b"original")
            (folder / "run.json").write_text(json.dumps(
                {"status": "returned", "report_sha256": cb.sha256_file(report)}), encoding="utf-8")
        self.assertEqual(cb.inspect_runs(self.runs_root)["count"], 2)
        with self.assertRaisesRegex(ValueError, "不唯一"):
            cb.inspect_runs(self.runs_root, "same")
        for expected in ("ok", "mismatch", "missing"):
            record = cb.inspect_runs(folder.parent, "same")
            self.assertEqual(record["status"], "returned")
            self.assertEqual(record["report_integrity"], expected)
            if expected == "ok":
                report.write_bytes(b"changed")
            elif expected == "mismatch":
                report.unlink()


if __name__ == "__main__":
    unittest.main()
