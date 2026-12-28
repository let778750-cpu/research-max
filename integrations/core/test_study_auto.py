"""R23 regression suite. All clients below are scripts, no account or network."""
import json
import re
import tempfile
import unittest
from pathlib import Path
from threading import Event
from unittest.mock import patch

from core import study, study_auto as auto
from core.research_delivery import blocks, decode, pack, unpack
from core.study_assets import query
from core.study_archive import verify_zip


class Script:
    def __init__(self):
        self.inputs = []
        self.faults = []
        self.stop = False

    def preflight(self):
        return {"models": {"codex":"script1", "antigravity":"script2"}}

    def __call__(self, actor, texts, **kwargs):
        prompt = "\n".join(texts)
        self.inputs.append((actor, prompt))
        marks = re.findall(r"【收件码】([0-9a-f]+)", prompt)
        if self.faults:
            fault = self.faults.pop(0)
            if fault == "timeout":
                raise TimeoutError
            if fault == "partial":
                return ['{"abc":'], {}
            if fault == "missing":
                return ['{"incomplete":true}'], {}
        if "请单独复查下方一份" in prompt:
            v = dict(findings="附件实算依据已另核",indices=[1])
        elif "本轮主持者" in prompt:
            v = dict(question="可否预测", facts="公开样例", work="对照分析",
                     reason="关键证据", decision="experiment")
        elif "你是主持者" in prompt:
            if self.stop:
                raise TimeoutError()
            if "conclusion" in prompt:
                v = dict(conclusion="需限制", basis="版本一致", disputes="其他数据未知")
            else:
                v = dict(focus="请验证分母")
        elif "自己的报告作者" in prompt:
            v = dict(op="reply", reply="我核查了对方实验", evidence="三条记录", change="限制推广")
        elif "已运行 " not in prompt:
            select = "sum(x)" if actor == "codex" else "sum(cast(x as real))"
            v = dict(op="research", queries=[dict(design="求和作对照", ref="data",
                     sql="select " + select + " as value from samples", checks={"numeric":["value"]})])
        else:
            v = dict(op="submit", report="匿名稿" + ("甲" if actor == "codex" else "乙"),
                     comparison="比较差异", counter="检查原始行", limits="测试样本",
                     sources=[dict(ref="doc",where="正文",finding="合成数据")])
        if "【核对点】" in prompt:
            v["last_excerpt"] = prompt.split("【核对点】")[0].strip().splitlines()[-1]
        v["receipts"] = marks
        return [*marks[:len(texts)-1], json.dumps(v)], dict(transport="script")


class AutomationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.driver = Script()
        self.folder = self.root / "run"
        self.task = self.root / "job.json"
        job = dict(question="原始问题",facts="测试",work="分析",scope="仅批准材料",mode="explore",
                   reason="演示", authorization="本地", simulation=False,decision="auto",inputs=[])
        for name,kind,body in [("rules","rule","独立"), ("doc","source","合成数据"),
                               ("data","data","x\n1\n2\n3\n")]:
            file = name + (".csv" if name=="data" else ".md")
            (self.root / file).write_text(body, encoding="utf8")
            job["inputs"].append(dict(id=name,title=name,kind=kind,file=file))
        self.task.write_text(json.dumps(job), encoding="utf8")
        self.options = dict(web=False, timeout=30, steps=5, rounds=2, frame_bytes=11000)

    def run_job(self, host="codex"):
        return auto.execute(self.folder, host, self.task, self.driver, self.options, simulation=True)

    def test_both_roles_and_resume(self):
        self.driver.stop = True
        with self.assertRaisesRegex(ValueError, "重试耗尽"):
            self.run_job()
        self.assertEqual(study.load(self.folder)["phase"],"sealed")
        self.driver.stop = False
        self.assertTrue(self.run_job()["simulation"])
        self.assertFalse(verify_zip(self.root/"run.zip")["accepted"])
        n = len(self.driver.inputs)
        self.run_job()
        self.assertEqual(len(self.driver.inputs), n)
        self.assertEqual(sum("本轮主持者" in p for _,p in self.driver.inputs), 1)
        for actor,p in self.driver.inputs:
            if "你是独立研究者" in p:
                self.assertNotIn("匿名稿甲" if actor=="antigravity" else "匿名稿乙",p)
        self.assertEqual(len(study.load(self.folder)["rounds"]), 2)
        with self.assertRaisesRegex(ValueError, "不匹配"):
            self.run_job("antigravity")

    def test_faults_reverse_host(self):
        self.driver.faults = ["timeout","partial"]
        self.run_job("antigravity")
        s = study.load(self.folder)
        self.assertEqual(s["host"],"antigravity")
        log = s["automatic"]["calls"]["plan"]["attempts"]
        self.assertEqual([v["status"] for v in log],["failed","failed","returned"])
        self.assertTrue(log[-1]["verified"])
        self.assertEqual({k:len(v["runs"]) for k,v in s["lanes"].items()},
                         {"codex":1,"antigravity":1})

    def test_bad_receipt_no_promotion(self):
        self.driver.faults = ["missing"] * 3
        with self.assertRaises(ValueError):
            self.run_job()
        s = study.load(self.folder)
        self.assertEqual(s["phase"],"independent")
        self.assertFalse(s["rounds"])
        with self.assertRaises(ValueError):
            study.handle(self.folder,"codex",dict(op="prompt"))

    def test_marker_quoted_in_evidence(self):
        from core.research_records import _delivered_tail, verify_delivery
        for key in ("summary", "focus.2", "audit.summary.1"):
            msg = {"prompt": "材料提到【核对点】一词\n【核对点】\n真正的末行\n【核对点】\n任务引述【核对点】"}
            self.assertEqual(_delivered_tail({}, key, msg), "真正的末行")
            with self.assertRaises(ValueError):
                _delivered_tail({}, key, {"prompt":"无分隔行，只有【核对点】引文"})
        report = "首答引述【核对点】\n【核对点】\n首答末行"
        state = {"lanes":{"codex":{"inbox":{"peer:1":report}}}}
        call = {"actor":"codex", "prompt":"前言\n" + report + "\n【核对点】\n答辩\n【核对点】\n其他"}
        self.assertEqual(_delivered_tail(state, "codex.2.0.1", call), "首答末行")
        call["prompt"] = call["prompt"].replace("首答末行", "换行")
        with self.assertRaises(ValueError):
            _delivered_tail(state, "codex.2.0.1", call)
        self.run_job()
        state = study.load(self.folder)
        call = state["automatic"]["calls"]["summary"]
        verify_delivery(state, "summary", call)
        call["attempts"][-1]["tail_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "末项内容"):
            verify_delivery(state, "summary", call)

    def test_receipt_and_json(self):
        text = "科学材料🙂" * 3000
        self.assertEqual("".join(blocks(text,4096)), text)
        parts, codes, info = pack(text,"antigravity",4096)
        self.assertGreater(len(codes),1)
        with self.assertRaises(ValueError):
            unpack("antigravity",["bad"]*len(parts),codes,info)
        last = json.dumps(dict(receipts=codes[-1:], body="回包"))
        with self.assertRaises(ValueError):
            unpack("antigravity",[codes[1], *codes[1:-1], last],codes,info)
        self.assertEqual(unpack("antigravity",[*codes[:-1],last],codes,info), {"body":"回包"})
        self.assertEqual(info["intermediate"], info["returned"][:-1])
        with self.assertRaises(ValueError):
            unpack("codex",[json.dumps(dict(receipts=codes[::-1]))],codes,{})
        with self.assertRaises(ValueError):
            auto.verify_answer(dict(last_excerpt="错误"), "另一行")
        self.assertEqual(decode(r'{"eq":"\sum"}'), ({"eq":r"\sum"},True))
        with self.assertRaises(ValueError):
            decode('{"unfinished":')
        with self.assertRaises(ValueError):
            decode('{"x":1,"x":2}')

    def test_quality_and_replay(self):
        def q(sql, **checks):
            return query(b"x\n1\n2\n",sql,self.root,checks)
        self.assertIn("result", q("select sqrt(9) as ok, ln(exp(1)) from samples",numeric=["ok"]))
        self.assertIn("error",q("select x as u_m,x+1 as u_M from samples"))
        self.assertIn("error",q("select 1 as n from samples",rows=10))
        self.assertIn("error",q("select x from samples",numeric=["x"]))
        row=q("select x,1/0 as v from samples",numeric=["v"])
        self.assertEqual(row["quality"]["invalid_rows"],[1,2])
        self.assertIn("rejected_output",row)
        self.assertIn("result",q("select x,null as v from samples",required=["x"],nullable_reason="标记缺失"))
        self.assertIn("error",q("select count(*) from sqlite_master"))
        self.assertIn("result",q("with recursive grid(n) as (values(1) union all select n+1 "
                                  "from grid where n<5) select sum(n*x) as y from grid,samples",numeric=["y"]))
        self.assertIn("error",q("with recursive grid(n) as (select name from sqlite_master) "
                                 "select n from grid,samples"))

    def test_sections_resume_and_tamper(self):
        from core.research_records import verify_auto
        original = self.driver
        class Serial(Script):
            split = False
            blocked = True
            def __call__(self, actor, texts, **kw):
                answers, meta = original(actor, texts, **kw)
                v = json.loads(answers[-1])
                if v.get("op") == "submit" and actor == "codex":
                    if not self.split:
                        self.split = True
                        answers[-1] = json.dumps(dict(section="独立研究的第一节。", receipts=v["receipts"]))
                    elif self.blocked:
                        raise TimeoutError
                return answers, meta
        self.driver = Serial()
        with self.assertRaisesRegex(ValueError, "重试耗尽"):
            self.run_job()
        self.driver.blocked = False
        self.run_job()
        state = study.load(self.folder)
        record = state["lanes"]["codex"]["versions"][0]["original"]
        self.assertEqual(record["report"], "独立研究的第一节。\n\n匿名稿甲")
        verify_auto(state)
        calls = state["automatic"]["calls"]
        calls["codex.0.0.2"]["sections"][0]["text"] = "偷换"
        with self.assertRaisesRegex(ValueError, "分节"):
            verify_auto(state)
        state = study.load(self.folder)
        state["automatic"]["calls"]["summary"]["prompt"] += "变更"
        with self.assertRaises(ValueError):
            verify_auto(state)

    def test_index_publication_and_integrity(self):
        from core.study_archive import file_in_project
        from zipfile import ZipFile
        from urllib.parse import unquote
        self.run_job()
        targets = self.root / "projects"
        targets.mkdir()
        packages = self.root / "evidence"
        packages.mkdir()
        outcome = file_in_project(self.folder, targets, packages)
        for p in targets.rglob("*.md"):
            for match in re.findall(r"\]\(([^)]+)\)",p.read_text(encoding="utf8")):
                self.assertTrue((p.parent / unquote(match)).is_file(), (p,match))
        with self.assertRaises(ValueError):
            file_in_project(self.folder, targets, packages)
        with ZipFile(outcome["package"]) as z:
            data = {name:z.read(name) for name in z.namelist()}
        key = next(k for k in data if k.endswith("replay.json"))
        data[key] = json.dumps({**json.loads(data[key]), "identical":False}).encode()
        data["manifest.json"] = json.dumps({**json.loads(data["manifest.json"]),
                                             key:study.digest(data[key])}).encode()
        with ZipFile(self.root / "corrupt.zip", "x") as z:
            for k,v in data.items():
                z.writestr(k,v)
        with self.assertRaisesRegex(ValueError,"复算"):
            verify_zip(self.root / "corrupt.zip")

    def test_materials_search_supply_continue(self):
        original = self.driver
        # Let the peer finish its in-flight answer before the missing source is reported.
        peer_answer = Event()
        class Needs(Script):
            def __call__(self, actor, texts, **kw):
                answers, meta = original(actor, texts, **kw)
                v = json.loads(answers[-1])
                if actor=="codex" and v.get("op")=="research":
                    v["searches"] = ["合成数据"]
                    answers[-1] = json.dumps(v)
                if actor == "antigravity" and v.get("op") == "submit":
                    peer_answer.set()
                if actor=="codex" and v.get("op")=="submit" and "补充内容" not in "".join(texts):
                    if not peer_answer.wait(10):
                        raise AssertionError("未收到另一路的在途答复")
                    answers[-1] = json.dumps(dict(op="need", item="补充原件", impact="缺原文",
                                                   receipts=v["receipts"]))
                return answers, meta
        self.driver = Needs()
        with self.assertRaisesRegex(ValueError, "必需材料"):
            self.run_job()
        state = study.load(self.folder)
        self.assertTrue(state["lanes"]["antigravity"]["sealed"])
        self.assertEqual(study.progress_summary(state)["unresolved"], 1)
        with patch.object(self.driver, "preflight", side_effect=AssertionError("缺件期间不得重新启动")):
            with self.assertRaisesRegex(ValueError, "必需材料"):
                self.run_job()
        path = self.folder / "support" / "codex" / "supp.md"
        path.parent.mkdir(parents=True)
        path.write_text("补充内容",encoding="utf8")
        study.handle(self.folder, "codex", dict(op="supply", index=0, id="supp", approved=True,
                     kind="source", file=path.name, title="补充材料", sha256=study.digest(path.read_bytes())),
                     owner=True)
        self.run_job()
        lane = study.load(self.folder)["lanes"]["codex"]
        self.assertEqual(len(lane["runs"]),1)
        self.assertTrue(study.complete(lane,"supp"))
        self.assertEqual([a["matches"] for a in lane["actions"] if a["op"]=="search"], [["doc"]])
        self.assertFalse(any("补充内容" in p for a,p in original.inputs if a=="antigravity"))

    def test_lease_and_scope(self):
        from core.study_lock import lease
        with lease(self.folder):
            with self.assertRaisesRegex(ValueError, "忙"):
                self.run_job()
        self.assertFalse(self.driver.inputs)
        self.options["rounds"] = 1
        with self.assertRaises(ValueError):
            self.run_job()
        self.assertFalse(self.driver.inputs)
        self.options["rounds"] = 2
        self.run_job()
        n = len(self.driver.inputs)
        self.options["web"] = True
        with self.assertRaisesRegex(ValueError, "不匹配"):
            self.run_job()
        self.assertEqual(len(self.driver.inputs),n)

    def test_native_receipts(self):
        from core.research_clients import codex_result, agy_result, web_traces
        events = [{"conversation_id":"a","init":dict(model="A",permission_mode="strict")},
                  dict(event="step_update",step_update=dict(step_type="tool", query="测量方法")),
                  dict(event="result",result=dict(status="SUCCESS",response="text",conversation_id="a"))]
        texts, meta = agy_result(events, "A")
        self.assertEqual(texts,["text"])
        self.assertEqual(meta["web"],[dict(field="query",value="测量方法")])
        events[1]["step_update"]["tool_name"] = "run_command"
        with self.assertRaises(ValueError):
            agy_result(events,"A")
        events.pop(1)
        events[1]["result"]["conversation_id"] = "other"
        with self.assertRaises(ValueError):
            agy_result(events,"A")
        events = [dict(type="thread.started",thread_id="local"),
                  dict(type="item.completed",item=dict(type="agent_message",text="done")),
                  dict(type="turn.completed")]
        texts, meta=codex_result(events, "B")
        self.assertIsNone(meta["actual"])
        events[1]["item"]["type"]="command_execution"
        with self.assertRaises(ValueError):
            codex_result(events,"B")
        self.assertFalse(web_traces([{"response":{"url":"https://example.org/q"},
                                   "headers":{"query":"no"},"url":"https://example.org/?token=secret&auth=k"}]))

    def test_evidence_only_and_existing_material(self):
        job = study.read_json(self.task)
        job["decision"] = "evidence"
        job["inputs"][1]["kind"]="fulltext"
        job["inputs"].pop()
        self.task.write_text(json.dumps(job),encoding="utf8")
        original = self.driver
        class ReadOnly(Script):
            def __call__(self, actor, texts, **kw):
                answers, meta = original(actor, texts, **kw)
                v = json.loads(answers[-1])
                if "decision" in v:
                    v["decision"] = "evidence"
                elif v.get("op")=="research":
                    if "本路补取 doc" in "".join(texts):
                        v=dict(op="submit",report="依据原文",comparison="两个版本",counter="有反例",
                               limits="局部证据",sources=[dict(ref="doc",where="正文",finding="合成数据")],
                               receipts=v["receipts"])
                    else:
                        v=dict(op="need",item="doc",impact="证实范围",receipts=v["receipts"])
                answers[-1]=json.dumps(v)
                return answers,meta
        self.driver=ReadOnly()
        result=self.run_job()
        self.assertEqual(result["phase"], "finished")
        state=study.load(self.folder)
        self.assertFalse(any(l["needs"] or l["runs"] for l in state["lanes"].values()))
        self.assertNotIn("数值和含义", next(p for a,p in original.inputs if "自己的报告作者" in p))

    def test_transient_windows_reader(self):
        import os
        from core.harness import atomic_write
        path=self.root/"state.json"
        path.write_text("old")
        denied = PermissionError()
        denied.winerror = 32
        actual = os.replace
        calls = []
        def once(src, dest):
            calls.append(src)
            if len(calls) == 1:
                raise denied
            return actual(src,dest)
        with patch("core.harness.os.replace",side_effect=once):
            atomic_write(path,"current")
        self.assertEqual(path.read_text(),"current")
        self.assertEqual(calls[0],calls[1])

    def test_failure_return_and_remediation(self):
        original = self.driver
        class Broken(Script):
            def __call__(self, actor, texts, **kw):
                answers,meta=original(actor,texts,**kw)
                v=json.loads(answers[-1])
                if actor=="codex" and v.get("op")=="research" and "失败 r0_v0_b1_q1" not in "".join(texts):
                    v["queries"][0]["sql"]="select null as value from samples"
                    answers[-1]=json.dumps(v)
                return answers,meta
        self.driver=Broken()
        self.run_job()
        state=study.load(self.folder)
        lane=state["lanes"]["codex"]
        self.assertEqual(len(lane["runs"]),2)
        self.assertEqual(lane["versions"][0]["original"]["runs"],["r0_v0_b2_q1"])
        self.assertTrue((self.folder/"runs/codex/r0_v0_b1_q1/rejected.txt").is_file())
        self.assertIn("复算一致",(self.folder/"实验索引.md").read_text(encoding="utf8"))

    def test_stream_progress_and_privacy(self):
        import sys
        import os
        from core.experiment import run_cli
        from core.research_clients import observe_stream
        frames = []
        observer = observe_stream(frames.append)
        messages = [dict(event="step_update",step_update=dict(step_type="thinking",content="private")),
                    dict(event="result",result=dict(status="SUCCESS", response="ok"))]
        payload = "\n".join(json.dumps(m) for m in messages)
        events,_=run_cli([sys.executable,"-I","-B","-c",
                          "import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())"],
                         self.root,dict(os.environ),payload,15,observe=observer)
        self.assertNotIn("private",repr(events))
        cd=[]
        apply=observe_stream(cd.append)
        apply({"type":"thread.started"})
        apply({"type":"turn.completed"})
        self.assertEqual(cd[-1],{"events":2,"results":1})
        self.assertEqual(frames[-1],{"events":2,"results":1})
        with self.assertRaises(TimeoutError):
            run_cli([sys.executable,"-I","-B","-c","import time;time.sleep(12)"],self.root,
                    dict(os.environ),"",0.5,observe=observer)

    def test_method_reference_separate_from_source(self):
        original=self.driver
        class Both(Script):
            def __call__(self,actor,texts,**kw):
                answers,meta=original(actor,texts,**kw)
                v=json.loads(answers[-1])
                if v.get("op")=="submit":
                    v["sources"].append(dict(ref="rules",where="规范",finding="方法参考"))
                    answers[-1]=json.dumps(v)
                return answers,meta
        self.driver=Both()
        self.run_job()
        s=study.load(self.folder)
        for lane in s["lanes"].values():
            version=lane["versions"][0]
            self.assertEqual(version["original"]["method_refs"],["rules"])
            self.assertIn("## 方法及规则引用",version["anonymous"])
            self.assertIn("## 证据定位",version["anonymous"])
        self.assertEqual(study.progress_summary(s)["interruptions"],0)

    def test_rejected_reports_remain_private(self):
        original=self.driver
        class WrongSource(Script):
            sent=False
            def __call__(self,actor,texts,**kw):
                answers,meta=original(actor,texts,**kw)
                v=json.loads(answers[-1])
                if v.get("op")=="submit" and actor=="codex" and not self.sent:
                    self.sent=True
                    v["report"]="未入选的答卷"
                    v["sources"][0]["ref"]="rules"
                    answers[-1]=json.dumps(v)
                return answers,meta
        self.driver=WrongSource()
        self.run_job()
        state=study.load(self.folder)
        m=state["automatic"]["calls"]["codex.0.0.2"]["attempts"]
        self.assertEqual(m[0]["rejected"]["report"],"未入选的答卷")
        self.assertEqual(m[-1]["status"],"returned")
        self.assertFalse(any("未入选的答卷" in p for a,p in original.inputs if a=="antigravity"))

    def test_bounded_optimizer_retry(self):
        from core.study_quality import materialized_retry
        sql = """WITH a AS (SELECT x, 'AS (SELECT )' AS token FROM samples),
                     /* saved */ b(value) AS(SELECT sum(x) AS value FROM a) SELECT value FROM b"""
        variant = materialized_retry(sql,"MemoryError")
        self.assertEqual(variant.count(" MATERIALIZED"),2)
        self.assertIn("'AS (SELECT )'", variant)
        self.assertEqual(variant.replace(" MATERIALIZED",""),sql)
        self.assertIsNone(materialized_retry(sql, "not authorized"))
        self.assertIsNone(materialized_retry(variant,"MemoryError"))
        self.assertIsNone(materialized_retry(sql.replace("WITH","WITH RECURSIVE"),"query_timeout"))
        original = self.driver
        class Expensive(Script):
            def __call__(self, actor, texts, **kw):
                answers,meta = original(actor,texts,**kw)
                v=json.loads(answers[-1])
                if actor=="codex" and v.get("op")=="research":
                    v["queries"][0]["sql"]=sql
                    answers[-1]=json.dumps(v)
                return answers,meta
        def worker(raw,code,cwd,checks):
            if code==sql:
                return dict(executor="public_sql",error="MemoryError", checks=checks)
            return query(raw,code,cwd,checks)
        self.driver=Expensive()
        with patch.object(study,"query",side_effect=worker):
            self.run_job()
        state=study.load(self.folder)
        lane=state["lanes"]["codex"]
        runs=lane["runs"]
        self.assertEqual(len(runs),2)
        self.assertEqual(runs["r0_v0_b1_q1"]["error"],"MemoryError")
        self.assertEqual(runs["r0_v0_b1_q1_m"]["code"],variant)
        self.assertEqual(lane["versions"][0]["original"]["runs"],["r0_v0_b1_q1_m"])
        self.assertTrue(any(variant in p and "失败 r0_v0_b1_q1" in p for _,p in original.inputs))

    def test_large_review_split_verifies_all_attachments(self):
        from core import study_context
        from core.research_records import verify_auto
        with patch.object(study_context,"REREAD_BYTES",2),patch.object(study_context,"APPENDIX_BYTES",1):
            self.run_job("antigravity")
            s=study.load(self.folder)
            verify_auto(s)
            calls=s["automatic"]["calls"]
            tag="antigravity.2.0.1"
            meta=calls[tag]["attempts"][-1]
            self.assertEqual(len(meta["reread"]),1)
            final=study_context.render(calls[tag]["prompt"],meta["reread"],calls)
            self.assertIn(s["lanes"]["codex"]["versions"][0]["anonymous"],final)
            self.assertIn("附件实算依据已另核", final)
            self.assertNotIn(s["lanes"]["antigravity"]["versions"][0]["anonymous"],final)
            runner = auto.Research(self.folder, "antigravity", self.driver, self.options)
            n = len(self.driver.inputs)
            _, followup = study_context.prepare(runner, "antigravity", "antigravity.2.0.2",
                                                calls[tag]["prompt"] + "\n本轮新补验", None)
            self.assertEqual(len(self.driver.inputs), n)
            self.assertEqual(meta["reread"][0]["audit"],followup[0]["audit"])
            self.assertFalse(study_context.same_batch_series(followup[0]["audit"], "antigravity.3.0.2", "antigravity"))
            self.assertFalse(study_context.same_batch_series(followup[0]["audit"], "codex.2.0.2", "codex"))
            del calls[meta["reread"][0]["audit"]]["attempts"][-1]["tail_checked"]
            with self.assertRaises(ValueError):
                verify_auto(s)

    def test_checkpoint_recovery_in_same_process(self):
        from core import study_context
        original=self.driver
        class Compressed(Script):
            dropped=False
            def __call__(self,actor,texts,**kw):
                answers,meta=original(actor,texts,**kw)
                if not self.dropped and actor=="antigravity" and "第 2 轮匿名互审" in "".join(texts):
                    self.dropped=True
                    return ['{"incomplete":true}'],dict(events={"checkpoint":1})
                return answers,meta
        self.driver=Compressed()
        with patch.object(study_context,"APPENDIX_BYTES",1):
            result=self.run_job()
        self.assertEqual(result["phase"],"finished")
        record=study.load(self.folder)["automatic"]["calls"]["antigravity.2.0.1"]["attempts"]
        self.assertEqual([r["status"] for r in record],["failed","returned"])
        self.assertEqual(len(record[-1]["reread"]),1)
        self.assertEqual(verify_zip(self.root/"run.zip")["integrity"],"ok")
