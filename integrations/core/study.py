"""Owner-side local broker. No network or credential access."""
from __future__ import annotations

from contextlib import contextmanager
import json
from pathlib import Path
import re
import secrets
import time
from tempfile import TemporaryDirectory

from . import experiment
from .harness import (atomic_write, digest, inside, now, privacy_scan, read_json,
                      require, safe_name, write_json)
from .study_assets import BINARY, asset, chunk, make_brief, nonempty, query, snapshot
from .participants import LEGACY, peer_packet, roster

PARTIES = LEGACY  # original offline fixtures and pre-selection studies
IDENTITY = re.compile(r"(?i)(?<![a-z])(?:codex|antigravity|chatgpt|gemini|claude|gpt|kimi(?:[ -]code)?|moonshot|k3[.-]\d+[- ]?pro)(?:[-_.][a-z0-9]+)*(?![a-z])")
SCHEMA = "independent-research-v1"


def fingerprint(obj):
    return digest(json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode())


def commit(folder, state):
    write_json(folder / "study.json", dict(state=state, sha256=fingerprint(state)))


def load(folder):
    obj = read_json(inside(folder, "study.json"))
    state = obj["state"]
    require(state["schema"] == SCHEMA and obj["sha256"] == fingerprint(state), "场次记录不完整或已改变")
    require(digest(inside(folder, "BRIEF.md").read_bytes()) == state["brief_sha256"], "提问已改变")
    return state


@contextmanager
def transaction(folder):
    if (folder / ".writer").exists():
        from .study_lock import lease
        with lease(folder, writer=True):
            state = load(folder)
            require("automatic" in state, "非自动场次不得使用自动写入锁")
            yield state
            commit(folder, state)
        return
    # Never clear a lock found at startup. Check the owner before any recovery.
    lock = folder / ".busy"
    until = time.monotonic() + 15
    while True:
        try:
            with lock.open("xb"):
                break
        except FileExistsError:
            if time.monotonic() >= until:
                raise ValueError("场次忙或上次写入中断，请先查状态，勿重复派发") from None
            time.sleep(0.04)
    try:
        state = load(folder)
        yield state
        commit(folder, state)
    finally:
        lock.unlink()


def create(folder, host, spec, source, *, automatic=None):
    routes = roster(spec, host)
    require(not folder.exists(), "场次编号已用")
    require(spec.get("mode") in {"explore", "verify", "limited"}, "需要主持者指定研究问题类型")
    require(set(spec) <= {"question", "facts", "work", "scope", "mode", "decision", "reason",
                          "inputs", "library", "authorization", "simulation", "participants"}, "存在未识别字段，请审查投递范围")
    nonempty(spec, "authorization")
    require(isinstance(spec.get("simulation"), bool), "显式标注模拟或实际工作")
    brief = make_brief(spec)
    with TemporaryDirectory(dir=folder.parent, prefix=".prepare-") as tmp:
        stage = Path(tmp) / "case"
        stage.mkdir()
        catalog = snapshot(stage, spec, Path(source))
        atomic_write(stage / "BRIEF.md", brief, exclusive=True)
        private = {k: spec[k] for k in ("authorization", "reason", "decision", "mode", "simulation")}
        state = dict(schema=SCHEMA, created=now(), host=host, question=spec["question"],
                     catalog=catalog, brief_sha256=digest(brief.encode()), **private,
                     lanes={name: dict(actions=[], versions=[], reads={}, runs={}, needs=[], sealed=False)
                            for name in routes}, rounds=[], phase="independent")
        if "participants" in spec:
            state["participants"] = routes
            if automatic is None:
                state["order"] = list(routes)
                secrets.SystemRandom().shuffle(state["order"])
        if automatic is not None:
            state["automatic"] = automatic
            atomic_write(stage / ".writer", b"0", exclusive=True)
        commit(stage, state)
        stage.rename(folder)
    return status(state)


def status(state):
    return dict(phase=state["phase"], submitted=sum(lane["sealed"] for lane in state["lanes"].values()),
                rounds=len(state["rounds"]), simulation=state["simulation"], accepted=False)


