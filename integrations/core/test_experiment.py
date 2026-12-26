"""Synthetic CLI streams and genuine local child processes. No accounts or model calls."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import ExitStack
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from antigravity import bridge as ag
from codex import bridge as cd
from core import experiment as ex
from core.harness import load_brief_titles, read_json
from core.process_scope import alive


FAKE = r"""
import json, subprocess, sys
from pathlib import Path
tool, model = sys.argv[1:]
def emit(**event):
    print(json.dumps(event), flush=True)
def cmd(start, code):
    if tool == "codex":
        emit(type="item.started" if start else "item.completed",
             item=dict(type="command_execution", id="c", command="python solve.py",
                       status="in_progress" if start else "completed", exit_code=code))
    else:
        emit(event="step_update", step_update=dict(conversation_id="g", step_index=2, step_type="run_command",
                                                   state="ACTIVE" if start else "DONE", exit_code=code))
assert "solve.py" in sys.stdin.buffer.read().decode()
assert {f.name for f in Path.cwd().iterdir()} == {"rows.json"}
if tool != "codex":
    emit(event="init", conversation_id="g", init=dict(model=model, permission_mode="proceed-in-sandbox"))
cmd(True, None)
expr = "list(range(a,b,45))" if tool == "codex" else "[a+45*i for i in range((b-a+44)//45)]"
code = '''import time, json
from pathlib import Path
rows=json.loads(Path("rows.json").read_bytes())
time.sleep(0.55)
out={k:EXPR for k,(a,b) in rows.items()}
Path("result.json").write_text(json.dumps(out))
'''.replace("EXPR", expr)
Path("solve.py").write_text(code)
rc = subprocess.run([sys.executable, "-I", "-B", "solve.py"]).returncode
cmd(False, rc)
if tool == "codex":
    emit(type="item.completed", item=dict(type="agent_message", text="ok"))
    emit(type="turn.completed")
else:
    emit(event="result", result=dict(conversation_id="g", status="SUCCESS", response="ok"))
