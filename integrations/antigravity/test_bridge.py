"""Offline fixtures only. No installed CLI, accounts, projects or network needed."""

import json
import os
from pathlib import Path
import sys
import tempfile
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

if __package__:
    from . import bridge as b
else:
    AGY_DIR = Path(__file__).resolve().parent
    if str(AGY_DIR) not in sys.path:
        sys.path.insert(0, str(AGY_DIR))
    import bridge as b  # noqa: E402

QUESTION = """# 核实数量
## 要解决的问题
能否从总量知道逐项变化？
## 已知情况与材料
示例中只给出总量。资料见 https://example.org/public
## 请你完成的工作
给出一项能复查的反例。
## 工作边界
限定提供的公开资料。
## 期望得到的结果
一句可验证的判断。
"""


def packet(model=b.DEFAULT_MODEL, permission="strict", step="agent_response", body="无法确定。"):
    events = [
        dict(event="init", conversation_id="a", init=dict(model=model, permission_mode=permission)),
        dict(event="step_update", step_update=dict(conversation_id="a", step_type=step, state="DONE")),
        dict(event="result", result=dict(conversation_id="a", status="SUCCESS", response=body)),
    ]
    return "\n".join(json.dumps(e, ensure_ascii=False) for e in events)


def clean_tmp_base():
    """bridge.clean_session rejects work dirs whose ancestors hold project/rule marks
    (e.g. ~/.gemini), so pick a temp base with clean ancestry: env, system temp, drive root."""
    marks = (".git", "AGENTS.md", "GEMINI.md", ".agents", ".gemini")
    for c in (os.environ.get("RM_TEST_TMP"), tempfile.gettempdir(), Path(__file__).resolve().anchor):
        if c and Path(c).is_dir():
            p = Path(c).resolve()
            if not any((q / m).exists() for q in (p, *p.parents) for m in marks):
                return str(p)
    return None


