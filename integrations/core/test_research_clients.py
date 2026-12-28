"""Synthetic stream fixtures. No client launch or stored session data."""
import unittest
from copy import deepcopy

from core.research_clients import codex_result, observe_stream


def item(kind, typ, key, **kw):
    return dict(type="item." + kind, item=dict(type=typ, id=key, **kw))


def frame(key="e", page="w", action="search"):
    return [item("started","tool_call",key,tool="exec"),
            item("started","web_search",page,call_id="call-"+page),
            item("completed","web_search",page,call_id="call-"+page,
                 action=dict(type=action,query="example")),
            item("completed","tool_call",key,tool="exec")]


def check(body, web=True):
    observe = observe_stream(None)
    events = [dict(type="thread.started",thread_id="session"),dict(type="turn.started"),
              *deepcopy(body),item("completed","agent_message","a",text="done"),
              dict(type="turn.completed")]
    return codex_result([observe(e) for e in events], "test", web=web)


class WebScope(unittest.TestCase):
    def test_native_and_enveloped(self):
        out, meta = check(frame()+frame("e2","w2","open_page")+frame("e3","w3","find_in_page"))
        self.assertEqual(out, ["done"])
        self.assertEqual(meta["scope"], dict(web_envelopes=3,native_web=3))
        self.assertEqual(meta["web"],[dict(field="query",value="example")])
        self.assertNotIn("call-w",str(meta))
        self.assertEqual(check(frame()[1:3])[1]["scope"]["web_envelopes"], 0)
        self.assertEqual(check([], False)[0], ["done"])
        pair = frame()[:2] + frame("e2","w2")[1:3]+frame()[2:]
        self.assertEqual(check(pair)[1]["scope"]["native_web"], 2)

    def test_never_generic(self):
        for body in [frame()[::3],frame()[:1],frame()[:-1],frame()[1:],frame()+frame(),
                     frame()[:1]+frame("e2","w2")+frame()[1:],
                     frame("e","w","unknown"),[dict(type="error")],[dict(type="turn.failed")],
                     [dict(type="thread.started",thread_id="other")]]:
            with self.subTest(body=body),self.assertRaises(ValueError):
                check(body)
        for body in [frame(),frame()[1:3]]:
            with self.assertRaises(ValueError):
                check(body, False)
        for index,patch in [(0,dict(tool="shell")),(3,dict(args={})),(0,dict(command="x")),
                            (3,dict(id="other")),(2,dict(call_id="other")),(1,dict(id="e"))]:
            data=frame()
            data[index]["item"].update(patch)
            with self.assertRaises(ValueError):
                check(data)

    def test_nested_or_incomplete_out_of_scope(self):
        for typ in ("command_execution","mcp_tool_call","file_change","collab_tool_call","error","unknown"):
            for state in ("started","updated","completed"):
                with self.subTest(typ=typ,state=state),self.assertRaises(ValueError):
                    check(frame()[:1]+[item(state,typ,"x")]+frame()[1:])

    def test_no_raw_payload(self):
        step = observe_stream(None)(item("completed","tool_call","e",tool="exec",argv="private"))
        self.assertEqual(step["item"],dict(type="tool_call"))

    def test_boundary_reasons_and_fixed_counters(self):
        for body, error in [(frame()[::3], "未含原生检索"),
                            (frame()[:2]+frame()[-1:], "内部检索未闭合"),
                            (frame()[:-1]+frame("x")[-1:], "首尾编号"),
                            (frame(action="other"), "检索动作")]:
            with self.assertRaisesRegex(ValueError, error):
                check(body)
        progress = []
        observe = observe_stream(progress.append)
        for evt in frame()[::3]+frame(action="private")+[dict(type="turn.completed")]:
            observe(evt)
        self.assertEqual(progress[-1]["without_web"], 1)
        self.assertEqual(progress[-1]["action_unclassified"], 1)
        self.assertNotIn("private", str(progress))

    def test_scope_notice(self):
        from core.research_delivery import pack
        for actor, web in [("codex", False), ("codex", True), ("antigravity", True)]:
            turns, _, meta = pack("task", actor, 512, web)
            self.assertEqual("每次工具调用" in turns[0], actor=="codex" and web)
            self.assertEqual("禁止调用工具" in turns[0], not web)
            self.assertEqual(meta["frames"][0]["size"], 4)
            wording = "research searches " + "核查" * 6200
            long, _, receipt = pack(wording, actor, 12000, web)
            self.assertEqual("分批回执" in long[-1], actor=="codex" and web)
            self.assertEqual(sum(row["size"] for row in receipt["frames"]), len(wording.encode()))
