"""Offline regression tests for client selection, isolation, review and replay."""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import tomllib

from core import study, study_auto, test_study_auto, kimi_client
from core.participants import roster, peer_packet
from core.research_clients import Clients
from core.research_delivery import pack, unpack
from core.research_records import verify_auto
from core.study_archive import verify_zip


class Participants(unittest.TestCase):
    setUp = test_study_auto.AutomationTests.setUp
    run_job = test_study_auto.AutomationTests.run_job

    def select(self, selection):
        job = json.loads(self.task.read_bytes())
        job["participants"] = selection
        self.task.write_text(json.dumps(job), encoding="utf8")
        self.driver.preflight = lambda: dict(models={a: "fixture-" + a for a in selection})

    def test_kimi_host_four_lanes_each_reviews_every_other_lane(self):
        names = {"codex": {}, "kimi-code": {}, "antigravity": {},
                 "fourth": {"client": "kimi-code", "model": "k3.2-flash"}}
        self.select(names)
        base = self.driver
        marks = dict(zip(names, "甲乙丙丁"))

        class Distinct:
            preflight = staticmethod(base.preflight)

            def __call__(self, actor, texts, **kwargs):
                replies, meta = base(actor, texts, **kwargs)
                value = json.loads(replies[-1])
                for field in ("report", "reply"):
                    if field in value:
                        value[field] = "原文-" + marks[actor] + field
                replies[-1] = json.dumps(value)
                return replies, meta

        self.driver = Distinct()
        self.options["frame_bytes"] = 2048
        self.assertEqual(self.run_job("kimi-code")["integrity"], "ok")
        state = study.load(self.folder)
        self.assertEqual(set(state["lanes"]), set(names))
        self.assertEqual(verify_zip(self.root / "run.zip")["integrity"], "ok")
        self.assertEqual(len(state["rounds"]), 2)
        for actor, lane in state["lanes"].items():
            for n, kind in enumerate(("report", "reply"), 1):
                text = lane["inbox"][f"peer:{n}"]
                self.assertEqual(text, peer_packet(state, actor, n))
                for other, mark in marks.items():
                    self.assertEqual(text.count("原文-" + mark + kind), int(actor != other))
                    self.assertNotIn(other, text)
        for actor, prompt in base.inputs:
            if "你是独立研究者" in prompt:
                self.assertNotIn("原文-", prompt)
                self.assertNotIn("k3.2-flash", prompt)
        summary = state["automatic"]["calls"]["summary"]
        original = summary["prompt"]
        summary["prompt"] = original.replace("原文-丙reply", "")
        with self.assertRaisesRegex(ValueError, "主持投递遗漏"):
            verify_auto(state)
        summary["prompt"] = original
        state["lanes"]["codex"]["inbox"]["peer:2"] = "遗漏第三路"
        with self.assertRaises(ValueError):
            verify_auto(state)

    def test_three_lanes_stop_before_review_and_resume_only_unfinished(self):
        names = ["codex", "kimi-code", "antigravity"]
        self.select(names)
        base = self.driver

        class StopOne:
            preflight = staticmethod(base.preflight)

            def __call__(self, actor, texts, **kwargs):
                if actor == "kimi-code":
                    raise ValueError("客户端配额或速率受限")
                return base(actor, texts, **kwargs)

        self.driver = StopOne()
        with self.assertRaisesRegex(ValueError, "额度"):
            self.run_job()
        s = study.load(self.folder)
        self.assertEqual(s["phase"], "independent")
        self.assertTrue(all(not v.get("inbox") for v in s["lanes"].values()))
        self.assertEqual(len(s["automatic"]["calls"]["kimi-code.0.0.1"]["attempts"]), 1)
        self.assertEqual(sum(v["sealed"] for v in s["lanes"].values()), 2)
        self.select(["codex", "kimi-code"])
        with self.assertRaisesRegex(ValueError, "不匹配"):
            self.run_job()
        self.driver = base
        self.select(names)
        base.inputs.clear()
        self.run_job()
        self.assertEqual({a for a,p in base.inputs if "你是独立研究者" in p}, {"kimi-code"})
        self.assertEqual(len(study.load(self.folder)["rounds"][-1]["replies"]), 3)

    def test_pair_never_calls_unselected_client(self):
        self.select(["codex", "kimi-code"])
        self.run_job()
        self.assertEqual({a for a,_ in self.driver.inputs}, {"codex", "kimi-code"})
        with self.assertRaisesRegex(ValueError, "未参与"):
            study.handle(self.folder, "antigravity", {"op":"status"})
        self.assertNotIn("匿名作者", study.load(self.folder)["lanes"]["codex"]["inbox"]["peer:1"])

    def test_no_inferred_live_pair(self):
        opts = SimpleNamespace(live=True, agy=None, auto=self.task, **self.options)
        with patch("core.research_clients.Clients.preflight", side_effect=AssertionError("no dispatch")):
            self.assertFalse(study_auto.command(self.folder, "codex", opts)["dispatched"])
            self.assertFalse(self.folder.exists())

    def test_selection_and_anonymity(self):
        for invalid in [["codex"], ["codex","codex"], ["x","codex"], ["kimi-code","antigravity"],
                        {"codex":{}, "audit":{"client":"kimi-code"}},
                        {"codex":{}, "antigravity":{"client":"kimi-code"}},
                        {"codex":{}, "a.b":{"client":"codex"}}, {"codex":{}, "kimi-code":{"model":"--help"}}]:
            with self.assertRaises(ValueError):
                roster({"participants":invalid}, "codex")
        self.assertNotRegex(study.anonymous("Kimi Code，kimi-code/k3.1-pro，K3.1 Pro 和 GPT-6.3-astra"),
                            r"(?i)kimi|gpt|k3\.1")

    def test_lazy_preflight_and_actual_client_key(self):
        routes = roster({"participants":{"kimi-code":{}, "extra":{"client":"kimi-code"}}}, "kimi-code")
        with patch("antigravity.bridge.cli_path", side_effect=AssertionError("unselected")), \
             patch("codex.bridge.find_codex_exe", side_effect=AssertionError("unselected")), \
             patch("core.kimi_client.Kimi") as client:
            k = client.return_value
            k.model, k.effort = "k3.1-pro", "max"
            k.preflight.return_value = "2.11.1"
            k.run.return_value = (["ok"], {"events":{}})
            driver = Clients(None, routes)
            self.assertEqual(driver.preflight()["efforts"], {"kimi-code":"max", "extra":"max"})
            _, meta = driver("extra", ["one"], web=False, timeout=2)
            self.assertEqual((meta["client"], meta["effort"]), ("kimi-code","max"))