class TestHandoff(unittest.TestCase):
    def setUp(self):
        base = clean_tmp_base()
        if base is None:
            self.skipTest("no temp location with clean ancestry; set RM_TEST_TMP")
        tmp = TemporaryDirectory(dir=base)
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        self.root = self.work / "owner"
        self.root.mkdir()
        self.isolation = self.work / "scratch"
        self.isolation.mkdir()
        self.send = self.root / "问题.md"
        self.send.write_text(QUESTION, encoding="utf8")
        (self.root / "意见.md").write_text("主持方私有初答", encoding="utf8")
        self.cli = self.work / "agy.exe"
        self.cli.touch()
        self.args = SimpleNamespace(
            id="sample",
            kind="idea",
            model=b.DEFAULT_MODEL,
            first="意见.md",
            input=[],
            brief="问题.md",
            out=None,
            cmd="review",
            authorized=True,
            public=True,
            timeout=180,
            agy=str(self.cli),
            work=self.isolation,
        )
        self.folder = b.folder(self.root, self.args.id)

    def prep(self):
        data = b.prepare(self.root, self.args)
        self.assertFalse(data["model_called"])
        self.args.approve = data["approval"]
        return Path(data["brief"]).read_text(encoding="utf8")

    def dispatch(self, body="无法确定。", err=""):
        with patch.object(
            b, "doctor", return_value=dict(model=self.args.model, tools="strict", extra_credits=False)
        ), patch.object(b, "call", return_value=(packet(body=body), err)):
            return b.dispatch(self.root, self.args)

    def test_independence_and_modes(self):
        self.assertEqual(
            set(b.guidance()[1]),
            {"idea", "verify", "design", "challenge", "execute", "figure", "manuscript"},
        )
        text = self.prep()
        self.assertNotIn("主持方私有初答", text)
        self.assertNotIn(str(self.root), text)
        self.assertIn("https://example.org", text)
        self.assertEqual(b.inspect_run(self.root, "sample")["state"], "prepared")
        with self.assertRaises(ValueError):
            self.prep()

    def test_private_material_rejected(self):
        for detail in ["user@example.org", "api_key=placeholder", r"C:\private\file", "待填", ""]:
            self.send.write_text(QUESTION.replace("一句可验证的判断。", detail), encoding="utf8")
            with self.subTest(detail=detail), self.assertRaises(ValueError):
                self.prep()
        self.assertFalse(self.folder.exists())

    def test_matching_files_and_prompt(self):
        self.args.input = ["意见.md"]
        with self.assertRaises(ValueError):
            self.prep()
        self.args.input = []
        self.args.first = None
        with self.assertRaises(ValueError):
            self.prep()

    def test_path_edges(self):
        for n in ["..", "a/b", "NUL.csv", "name.", "../p", "a:b"]:
            with self.subTest(name=n), self.assertRaises(ValueError):
                b.safe_name(n)
        for n in ["../p", "/x", "D:/path", "bad\\path"]:
            with self.subTest(name=n), self.assertRaises(ValueError):
                b.under(self.root, n)

    def test_permissions_digest_and_action(self):
        self.prep()
        for attr, value in [
            ("public", False),
            ("authorized", False),
            ("approve", "changed"),
            ("cmd", "execute"),
            ("work", self.root),
            ("timeout", 0),
        ]:
            with self.subTest(attr=attr), patch.object(self.args, attr, value), self.assertRaises(
                ValueError
            ):
                self.dispatch()
        self.assertEqual(b.read_json(self.folder / "run.json")["status"], "prepared")

    def test_drift_before_call(self):
        self.prep()
        for file in [
            self.send,
            self.root / "意见.md",
            self.folder / "BRIEF.md",
        ]:
            blob = file.read_bytes()
            file.write_bytes(blob + b" ")
            with self.subTest(file=file), self.assertRaises(ValueError):
                self.dispatch()
            file.write_bytes(blob)
        rj = self.folder / "run.json"
        orig = rj.read_bytes()
        mod = b.read_json(rj)
        mod["model"] = "gemini-other"
        rj.write_text(json.dumps(mod), encoding="utf8")
        with self.assertRaises(ValueError):
            self.dispatch()
        rj.write_bytes(orig)

    def test_independent_design_requires_local_opinion(self):
        self.args.first = None
        for mode in ("idea", "design", "figure"):
            self.args.kind = mode
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                self.prep()

    def test_machine_output_allowlist(self):
        self.args.kind = self.args.cmd = "execute"
        for name in ("a.exe", "test.cmd", "../bad.md", "x.txt:stream"):
            self.args.out = name
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.prep()

    def test_start_and_result_identity(self):
        self.prep()
        self.dispatch()
        rj = self.folder / "run.json"
        original = rj.read_bytes()
        for mutate_name, fn in [
            ("extra_credits", lambda d: d["started"].__setitem__("extra_credits", True)),
            ("started_model", lambda d: d["started"].__setitem__("model", "other")),
            ("conversation_id", lambda d: d.__setitem__("conversation_id", "")),
            ("path", lambda d: d.__setitem__("path", "../unsafe")),
        ]:
            changed = b.read_json(rj)
            fn(changed)
            rj.write_text(json.dumps(changed), encoding="utf8")
            with self.subTest(mutate_name=mutate_name), self.assertRaises(ValueError):
                b.inspect_run(self.root, "sample")
            rj.write_bytes(original)

    def test_return_not_acceptance(self):
        self.prep()
        record = self.dispatch()
        self.assertEqual(record["state"], "returned")
        self.assertFalse(record["accepted"])
        self.assertEqual(sorted(p.name for p in self.folder.iterdir()), ["BRIEF.md", "REPORT.md", "run.json"])
        with self.assertRaises(ValueError):
            self.dispatch()
        Path(record["path"]).write_text("变更", encoding="utf8")
        with self.assertRaises(ValueError):
            b.inspect_run(self.root, "sample")

    def test_candidate_only(self):
        self.args.kind = self.args.cmd = "execute"
        self.args.out = "TASKS.md"
        self.prep()
        result = self.dispatch()
        self.assertEqual(Path(result["path"]), self.folder / "output" / "TASKS.md")
        self.assertFalse((self.root / "TASKS.md").exists())

    def test_failed_run_cannot_repeat(self):
        self.prep()
        with self.assertRaises(ValueError):
            self.dispatch(err="warning")
        self.assertEqual(b.inspect_run(self.root, "sample")["state"], "failed")
        self.assertFalse((self.folder / "REPORT.md").exists())
        with self.assertRaises(ValueError):
            self.dispatch()

    def test_incomplete_run(self):
        self.prep()
        rj = self.folder / "run.json"
        m = b.read_json(rj)
        m["status"] = "running"
        m["started"] = dict(request=self.args.approve, model=self.args.model, tools="strict", extra_credits=False)
        rj.write_text(json.dumps(m), encoding="utf8")
        self.assertEqual(b.inspect_run(self.root, "sample")["state"], "started_without_receipt")
        with self.assertRaises(ValueError):
            self.dispatch()

    def test_wrong_model_tool_or_mixed_run(self):
        cases = [
            packet(model="other"),
            packet(permission="auto"),
            packet(step="run_command"),
            packet(body=" "),
            packet().replace('"a"', '"b"', 1),
            packet().splitlines()[0],
            packet() + "\n" + packet(),
            packet().replace('"SUCCESS"', '"FAILED"'),
        ]
        for i, output in enumerate(cases):
            with self.subTest(i=i), patch.object(
                b, "call", return_value=(output, "")
            ), self.assertRaises(ValueError):
                b.exchange(None, None, {}, b.DEFAULT_MODEL, "public", 90)

    def test_settings_and_request(self):
        with patch.object(b, "call", return_value=(packet(), "")) as send:
            b.exchange(None, None, {}, b.DEFAULT_MODEL, "public question", 45)
            _, _, _, argv, data, _ = send.call_args.args
            settings = json.loads(argv[argv.index("--settings") + 1])
            self.assertFalse(settings["useG1Credits"] or settings["allowNonWorkspaceAccess"])
            self.assertEqual(settings["toolPermission"], "strict")
            self.assertEqual(json.loads(data)["message"]["content"], "public question")
            self.assertIn("--disable-slash-commands", argv)

    def test_doctor_requires_clean_and_available(self):
        quota = lambda x: json.dumps(
            dict(
                status="SUCCESS",
                command=dict(
                    data=dict(groups=[dict(name="Gemini Models", buckets=[dict(remaining_fraction=x)])])
                ),
            )
        )
        data = {
            "--version": "1.5.32",
            "login": "Google OAuth",
            "plugin": "No plugins installed.",
            "mcp": "No MCP servers configured.",
            "usage": quota(0.4),
            "models": b.DEFAULT_MODEL,
        }

        def probe(*a):
            return data[a[3][0]], ""

        with patch.object(b, "call", side_effect=probe):

            def test():
                return b.doctor(self.cli, self.isolation, {"HOME": str(self.isolation)}, b.DEFAULT_MODEL)

            res = test()
            self.assertTrue(res["quota_available"])
            self.assertEqual(res["warnings"], [])
            # Plugin / MCP mismatch now warns instead of failing
            for key, value in [("plugin", "active"), ("mcp", "active")]:
                with self.subTest(warn_key=key), patch.dict(data, {key: value}):
                    wres = test()
                    self.assertTrue(wres["quota_available"])
                    self.assertTrue(wres["warnings"])
            for key, value in [
                ("usage", quota(0)),
                ("login", "logged out"),
                ("models", "other"),
            ]:
                with self.subTest(key=key), patch.dict(data, {key: value}), self.assertRaises(
                    ValueError
                ):
                    test()

    def test_blank_profile(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": "never-forward"}):
            with b.clean_session(self.isolation) as (wd, env):
                self.assertEqual(list(wd.iterdir()), [])
                self.assertNotIn("GEMINI_API_KEY", env)
                self.assertTrue(Path(env["HOME"]).is_relative_to(self.isolation))
            self.assertFalse(wd.exists())
            (self.isolation / "GEMINI.md").touch()
            with self.assertRaises(ValueError), b.clean_session(self.isolation):
                pass

    def test_inspect_legacy_layout_and_flexible_model(self):
        # Accept any gemini-* model name
        self.args.model = "gemini-2.5-pro-preview"
        self.prep()
        self.assertEqual(b.inspect_run(self.root, "sample")["layout"], "new")

        # Legacy layout under .research-harness/runs/<id>/
        leg = self.root / ".research-harness" / "runs" / "legacy01"
        leg.mkdir(parents=True)
        brief_bytes = b"legacy brief\n"
        (leg / "BRIEF.md").write_bytes(brief_bytes)
        req_obj = dict(
            version=1,
            id="legacy01",
            kind="idea",
            model="gemini-4-neon-xhigh",
            created=b.now(),
            inputs={"问题.md": b.digest(self.send.read_bytes())},
            first=None,
            output=None,
            brief_sha256=b.digest(brief_bytes),
        )
        req_path = leg / "request.json"
        b.save(req_path, req_obj)
        bound = b.digest(req_path.read_bytes())
        b.save(
            leg / "started.json",
            dict(request=bound, model="gemini-4-neon-xhigh", tools="strict", extra_credits=False),
        )
        rep = leg / "REPORT.md"
        rep.write_text("legacy answer\n", encoding="utf8")
        b.save(
            leg / "receipt.json",
            dict(
                state="returned",
                request=bound,
                path="REPORT.md",
                sha256=b.digest(rep.read_bytes()),
                reported_model="gemini-4-neon-xhigh",
                conversation_id="cid-legacy",
                total_tokens=42,
            ),
        )
        insp = b.inspect_run(self.root, "legacy01")
        self.assertEqual(insp["layout"], "legacy")
        self.assertEqual(insp["state"], "returned")

        # After flattening, the input files still belong to the session.
        leg.rename(self.root / "legacy01")
        self.assertEqual(b.inspect_run(self.work, "legacy01")["state"], "returned")
        self.send.write_text("changed", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "输入已改变"):
            b.inspect_run(self.root, "legacy01")


if __name__ == "__main__":
    unittest.main()
