"""Offline negative controls and evidence checks for both broker entry points."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

if str(Path(__file__).resolve().parents[1]) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import study, study_assets
from core.harness import digest
from core.study_archive import verify_zip
from offline_study import SQL, fixture


class ResearchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "approved"
        self.job, self.expected = fixture(self.source)
        self.folder = self.root / "case"
        self.a, self.b = study.PARTIES

    def init(self, **kw):
        return study.create(self.folder, self.a, self.job | kw, self.source)

    def send(self, actor, op, owner=False, **kwargs):
        return study.handle(self.folder, actor, dict(op=op, **kwargs), owner=owner)

    def submit(self, actor, **kw):
        return self.send(actor, "submit", **(dict(
            report=actor + " 本路研究", sources=[dict(ref="original", where="脚注", finding="检查未返回事件")],
            comparison="比较两种定义", counter="筛选可能使结论反转", limits="合成样本") | kw))

    def prepare(self, actor):
        self.send(actor, "prompt")
        self.send(actor, "read", ref="rules")
        self.send(actor, "read", ref="original")

    def seal(self):
        self.init(decision="evidence")
        for actor in (self.a, self.b):
            self.prepare(actor)
            self.submit(actor)

    def test_context_changes_brief_without_sending_host_reason(self):
        self.init(reason="主持私有判断", question="新问题", facts="新约束")
        text = self.send(self.b, "prompt")["text"]
        self.assertIn("新问题", text)
        self.assertIn("新约束", text)
        self.assertNotIn("主持私有判断", text)
        self.assertNotIn("300 字", text)
        self.assertNotEqual(text, study_assets.make_brief(self.job | dict(mode="verify")))
        with self.assertRaises(ValueError):
            self.init()

    def test_bad_inputs_cannot_stage(self):
        for filename in ("../notes.md", "/abs", "x\\y", "drive:abc"):
            with self.assertRaises(ValueError):
                self.init(inputs=[dict(id="x", file=filename, kind="source", title="测试")])
        with self.assertRaises(ValueError):
            self.init(inputs=self.job["inputs"][1:])
        with self.assertRaises(ValueError):
            self.init(question="password=should_not_leave")
        self.assertFalse(self.folder.exists())

    def test_limited_stays_limited(self):
        with self.assertRaises(ValueError):
            self.init(mode="limited")
        self.init(mode="limited", decision="evidence")
        self.assertEqual(self.send(self.b, "search", kind="method")["matches"], [])
        for op in ["sql", "need", "supply", "native"]:
            with self.assertRaises(ValueError):
                self.send(self.a, op)

    def test_pending_never_implies_permission(self):
        self.init(decision="pending")
        with self.assertRaises(ValueError):
            self.send(self.a, "sql", id="test", sql="select 1", ref="raw")

    def test_common_rules_and_seven_methods(self):
        self.init()
        table = self.send(self.a, "search", kind="method")["matches"]
        keys = {v["ref"] for v in table}
        self.assertTrue(all("methods/" + k + "/SKILL.md" in keys for k in study_assets.SKILLS))
        self.assertEqual(self.send(self.b, "search", kind="method")["matches"], table)
        self.assertEqual(self.send(self.b, "search", q="私有标记")["matches"], [])
        with self.assertRaises(ValueError):
            self.send(self.b, "read", ref="notes.md")

    def test_no_peer_data_before_seal(self):
        self.init(decision="evidence")
        self.prepare(self.a)
        self.submit(self.a)
        for op in ["preview", "round", "archive", "return"]:
            with self.assertRaises(ValueError):
                self.send(self.a, op, owner=True, approved=True, focus="质疑")
        for op in ["preview", "round", "archive", "return", "inspect", "stop", "native"]:
            with self.assertRaises(ValueError):
                self.send(self.b, op, actor_id="codex")
        self.assertNotIn("本路研究", json.dumps(self.send(self.b, "history"), ensure_ascii=False))
        with self.assertRaises(ValueError):
            self.submit(self.a)
        with self.assertRaises(ValueError):
            self.send(self.b, "read", ref="peer:1")

    def test_cannot_claim_unread_source_or_unrun_results(self):
        self.init()
        with self.assertRaisesRegex(ValueError, "提问"):
            self.submit(self.a)
        self.send(self.a, "prompt")
        with self.assertRaisesRegex(ValueError, "未查阅"):
            self.submit(self.a)
        self.prepare(self.a)
        with self.assertRaisesRegex(ValueError, "实验依据"):
            self.submit(self.a)
        with self.assertRaisesRegex(ValueError, "缺少本路"):
            self.submit(self.a, runs=["unknown"])
        with self.assertRaises(ValueError):
            self.submit(self.a, counter="")

    def test_supplement_one_recipient_and_keep_negative(self):
        self.init(decision="evidence")
        self.prepare(self.a)
        self.send(self.a, "need", item="附录", impact="影响可推广性", blocking=True)
        for op in ("read", "search", "sql"):
            with self.assertRaisesRegex(ValueError, "^本场研究已暂停$"):
                self.send(self.b, op, q="附录", ref="original")
        self.send(self.b, "need", item="背景资料", impact="初筛", blocking=False)
        with self.assertRaisesRegex(ValueError, "必需"):
            self.submit(self.a)
        with self.assertRaisesRegex(ValueError, "停止自动重试"):
            self.send(self.a, "need", item="附录", impact="范围", blocking=True)
        path = self.folder / "support" / self.a / "appendix.txt"
        path.parent.mkdir(parents=True)
        path.write_text("失败案例", encoding="utf8")
        self.send(self.a, "supply", owner=True, approved=True, index=0, id="new", title="附录",
                  kind="source", file=path.name, sha256=digest(path.read_bytes()))
        with self.assertRaisesRegex(ValueError, "必需"):
            self.submit(self.a)
        self.assertEqual(self.send(self.a, "read", ref="new")["text"], "失败案例")
        with self.assertRaises(ValueError):
            self.send(self.b, "read", ref="new")
        self.submit(self.a)

    def test_sql_restrictions_and_retry(self):
        self.init()
        self.prepare(self.a)
        for n, sql in enumerate(("select 1", "delete from samples", "attach ':memory:' as extra",
                                 "pragma table_info(samples)", "select 1; select 2",
                                 "select name from sqlite_master", "select missing from samples")):
            result = self.send(self.a, "sql", id=f"bad{n}", sql=sql, ref="raw", design="反例")
            self.assertFalse(result["ok"])
        with self.assertRaises(ValueError):
            self.submit(self.a, runs=["bad0"])
        with self.assertRaises(ValueError):
            self.send(self.b, "read", ref="run:bad0")
        with self.assertRaises(ValueError):
            self.send(self.a, "sql", id="bad0", sql=SQL[self.a], ref="raw", design="再次")
        check = self.send(self.a, "sql", id="retry", sql="select number from samples limit 1",
                          ref="raw", design="查看前导零")
        self.assertTrue(check["ok"])
        self.assertIn('"001"', self.send(self.a, "read", ref="run:retry")["text"])
        self.assertEqual(len(study.load(self.folder)["lanes"][self.a]["runs"]), 8)

    def test_quotation_must_match_the_returned_version(self):
        self.init(decision="evidence")
        self.prepare(self.a)
        item = dict(ref="original", where="脚注", finding="影响分母", quote="未返回可以忽略")
        with self.assertRaisesRegex(ValueError, "原文区间"):
            self.submit(self.a, sources=[item])
        item["quote"] = "未返回请求计入服务分母"
        self.submit(self.a, sources=[item])

    def test_timeout_never_counts_as_a_result(self):
        self.init()
        self.prepare(self.a)
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("sql", 1)):
            output = self.send(self.a, "sql", id="t", ref="raw", sql=SQL[self.a], design="超时")
        self.assertEqual(output["error"], "query_timeout")
        with self.assertRaises(ValueError):
            self.submit(self.a, runs=["t"])

    def test_repeat_with_changed_samples(self):
        self.init()
        alt, _ = fixture(self.root / "alternate", 1)
        self.assertEqual(alt["question"], self.job["question"])
        other = self.root / "case2"
        study.create(other, self.b, alt, self.root / "alternate")
        for actor in (self.a, self.b):
            totals = []
            for folder in [self.folder, other]:
                study.handle(folder, actor, dict(op="sql", ref="raw", id="run", sql=SQL[actor], design="比较"))
                text = study.handle(folder, actor, dict(op="read", ref="run:run"))["text"]
                totals.append(json.loads(text.splitlines()[1])[1])
            self.assertEqual(totals, [15, 17])

    def test_review_integrity_revisions_and_early_close(self):
        self.seal()
        self.send(self.a, "return", owner=True, to=self.b, feedback="补充脚注位置")
        self.assertNotIn("脚注位置", str(self.send(self.a, "prompt")))
        self.assertIn("脚注位置", str(self.send(self.b, "prompt")))
        self.submit(self.b, report="修订稿" + "字" * 100000)
        self.assertEqual(len(study.load(self.folder)["lanes"][self.b]["versions"]), 2)
        with self.assertRaises(ValueError):
            self.send(self.b, "round", owner=True, focus="讨论", approved=True)
        with self.assertRaises(ValueError):
            self.send(self.a, "round", owner=True, focus="讨论")
        self.send(self.a, "round", owner=True, focus="讨论", approved=True)
        self.assertNotIn(self.a, self.send(self.b, "read", ref="peer:1")["text"])
        for actor in (self.a, self.b):
            part = self.send(actor, "read", ref="peer:1")
            kwargs = dict(reply="回应", evidence="证据", change="维持")
            with self.assertRaises(ValueError):
                self.send(actor, "reply", received="wrong", **kwargs)
            if part["next"]:
                with self.assertRaises(ValueError):
                    self.send(actor, "reply", received=part["sha256"], **kwargs)
            while part["next"]:
                part = self.send(actor, "read", ref="peer:1", offset=part["next"])
            self.send(actor, "reply", received=part["sha256"], **kwargs)
        with self.assertRaises(ValueError):
            self.send(self.a, "finish", owner=True, conclusion="过早", basis="依据", disputes="局限")

    def test_incomplete_pack_move_and_tamper(self):
        self.init()
        self.send(self.a, "stop", owner=True, reason="受邀端没有回执")
        record = self.send(self.a, "archive", owner=True)
        zip_path = self.root / "copy.zip"
        shutil.copy2(self.root / record["package"], zip_path)
        self.assertEqual(verify_zip(zip_path)["sha256"], record["sha256"])
        with self.assertRaises(ValueError):
            self.send(self.a, "archive", owner=True)
        with ZipFile(zip_path, "a") as z:
            z.writestr("fake", b"untracked")
        with self.assertRaises(ValueError):
            verify_zip(zip_path)
        moved = self.root / "moved"
        self.folder.rename(moved)
        self.assertEqual(study.verify(moved)["phase"], "incomplete")

    def test_publish_preserves_old_index_and_rejects_reuse(self):
        from core.study_archive import file_in_project
        self.init()
        self.send(self.a, "stop", owner=True, reason="本场未完成")
        self.send(self.a, "archive", owner=True)
        target, packages = self.root / "隔离讨论", self.root / "packages"
        target.mkdir()
        packages.mkdir()
        old = target / "README.md"
        old.write_bytes(b"do not edit")
        result = file_in_project(self.folder, target, packages)
        self.assertEqual(old.read_bytes(), b"do not edit")
        self.assertTrue(Path(result["raw"]).is_file())
        self.assertEqual(verify_zip(Path(result["package"]))["sha256"], result["sha256"])
        Path(result["summary"]).write_bytes(b"private annotation")
        with self.assertRaises(ValueError):
            file_in_project(self.folder, target, packages)
        self.assertEqual(Path(result["summary"]).read_bytes(), b"private annotation")

    def test_modified_state_or_input(self):
        self.init()
        state = study.load(self.folder)
        file = self.folder / "objects" / state["catalog"]["raw"]["sha256"]
        file.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.send(self.b, "read", ref="raw")
        with self.assertRaises(ValueError):
            study.verify(self.folder)
        record = self.folder / "study.json"
        record.write_text(record.read_text(encoding="utf8").replace("independent", "complete"), encoding="utf8")
        with self.assertRaises(ValueError):
            self.send(self.a, "status")

    def test_does_not_retry_or_remove_stale_lock(self):
        self.init()
        lock = self.folder / ".busy"
        lock.touch()
        with patch.object(study.time, "monotonic", side_effect=[0, 20]):
            with self.assertRaises(ValueError):
                self.send(self.a, "prompt")
        self.assertTrue(lock.exists())
        self.assertEqual(self.send(self.a, "status")["phase"], "independent")

    def test_native_runs_keep_exact_artifacts_and_check_inputs(self):
        # Reuse both actual parsers with synthetic CLI streams and genuine local child calculations.
        from types import SimpleNamespace
        from core import experiment as ex
        from core.test_experiment import FAKE, ag, cd

        src = self.source / "rows.json"
        src.write_bytes(b'{"A":[0,90],"B":[0,91],"C":[10,10]}')
        self.job["inputs"].append(dict(id="rows", file="rows.json", kind="data", title="intervals"))
        self.init()
        work = self.root / "work"
        work.mkdir()
        real = ex.run_cli

        def simulate(argv, cwd, env, data, timeout):
            is_cd = "-s" in argv
            cmd = [sys.executable, "-I", "-B", "-c", FAKE,
                   "codex" if is_cd else "agy", argv[argv.index("-m" if is_cd else "--model")+1]]
            return real(cmd, cwd, env, data, timeout)

        for actor in (self.a, self.b):
            root = self.folder / "native" / actor
            root.mkdir(parents=True)
            shutil.copy2(src, root / "rows.json")
            shutil.copy2(self.folder / "BRIEF.md", root / "brief.md")
            a = SimpleNamespace(root=root, id="exec1", model="fake" if actor == self.a else "gemini-fake",
                                work=work, timeout=16,
                                input=["rows.json"], artifact=["solve.py", "result.json"],
                                brief="brief.md", authorized=True, public=True)
            with patch.object(ex, "check_work"), patch.object(cd, "DEFAULT_HOME", self.root / "home"), \
                    patch.object(cd, "find_codex_exe", return_value=self.root / "fake.exe"), \
                    patch.object(ag, "cli_path", return_value=self.root / "mock-agy.exe"), \
                    patch.object(ag, "doctor", return_value={"version": "fake", "warnings": []}), \
                    patch.object(ex, "run_cli", side_effect=simulate):
                a.approve = ex.prepare(a, actor)["approval"]
                session = cd._experiment_session if actor == self.a else ag.clean_session
                ex.dispatch(a, actor, session, cd._experiment if actor == self.a else ag._experiment)
            self.prepare(actor)
            self.send(actor, "native", owner=True, id="exec1")
            value = self.send(actor, "read", ref="run:exec1")["text"]
            self.assertEqual(json.loads(value)["B"], [0, 45, 90])
            self.submit(actor, runs=["exec1"])
        self.send(self.a, "stop", owner=True, reason="只验证原生回执导入")
        self.send(self.a, "archive", owner=True)
        with ZipFile(self.root / "case.zip") as z:
            for actor in (self.a, self.b):
                for file in ("solve.py", "result.json"):
                    path = self.folder / "native" / actor / "exec1" / "artifacts" / file
                    self.assertEqual(z.read(f"runs/{actor}/exec1/artifacts/{file}"), path.read_bytes())

    def test_blocking_evidence_cannot_be_cleared_by_declaring_it(self):
        self.init(decision="evidence")
        self.prepare(self.a)
        self.send(self.a, "need", item="缺页", impact="阻断范围", blocking=True, resolved="original")
        with self.assertRaises(ValueError):
            self.submit(self.a)