class KimiTests(unittest.TestCase):
    def test_effort_model_and_no_tool_expansion(self):
        m = dict(model="k3.1-pro", max_context_size=50000, support_efforts=["high","max"],
                 capabilities=["thinking","tool_use","dynamically_loaded_tools"])
        models = {m["model"]:m}
        cfg = dict(default_model="kimi-code/k3.1-pro", thinking={"effort":"high"})
        self.assertEqual(kimi_client.selected(cfg, models, {}), ("k3.1-pro","high"))
        self.assertEqual(kimi_client.selected(cfg, models, {"effort":"max"}), ("k3.1-pro","max"))
        for bad in ({"model":"k3"}, {"effort":"low"}):
            with self.assertRaises(ValueError):
                kimi_client.selected(cfg, models, bad)
        text = kimi_client.local_config("k3.1-pro",m,"max",False)
        self.assertEqual(tomllib.loads(text)["thinking"]["effort"],"max")
        self.assertNotIn("dynamically_loaded_tools", text)
        self.assertNotIn("services", text)
        self.assertEqual(cfg["thinking"]["effort"],"high")

    def test_stream_json_complete_only(self):
        start = dict(role="meta",type="system.version",version="2.11.1")
        end = dict(role="meta", type="session.resume_hint", session_id="isolated")
        answer = dict(role="assistant",content="{}")
        call = dict(role="assistant",tool_calls=[dict(id="t",function=dict(name="WebSearch",
                    arguments=json.dumps({"query":"science"})))])
        tool = dict(role="tool",tool_call_id="t",content="not persisted")
        def read(events, web=False):
            return kimi_client.result(events, "k3.1-pro", "2.11.1", web)
        answers, receipt = read([start,call,tool,answer,end], True)
        self.assertEqual(answers, ["{}"])
        self.assertIsNone(receipt["actual"])
        self.assertNotIn("not persisted", str(receipt))
        self.assertEqual(receipt["web"][0]["value"],"science")
        for bad in [[start,answer], [start,call,tool,answer,end], [start,answer,answer,end],
                    [start,dict(answer,session_id="different"),end], [start,tool,answer,end]]:
            with self.assertRaises(ValueError):
                read(bad)
        call["tool_calls"][0]["function"]["name"]="Shell"
        with self.assertRaises(ValueError):
            read([start,call,tool,answer,end],True)

    def test_one_stdin_request_all_frame_receipts(self):
        texts, codes, meta = pack("合成材料" * 1000, "kimi-code", 1024)
        self.assertGreater(len(codes), 1)
        self.assertEqual(len(texts), 1)
        for fields in (codes[:-1], codes[::-1]):
            with self.assertRaises(ValueError):
                unpack("kimi-code",[json.dumps(dict(receipts=fields))],codes,meta)
        self.assertEqual(unpack("kimi-code",[json.dumps(dict(receipts=codes))],codes,meta),{})