def progress_summary(state):
    """Owner-only operational status. Never expose participant drafts to the other lane."""
    result = status(state)
    calls = state.get("automatic", {}).get("calls", {})
    attempts = [step for job in calls.values() for step in job["attempts"]]
    result.update(participants=list(state["lanes"]), completed=sum("reply" in job for job in calls.values()),
                  interruptions=sum(step["status"] in {"failed", "interrupted"} for step in attempts),
                  pending=[name for name, job in calls.items() if job["attempts"][-1]["status"] == "pending"],
                  verified_frames=sum(len(m["frames"]) for m in attempts if m.get("verified")),
                  unresolved=sum(not v.get("resolved") for lane in state["lanes"].values() for v in lane["needs"]),
                  experiments=sum(len(lane["runs"]) for lane in state["lanes"].values()),
                  failed=sum("error" in r for lane in state["lanes"].values() for r in lane["runs"].values()))
    if result["pending"]:
        result["in_flight"] = {name: dict(attempt=len(calls[name]["attempts"]),
            **{k:v for k,v in calls[name]["attempts"][-1].items() if k in ("start", "timeout", "stream")})
            for name in result["pending"]}
    return result


def get_run(lane, name):
    require(name in lane["runs"], "缺少本路运行")
    return lane["runs"][name]


def complete(lane, key):
    spans = lane["reads"].get(key, [])
    end = 0
    for start, stop, size in sorted(spans):
        if start > end:
            return False
        end = max(end, stop)
    return bool(spans) and end == spans[0][2]


def progress(lane, key, reply):
    lane["reads"].setdefault(key, []).append(
        [reply["offset"], reply["offset"] + len(reply["text"]), reply["total"]])
    return reply


def anonymous(text):
    require(not privacy_scan(text), "含需人工处理的身份、路径或敏感内容")
    return IDENTITY.sub("〔匿名〕", text)


def dossier(lane, submission):
    # No platform fields, original file names, events, private requests or system paths.
    pieces = ["# 匿名研究报告", submission["report"]]
    for entry in submission["sources"]:
        heading = ("## 方法及规则引用" if entry["ref"] in submission.get("method_refs", [])
                   else "## 证据定位")
        pieces.extend([heading, entry["ref"] + " · " + entry["where"], entry["finding"]])
        if entry.get("quote"):
            pieces.append("原文摘录　" + entry["quote"])
    for field, title in [("comparison", "方法与证据比较"), ("counter", "反证或替代解释"),
                         ("limits", "边界和未决项")]:
        pieces.extend(["## " + title, submission[field]])
    for num, name in enumerate(submission.get("runs", []), 1):
        run = get_run(lane, name)
        pieces.append(f"## 实验 {num}")
        pieces.extend([run["ref"], run.get("design", "独立实验"), run["code"], run["result"]])
    return anonymous("\n\n".join(pieces) + "\n")


def check_submission(folder, state, lane, req):
    require(complete(lane, "brief"), "提问尚未完整返回")
    nonempty(req, "report", "comparison", "counter", "limits")
    require(isinstance(req.get("sources"), list) and req["sources"], "需提供可追溯的依据")
    kinds = set()
    for entry in req["sources"]:
        nonempty(entry, "ref", "where", "finding")
        ref = entry["ref"]
        require(ref in state["catalog"] and ref in lane["reads"], "引用了本路未查阅的材料")
        info = state["catalog"][ref]
        if info["kind"] in ("method", "rule"):
            require("automatic" in state and complete(lane, ref), "方法和规则不能冒充原始证据")
        if "quote" in entry:
            nonempty(entry, "quote")
            require(info["ext"] not in BINARY, "直接引文核对需提供文本或同版全文")
            original = asset(folder, info).read_bytes().decode("utf-8")
            require(any(entry["quote"] in original[start:stop] for start, stop, _ in lane["reads"][ref]),
                    "直接引文与实际返回的原文区间不匹配")
        kinds.add(info["kind"])
    require(kinds - {"method", "rule"}, "方法和规则不能冒充原始证据")
    readable = {v["kind"] for v in state["catalog"].values() if v["ext"] not in BINARY}
    primary = "source" if "source" in readable else "fulltext" if "fulltext" in readable else None
    if primary:
        require(primary in kinds, "有可读原件时须给出原文定位")
    elif any(a["kind"] in {"source", "fulltext"} for a in state["catalog"].values()):
        require("source" in kinds, "有原件时须给出原文定位")
    if state["mode"] != "limited":
        require(all(complete(lane, key) for key, meta in state["catalog"].items()
                    if meta["kind"] == "rule"), "本路尚未收齐适用规则")
    runs = req.get("runs", [])
    require(isinstance(runs, list) and len(set(runs)) == len(runs), "运行编号须唯一")
    if state["decision"] == "experiment":
        require(runs, "尚无成功执行的实验依据")
    for name in runs:
        run = get_run(lane, name)
        require(run.get("result") and not run.get("error") and run["executor"] in
                {"public_sql", "autonomous_workspace_exec"}, "失败、代跑或仅交代码不能作为独立执行")
        require(complete(lane, "run:" + name), "先收齐本路实验结果")
    require(not missing_evidence(lane), "尚缺必需证据，请先补齐并查阅或保留未完成状态")