"""


class IndependentRuns(unittest.TestCase):
    def setUp(self):
        cleanup = ExitStack()
        self.addCleanup(cleanup.close)
        self.base = Path(cleanup.enter_context(TemporaryDirectory())).resolve()
        self.root = self.base / "session"
        self.work = self.base / "work"
        self.work.mkdir()
        self.root.mkdir()
        brief = "\n".join("## " + h + "\nSynthetic intervals" for h in load_brief_titles())
        (self.root / "brief.md").write_text(brief, encoding="utf-8")
        (self.root / "rows.json").write_text('{"A":[0,90],"B":[0,91],"C":[10,10]}')
        (self.root / "private.txt").write_text("not shared")
        # This temporary fixture may itself be under a repository. Test real ancestry separately.
        self.validate = ex.check_work
        cleanup.enter_context(patch.object(ex, "check_work"))
        cleanup.enter_context(patch.object(cd, "DEFAULT_HOME", self.base / "home"))
        cleanup.enter_context(patch.object(cd, "find_codex_exe", return_value=self.base / "fake.exe"))
        cleanup.enter_context(patch.object(ag, "cli_path", return_value=self.base / "mock-agy.exe"))
        cleanup.enter_context(patch.object(ag, "doctor", return_value={"version": "fake", "warnings": []}))

    def prepare(self, tool="codex"):
        a = SimpleNamespace(root=self.root, id=tool, brief="brief.md", model="gemini-fake" if tool != "codex" else "fake",
                            work=self.work, timeout=15, input=["rows.json"], artifact=["solve.py", "result.json"],
                            authorized=True, public=True)
        a.approve = ex.prepare(a, tool)["approval"]
        return a

    def launch(self, args):
        if args.id == "codex":
            return ex.dispatch(args, args.id, cd._experiment_session, cd._experiment)
        return ex.dispatch(args, args.id, ag.clean_session, ag._experiment)

    def test_parallel_roundtrip_and_archive(self):
        real = ex.run_cli
        def fake(argv, cwd, env, data, timeout):
            codex = "-s" in argv
            if codex:
                self.assertIn("workspace-write", argv)
                self.assertIn("sandbox_workspace_write.network_access=false", argv)
                self.assertTrue(Path(env["USERPROFILE"]).is_relative_to(self.work))
            else:
                self.assertIn("--sandbox", argv)
                self.assertFalse(json.loads(argv[argv.index("--settings")+1])["useG1Credits"])
            cmd = [sys.executable, "-I", "-B", "-c", FAKE,
                   "codex" if codex else "agy", argv[argv.index("-m" if codex else "--model")+1]]
            return real(cmd, cwd, env, data, timeout)

        args = [self.prepare("codex"), self.prepare("antigravity")]
        with patch.object(ex, "run_cli", side_effect=fake), ThreadPoolExecutor(2) as pool:
            runs = list(pool.map(self.launch, args))
        self.assertEqual(list(self.work.iterdir()), [])
        spans = [r["data"]["execution"][0] for r in runs]
        self.assertLess(max(e["start"] for e in spans), min(e["end"] for e in spans))
        moved = self.root.rename(self.base / "restored")
        for a in args:
            self.assertEqual(read_json(moved / a.id / "artifacts/result.json"),
                             {"A": [0, 45], "B": [0, 45, 90], "C": []})
        self.assertEqual(cd.inspect_runs(moved, "codex")["report_integrity"], "ok")
        self.assertFalse(ag.inspect_run(moved, "antigravity")["accepted"])
        for adapter, name in [(cd.inspect_runs, "codex"), (ag.inspect_run, "antigravity")]:
            (moved / name / "artifacts/solve.py").write_text("changed")
            with self.assertRaises(ValueError):
                adapter(moved, name)

    def test_permissions_and_drift(self):
        (self.work / "AGENTS.md").touch()
        with self.assertRaises(ValueError):
            self.validate(self.work)
        a = self.prepare()
        with patch.object(a, "authorized", False), self.assertRaises(ValueError):
            self.launch(a)
        with patch.object(a, "approve", "wrong"), self.assertRaises(ValueError):
            self.launch(a)
        (self.root / "rows.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "材料"):
            self.launch(a)
        self.assertEqual(read_json(self.root / a.id / "run.json")["status"], "prepared")

    def test_soft_denial_never_passes_or_retries(self):
        a = self.prepare("antigravity")
        fake = [("s", dict(event="init", conversation_id="g", init=dict(model=a.model, permission_mode="proceed-in-sandbox"))),
                ("e", dict(event="result", result=dict(status="SUCCESS", conversation_id="g", response="correct")))]
        with patch.object(ex, "run_cli", return_value=(fake, "tool denied")) as runner:
            for _ in range(2):
                with self.assertRaises(ValueError):
                    self.launch(a)
            self.assertEqual(runner.call_count, 1)
        self.assertEqual(ag.inspect_run(self.root, a.id)["state"], "failed")
        self.assertEqual(list(self.work.iterdir()), [])

    def test_no_execution_or_missing_artifacts(self):
        a = self.prepare()
        with patch.object(ex, "run_cli", return_value=([("e", {"type": "turn.completed"})], "")), self.assertRaises(ValueError):
            self.launch(a)
        b = self.prepare("antigravity")
        def incomplete(cwd, env, prompt, req, record):
            record["execution"].append({"status": "ok"})
            (cwd / "solve.py").write_text("pass")
            return "done"
        with patch.object(ag, "_experiment", incomplete), self.assertRaisesRegex(ValueError, "result.json"):
            self.launch(b)
        self.assertEqual(list(self.work.iterdir()), [])

    def test_retry_and_input_change(self):
        # A real failed calculation followed by a corrected one is allowed. An input rewrite is not.
        events = [("a", dict(type="item.completed", item=dict(type="command_execution", id="x",
                   command="python solve.py", status="failed", exit_code=1))),
                  ("b", dict(type="item.completed", item=dict(type="command_execution", id="y",
                   command="python solve.py", status="completed", exit_code=0))),
                  ("c", dict(type="item.completed", item=dict(type="agent_message", text="corrected"))),
                  ("d", dict(type="turn.completed"))]
        a = self.prepare()
        def replacement(argv, cwd, env, data, timeout):
            (cwd / "rows.json").write_text("{}")
            return events, ""
        with patch.object(ex, "run_cli", side_effect=replacement), self.assertRaisesRegex(ValueError, "输入副本"):
            self.launch(a)
        record = ex.inspect(self.root / "codex", "codex")["data"]
        self.assertEqual([e["status"] for e in record["execution"]], ["failed", "ok"])
        self.assertNotIn("execution_provenance", record)
        self.assertEqual(len(read_json(self.root / "rows.json")), 3)

    def test_window_comparison_only_for_this_fixture(self):
        windows = {"A": (0, 90), "B": (0, 91), "C": (10, 10)}
        def differences(rows):
            ids = [key for key, _ in rows]
            problems = set(ids) ^ set(windows)
            for key, times in rows:
                a, b = windows[key]
                if (ids.count(key) != 1 or len(times) != (b - a + 44) // 45
                        or any(not a <= x < b for x in times)
                        or any(y-x < 45 for x, y in zip(times, times[1:]))):
                    problems.add(key)
            return problems
        good = [("A", [1, 46]), ("B", [0, 45, 90]), ("C", [])]
        self.assertFalse(differences(good))
        self.assertEqual(differences([("A", good[1][1]), ("B", good[0][1]), good[2]]), {"A", "B"})
        self.assertEqual(differences(good[:2]), {"C"})
        self.assertEqual(differences(good + good[:1]), {"A"})

    def test_timeout_releases_descendant_and_file(self):
        child = 'import os,time; f=open("pid","w"); print(os.getpid(),file=f,flush=True); time.sleep(20)'
        parent = f'import subprocess,sys,time; subprocess.Popen([sys.executable,"-c",{child!r}]); time.sleep(20)'
        with self.assertRaises(TimeoutError):
            ex.run_cli([sys.executable, "-I", "-B", "-c", parent], self.work, os.environ.copy(), "", 2)
        pid = self.work / "pid"
        self.assertFalse(alive(int(pid.read_text())))
        pid.unlink()