def require_materials(state, reason="研究已暂停，等待补齐必需材料"):
    require(not any(n["blocking"] and not n.get("resolved")
                    for lane in state["lanes"].values() for n in lane["needs"]), reason)


def missing_evidence(lane):
    return any(n["blocking"] and n.get("resolved") not in lane["reads"] for n in lane["needs"])


def read_item(folder, state, lane, req):
    key = req["ref"]
    offset = req.get("offset", 0)
    if key.startswith("run:"):
        run = get_run(lane, key[4:])
        raw = (run.get("result") or run["error"]).encode()
        binary = False
    elif key.startswith("peer:"):
        require(key in lane.get("inbox", {}), "本路尚未收到该匿名材料")
        raw, binary = lane["inbox"][key].encode(), False
    elif key == "brief":
        raw = (state["automatic"]["brief"].encode() if state.get("automatic", {}).get("brief")
               else (folder / "BRIEF.md").read_bytes())
        binary = False
    else:
        require(key in state["catalog"], "请求不在本场获准清单内")
        meta = state["catalog"][key]
        raw = asset(folder, meta).read_bytes()
        binary = meta["ext"] in BINARY
    return progress(lane, key, chunk(raw, binary, offset))


def search(folder, state, req):
    needle = req.get("q", "").casefold()
    results = []
    for key, info in state["catalog"].items():
        if req.get("kind") and info["kind"] != req["kind"]:
            continue
        if needle not in (key + " " + info["title"]).casefold():
            if info["kind"] not in {"source", "fulltext"} or info["ext"] in BINARY:
                continue
            if needle not in asset(folder, info).read_text(encoding="utf-8-sig").casefold():
                continue
        results.append(dict(ref=key, **info))
    return dict(matches=results)


def calculate(folder, state, actor, lane, req):
    require(state["decision"] == "experiment", "本场无实验权限")
    name = safe_name(req["id"])
    require(name not in lane["runs"], "新尝试需使用新编号")
    nonempty(req, "ref", "sql", "design")
    meta = state["catalog"].get(req["ref"], {})
    require(meta.get("kind") == "data" and meta["ext"] == ".csv", "只允许查询本场获准的 CSV")
    raw = asset(folder, meta).read_bytes()
    run = query(raw, req["sql"], folder, req.get("checks"))
    lane["runs"][name] = dict(designer=actor, ref=req["ref"], design=req["design"],
                              code=req["sql"], **run)
    return dict(id=name, ok="result" in run, error=run.get("error"), ref="run:" + name)


def import_native(folder, state, actor, lane, req):
    """Owner imports a completed, independently verified native run. No execution here."""
    require(state["decision"] == "experiment", "尚未获准实验")
    name = safe_name(req["id"])
    require(name not in lane["runs"], "运行已登记")
    source = inside(folder, "native/" + actor + "/" + name)
    record = experiment.inspect(source, actor)["data"]
    require(record["status"] == "returned", "未获得原生执行回执")
    require(any(e.get("start") and e.get("end") and e.get("status") == "ok"
                and e.get("exit_code") == 0 for e in record["execution"]), "缺少成功运行的起止事件")
    inputs = record["request"]["inputs"]
    registered = {v["sha256"] for v in state["catalog"].values() if v["kind"] in {"data", "code"}}
    require(inputs and set(inputs.values()) <= registered, "原生实验输入与获准版本不匹配")
    for meta in state["catalog"].values():
        if meta["sha256"] in inputs.values():
            asset(folder, meta)
    files = experiment._files(inside(source, "artifacts"), record["artifacts"])
    scripts, results = [], []
    for key, data in files.items():
        (scripts if Path(key).suffix.lower() in {".py", ".r", ".m", ".jl"} else results).append(
            data.decode("utf-8-sig"))
    require(scripts and results, "需同时交付实现和结果")
    lane["runs"][name] = dict(
        designer=actor, executor=record["execution_provenance"], receipt=record,
        artifacts={key: data.decode("utf-8") for key, data in files.items()},
        ref="、".join(sorted(k for k, v in state["catalog"].items() if v["sha256"] in inputs.values())),
        code="\n\n".join(scripts), result="\n\n".join(results),
        prompt=(source / "BRIEF.md").read_text(encoding="utf8"),
        report=(source / "REPORT.md").read_text(encoding="utf8"),
    )
    return dict(ok=True, ref="run:" + name)


def cross_review(state, req):
    lanes = state["lanes"]
    require(state["phase"] in {"sealed", "responded"}, "仍有未完成的独立研究或互审")
    nonempty(req, "focus")
    require(req.get("approved") is True, "先复核匿名材料和分享范围")
    focus = anonymous(req["focus"])
    number = len(state["rounds"]) + 1
    state["rounds"].append(dict(focus=req["focus"], shared=focus, replies={}))
    for actor, lane in lanes.items():
        body = peer_packet(state, actor, number)
        lane.setdefault("inbox", {})["peer:" + str(number)] = body
    state["phase"] = "review"


def respond(state, lane, actor, req):
    require(state["phase"] == "review", "未进入互审")
    current = state["rounds"][-1]
    require(actor not in current["replies"], "本轮已作答")
    key = "peer:" + str(len(state["rounds"]))
    require(not missing_evidence(lane), "补验仍有必需缺件")
    require(complete(lane, key) and req.get("received") == digest(lane["inbox"][key].encode()),
            "尚未收齐对方材料或回传版本不一致")
    nonempty(req, "reply", "evidence", "change")
    parts = [req["reply"], "## 核对依据", req["evidence"], "## 维持或订正的理由", req["change"]]
    for name in req.get("runs", []):
        run = get_run(lane, name)
        require("result" in run and complete(lane, "run:" + name), "尚未获得补验结果")
        parts.extend([run.get("design", "补充实验"), run["code"], run["result"]])
    current["replies"][actor] = dict(original=req, anonymous=anonymous("\n\n".join(parts)))
    if current["replies"].keys() == state["lanes"].keys():
        state["phase"] = "responded"


def operate(folder, state, actor, lane, req):
    op = req["op"]
    phase = state["phase"]
    if op in {"search", "read", "sql"}:
        require_materials(state, "本场研究已暂停")
    if op == "prompt":
        reply = read_item(folder, state, lane, dict(ref="brief", offset=req.get("offset", 0)))
        reply.update(phase=phase, inbox=list(lane.get("inbox", {})),
                     needs=lane["needs"], feedback=lane.get("feedback"),
                     focus=state["rounds"][-1]["shared"] if state["rounds"] else None)
        return reply
    if op == "search":
        return search(folder, state, req)
    if op == "read":
        return read_item(folder, state, lane, req)
    if op == "history":
        return dict(actions=lane["actions"].copy(), runs=list(lane["runs"]),
                    reports=[v["original"] for v in lane["versions"]],
                    replies=[r["replies"][actor]["original"] for r in state["rounds"]
                             if actor in r["replies"]])
    if op == "submit":
        require(phase == "independent" and not lane["sealed"], "不可覆盖已封存成果")
        check_submission(folder, state, lane, req)
        require("method_refs" not in req, "方法与原始证据由保管端按清单区分")
        if "automatic" in state:
            refs = [entry["ref"] for entry in req["sources"]
                    if state["catalog"][entry["ref"]]["kind"] in {"method", "rule"}]
            if refs:
                req["method_refs"] = refs
        body = dossier(lane, req)
        lane["versions"].append(dict(at=now(), original=req, anonymous=body))
        lane["sealed"] = True
        if all(item["sealed"] for item in state["lanes"].values()):
            state["phase"] = "sealed"
        return dict(sealed=True)
    if op == "reply":
        respond(state, lane, actor, req)
        return dict(submitted=True)
    require((phase == "independent" and not lane["sealed"]) or
            (phase == "review" and actor not in state["rounds"][-1]["replies"]), "本阶段不可更改研究成果")
    if op == "sql":
        return calculate(folder, state, actor, lane, req)
    if op == "native":
        return import_native(folder, state, actor, lane, req)
    if op == "need":
        require(state["mode"] != "limited", "限定材料评议不能扩大材料范围")
        nonempty(req, "item", "impact")
        require(type(req.get("blocking")) is bool, "标明是否为必需证据")
        require(not any(n["item"] == req["item"] and not n.get("resolved") for n in lane["needs"]),
                "已有同项缺件，停止自动重试")
        lane["needs"].append({k: req[k] for k in ("item", "impact", "blocking")})
        return dict(index=len(lane["needs"]) - 1, pending=True)
    raise ValueError("未支持的研究操作")


def control(state, req):
    op = req["op"]
    if op == "round":
        cross_review(state, req)
    elif op == "return":
        require(state["phase"] == "sealed", "仅能在首次互审之前退回补证")
        nonempty(req, "feedback")
        lane = state["lanes"][req["to"]]
        lane.update(sealed=False, feedback=anonymous(req["feedback"]))
        state["phase"] = "independent"
    elif op == "finish":
        require(state["phase"] == "responded" and len(state["rounds"]) >= 2, "尚缺多轮实质互审")
        nonempty(req, "conclusion", "basis", "disputes")
        state.update(phase="finished", conclusion=req)
    elif op == "stop":
        nonempty(req, "reason")
        state.update(phase="incomplete", stop=req["reason"])
    state.setdefault("controls", []).append(dict(at=now(), request=req))
    return status(state)


def handle(folder, actor, req, *, owner=False, managed=False):
    """Fixed actor, never taken from a participant request. Only a trusted process owns folder."""
    require(isinstance(req, dict), "请求格式不符")
    op = req.get("op")
    if op in {"status", "preview", "needs", "inspect", "archive"}:
        state = load(folder)
        require(actor in state["lanes"], "该路未参与本场")
    if op == "status":
        return status(state)
    if op == "preview":
        require(owner and actor == state["host"] and state["phase"] in {"sealed", "responded"},
                "需收齐本轮全部提交后主持方才能审查")
        return {name: (lane["versions"][-1]["anonymous"] if not state["rounds"]
                       else state["rounds"][-1]["replies"][name]["anonymous"])
                for name, lane in state["lanes"].items()}
    if op == "needs":
        require(owner, "仅保管端能查看本路缺件")
        return state["lanes"][actor]["needs"]
    if op == "inspect":
        require(owner, "仅限本地保管端")
        return verify(folder)
    if op == "archive":
        require(owner, "仅限本地保管端")
        from .study_archive import publish
        return publish(folder)
    require(owner or op in {"prompt", "history", "search", "read", "sql", "need", "submit", "reply"},
            "该操作不能由研究会话发起")
    with transaction(folder) as state:
        require(actor in state["lanes"], "该路未参与本场")
        if "automatic" in state and not managed:
            require(owner and op in {"supply", "stop"}, "自动场次只允许专用协调器推进")
        require(state["phase"] not in {"finished", "incomplete"}, "该场次已结束，请使用新编号")
        if op in {"round", "return", "finish", "stop"}:
            require(actor == state["host"], "仅主持端可组织讨论")
            return control(state, req)
        lane = state["lanes"][actor]
        if op == "supply":
            require(state["mode"] != "limited" and (not lane["sealed"] or
                    (state["phase"] == "review" and actor not in state["rounds"][-1]["replies"])),
                    "不可向限定或已封存场次添加材料")
            # Trusted operator only, after checking the specific request and the new source.
            from .study_assets import supplement
            return supplement(folder, lane, actor, req, state["catalog"])
        view = dict(state, catalog=state["catalog"] | lane.get("extra", {}))
        result = operate(folder, view, actor, lane, req)
        state["phase"] = view["phase"]
        receipt = dict(at=now(), phase=state["phase"], op=op, response_sha256=fingerprint(result))
        if op not in {"submit", "reply"}:
            receipt["request"] = req
        if op == "read" or op == "prompt":
            receipt["returned"] = {k: result[k] for k in ("offset", "next", "sha256", "total")}
        if op == "search":
            receipt["matches"] = [m["ref"] for m in result["matches"]]
        lane["actions"].append(receipt)
        return result


def verify(folder):
    state = load(folder)
    items = list(state["catalog"].values())
    for lane in state["lanes"].values():
        items.extend(lane.get("extra", {}).values())
    for meta in items:
        asset(folder, meta)
    return dict(**status(state), records=len(items), integrity="ok", sha256=fingerprint(state))


def register(sub):
    p = sub.add_parser("research", help="本地独立研究、工具请求、匿名互审与归档")
    p.add_argument("--root", type=Path)
    p.add_argument("--id")
    kind = p.add_mutually_exclusive_group(required=True)
    kind.add_argument("--list", action="store_true", help="只列本机可选客户端和模型，不发起请求")
    kind.add_argument("--init", type=Path, help="主持者批准的本地任务 JSON")
    kind.add_argument("--auto", type=Path, help="R23 本轮授权的自动研究任务 JSON，可原命令续跑")
    p.add_argument("--live", action="store_true", help="明确授权本场所选各路真实调用和匿名互审")
    p.add_argument("--lane", help="同一客户端的额外研究路标识，默认沿用客户端名")
    p.add_argument("--agy", help="官方 agy 程序的绝对路径")
    p.add_argument("--web", action="store_true", help="允许本场使用原生公开检索")
    p.add_argument("--rounds", type=int, default=2)
    p.add_argument("--timeout", type=int, default=1200)
    p.add_argument("--frame-bytes", type=int, default=112000)
    p.add_argument("--steps", type=int, default=12, help="每路每阶段允许的研究交互次数")
    kind.add_argument("--request", type=Path, help="本地保管程序的单次请求 JSON")
    kind.add_argument("--channel", action="store_true", help="本路研究者 JSONL 通道，禁止管理操作")
    kind.add_argument("--verify-zip", action="store_true")
    kind.add_argument("--progress", action="store_true", help="仅本地查看进度与失败数，不显示研究正文")
    kind.add_argument("--publish-to", type=Path, help="只为本次新场次创建问答与归纳")
    p.add_argument("--packages", type=Path, help="新原件包存放目录，与 --publish-to 配合使用")


def cli(args, actor):
    import sys
    if getattr(args, "list", False):
        from .participants import choices
        return choices()
    require(args.root and args.id, "请提供场次目录和编号")
    root = args.root.resolve(strict=True)
    folder = inside(root, safe_name(args.id))
    if getattr(args, "lane", None):
        spec = read_json(args.auto or args.init) if args.auto or args.init else load(folder)
        name = args.lane
        require(roster(spec, name)[name]["client"] == actor, "研究路与客户端不符")
        actor = name
    require(bool(args.publish_to) == bool(args.packages), "发布时须成对指定讨论目录与原件包目录")
    if args.progress:
        return progress_summary(load(folder))
    if args.auto:
        from .study_auto import command
        return command(folder, actor, args)
    require(not args.live and not args.web and not args.agy, "客户端参数只属于自动研究入口")
    if args.publish_to:
        from .study_archive import file_in_project
        return file_in_project(folder, args.publish_to, args.packages)
    if args.init:
        spec = read_json(args.init)
        if "participants" not in spec:
            from .participants import choices
            return choices()
        return create(folder, actor, spec, args.init.resolve().parent)
    if args.verify_zip:
        from .study_archive import verify_zip
        return verify_zip(inside(root, safe_name(args.id) + ".zip"))
    if args.request:
        request = read_json(args.request)
        if request.get("op") in {"stop", "supply", "archive"} and "automatic" in load(folder):
            from .study_lock import lease
            with lease(folder):
                return handle(folder, actor, request, owner=True)
        return handle(folder, actor, request, owner=True)
    for line in sys.stdin.buffer:
        try:
            result = handle(folder, actor, json.loads(line.decode("utf-8")))
        except (ValueError, KeyError, OSError, TypeError, IndexError) as exc:
            result = dict(error=str(exc) if type(exc) is ValueError else "本路请求未完成，请检查状态")
        sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False) + "\n").encode())
        sys.stdout.buffer.flush()
    return None
