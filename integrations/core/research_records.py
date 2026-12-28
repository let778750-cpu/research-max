"""Reader-facing research indexes and independent transport consistency checks."""
import json
import re

from .harness import digest, require
from .study import complete, fingerprint
from .participants import chair_packet, peer_packet, roster

PAGES = ("实验索引.md", "互审与订正.md", "查证与收件.md")


def replay(folder, state):
    """Repeat only authorized SQL from the sealed local state, never code from a ZIP."""
    from .study_assets import asset, query
    receipts = {}
    for actor, lane in state["lanes"].items():
        for key, run in lane["runs"].items():
            if run["executor"] != "public_sql" or "result" not in run:
                continue
            data = asset(folder, state["catalog"][run["ref"]]).read_bytes()
            require(digest(data) == run["input_sha256"], "复算输入版本不符")
            check = query(data, run["code"], folder, run["checks"])
            require("result" in check and check["result"] == run["result"] and
                    check["quality"] == run["quality"], f"复算不一致，暂停归档 {actor}/{key}")
            receipts[f"{actor}/{key}"] = dict(input=check["input_sha256"], code=digest(run["code"].encode()),
                output=digest(check["result"].encode()), end=check["end"], runtime=check["runtime"],
                identical=True, accepted=False)
    return receipts


def verify_replays(state, receipts):
    expected = set()
    for actor, lane in state["lanes"].items():
        for key, run in lane["runs"].items():
            if run["executor"] != "public_sql" or "result" not in run:
                continue
            name = f"{actor}/{key}"
            expected.add(name)
            rec = receipts[name]
            require(rec["input"] == run["input_sha256"] == state["catalog"][run["ref"]]["sha256"] and
                    rec["code"] == digest(run["code"].encode()) and not run["quality"]["faults"] and
                    rec["output"] == digest(run["result"].encode()) and rec["identical"] is True and
                    rec["accepted"] is False, "复算回执不匹配")
    require(set(receipts) == expected, "复算回执集合不完整")


def _delivered_tail(state, key, call):
    """Locate the transport delimiter, even if a report quotes it verbatim."""
    from .research_delivery import challenge
    from .study_context import MARK
    prompt = call["prompt"]
    marker = "\n" + MARK + "\n"
    if key.startswith(("focus.", "audit.")) or key == "summary":
        # The chair and appendix reviewer get the marker after all source material.
        body, found, _ = prompt.rpartition(marker)
        require(found and body.strip(), "缺少独立成行的末项核对点")
    else:
        # Later rounds append more replies and queries. Bind to the first sealed
        # peer report, exactly as Research.study_context does on every round.
        body = state["lanes"][call["actor"]]["inbox"]["peer:1"]
        require(body.strip() and "\n" + body + marker in prompt, "核对点未紧随首轮完整报告")
    return challenge(body)


def verify_delivery(state, key, call):
    from .study_context import render, verify
    verify(state, key, call)
    from .research_delivery import challenge
    rec = call["attempts"][-1]
    prompt = call["prompt"]
    if key == "summary" or key.startswith("focus."):
        count = len(state["rounds"]) if key == "summary" else int(key.split(".")[1]) - 1
        require(0 <= count <= len(state["rounds"]), "主持轮次超出记录范围")
        packet, last = chair_packet(state, count)
        require("\n" + packet + "\n" in prompt, "主持投递遗漏报告或答辩")
        tail = challenge(last)
    else:
        tail = _delivered_tail(state, key, call) if rec.get("tail_checked") else ""
    if tail:
        require(rec.get("tail_sha256") == digest(tail.encode()), "末项内容与送达材料不符")
    require(call["key"] == fingerprint([call["actor"], key, prompt, rec["web_requested"], tail]),
            "任务输入或投递对象不符")
    sections = call.get("sections", [])
    received = [m for m in call["attempts"] if m["status"] == "section"]
    require(len(received) == len(sections), "正文分节缺少回执")
    for part, meta in zip(sections, received):
        require(part["sha256"] == digest(part["text"].encode()) == meta["section_sha256"],
                "正文分节已改变")
    if sections:
        field = sections[0]["field"]
        prefix = "\n\n".join(i["text"] for i in sections) + "\n\n"
        require(call["reply"][field].startswith(prefix), "长篇成果遗漏已核分节")
    for number, meta in enumerate(received + [rec]):
        frames = meta["frames"]
        require(meta.get("verified") and frames and [z["marker"] for z in frames] == meta.get("returned")
                and (not tail or meta.get("tail_sha256") == rec["tail_sha256"]), "缺少完整分段回执")
        appendix = meta.get("appendix", "")
        if "appendix" not in meta and len(call["attempts"]) > 1:
            prev = call["attempts"][-2].get("failure", "")
            if prev and meta["prompt"] != digest(prompt.encode()):
                appendix = ("\n上次传输或结构校验未完成：" + prev +
                            "。本次重新完整作答，避免重复抄表。研究可分批进行。")
        draft = "\n\n".join(i["text"] for i in sections[:number])
        delivered = render(prompt, meta.get("reread", []), state["automatic"]["calls"])
        if meta.get("per_turn"):
            require(meta.get("intermediate") == [z["marker"] for z in frames[:-1]], "逐段回执不符")
        sent = (delivered + appendix + draft).encode()
        require(digest(sent) == meta["prompt"], "发送正文已改变")
        offset = 0
        for frame in frames:
            end = offset + frame["size"]
            require(digest(sent[offset:end]) == frame["sha256"], "分段原文不匹配")
            offset = end
        require(offset == len(sent), "分段材料不完整")


def verify_auto(state):
    auto = state.get("automatic")
    if not auto:
        return
    calls = auto["calls"]
    routes = roster(state, state["host"])
    require(set(routes) == set(state["lanes"]) == set(auto["clients"]["models"]) == set(auto["order"])
            and len(auto["order"]) == len(routes), "归档名单、匿名编号或模型记录不符")
    terminal = state["phase"] == "finished"
    seen = set()
    if not state["simulation"] and "participants" in state:
        for actor, lane in routes.items():
            require(("model" not in lane or lane["model"] == auto["clients"]["models"][actor]) and
                    ("effort" not in lane or lane["effort"] == auto["clients"]["efforts"].get(actor)),
                    "实际配置与本场选择不符")
    if terminal:
        require(all(lane["sealed"] and lane["versions"] for lane in state["lanes"].values())
                and all(set(r["replies"]) == set(routes) for r in state["rounds"]), "缺少本场参与者的提交")
        require(len(state["rounds"]) >= auto["settings"]["rounds"], "未达到约定互审轮数")
        required = ["plan", "summary"] + [f"focus.{n+1}" for n in range(len(state["rounds"]))]
        require(all(calls.get(k, {}).get("reply") for k in required), "主持回执缺失")
    for key, call in calls.items():
        for attempt in call["attempts"]:
            if "rejected" in attempt:
                require(attempt["status"] == "failed" and attempt.get("verified") and
                        fingerprint(attempt["rejected"]) == attempt["rejected_sha256"], "退回稿记录已改变")
        if not call.get("reply"):
            continue
        rec = call["attempts"][-1]
        require(call["actor"] in routes and rec["status"] == "returned" and rec.get("verified")
                and rec["frames"] and [z["marker"] for z in rec["frames"]] == rec.get("returned")
                and fingerprint(call["reply"]) == call["reply_sha256"], "投递与回执不匹配")
        verify_delivery(state, key, call)
        who = call["actor"]
        if not state["simulation"]:
            for attempt in call["attempts"]:
                if attempt["status"] not in {"returned", "section"}:
                    continue
                client = attempt["client"]
                model = auto["clients"]["models"][who]
                require(client["transport"] == "native_cli" and client.get("session") and
                        client["configured"] == model and client.get("actual") in (None, model) and
                        client["session"] not in seen, "会话绑定或隔离失效")
                if "participants" in state:
                    require(client.get("client") == routes[who]["client"] and
                            client.get("effort") == auto["clients"]["efforts"].get(who), "客户端或思考档位不符")
                seen.add(client["session"])
        if key.startswith(("focus.", "summary")):
            require(rec.get("tail_checked"), "主持者未核对末项")
        if key == "plan" or key == "summary" or key.startswith("focus."):
            require(who == state["host"], "主持身份不匹配")
        elif key.startswith("audit."):
            parent = key[len("audit."):].rsplit(".",1)[0]
            require(rec.get("tail_checked") and who == (state["host"] if parent.startswith(("focus.", "summary"))
                    else parent.partition(".")[0]), "复核人或附件回执不匹配")
        else:
            require(key.partition(".")[0] == who, "研究身份不匹配")
        if key == "summary" and terminal:
            require(all(call["reply"][k] == state["conclusion"][k] for k in
                        ("conclusion", "basis", "disputes")), "最终结论与回执不符")
        if key.startswith("focus."):
            index = int(key.split(".")[1]) - 1
            if index < len(state["rounds"]):
                require(state["rounds"][index]["focus"] == call["reply"]["focus"], "重点与回执不符")
    for actor, lane in state["lanes"].items():
        if not lane["sealed"]:
            continue
        report = lane["versions"][-1]["original"]
        require(any(c["actor"] == actor and c.get("reply", {}).get("op") == "submit" and
                    all(c["reply"][k] == report[k] for k in ("report","sources","comparison","counter","limits"))
                    for c in calls.values()), "报告缺少客户端回执")
        for n, rnd in enumerate(state["rounds"], 1):
            if actor not in rnd["replies"]:
                require(not terminal, "互审缺答")
                continue
            ans = rnd["replies"][actor]["original"]
            ref = "peer:" + str(n)
            source = peer_packet(state, actor, n)
            require(source == lane["inbox"][ref] and complete(lane, ref) and
                    digest(source.encode()) == ans["received"], "互审材料与来源不匹配")
            matches = [c for k,c in calls.items() if k.startswith(f"{actor}.{n}.") and c["actor"] == actor
                       and c.get("reply", {}).get("op") == "reply"]
            require(any(all(c["reply"][k] == ans[k] for k in ("reply","evidence","change")) and
                        c["attempts"][-1].get("tail_checked") and
                        all(lane["inbox"][f"peer:{j}"] in c["prompt"] for j in range(1,n+1))
                        for c in matches), "缺少经末项核对的完整互审输入")


def cell(value):
    return " ".join(str(value).split()).replace("|", r"\|")


def indexes(state, replays=None):
    files = {}
    experiments = ["# 实验索引", "先查看问题与设计，再对照实现、失败及原始输出。产生输出仅代表机械检查通过。",
                   "|研究者及编号|目的、分母与口径|状态|证据|", "|---|---|---|---|"]
    revisions = ["# 互审与订正", "结合[实验索引](实验索引.md)和[原始记录](原始记录.md)复核。"]
    checks = ["# 查证与收件", "分段回执用于检查材料送达。检索事件、网页访问、全文阅读与科学有效性须分别核实。",
              "## 研究材料与工具"]
    for actor, lane in state["lanes"].items():
        for name, run in lane["runs"].items():
            folder = f"runs/{actor}/{name}"
            code = "code.sql" if run["executor"] == "public_sql" else "code.txt"
            reason = run.get("design") or "本路原生实验"
            outcome = run.get("error", "产生输出，科学结论待核")
            links = f"[实现]({folder}/{code}) · [结果或错误]({folder}/output.txt) · [核查]({folder}/check.json)"
            if replays is not None and f"{actor}/{name}" in replays:
                outcome = "同版输入复算一致，科学结论待核"
                links += f" · [复算]({folder}/replay.json)"
                files[f"{folder}/replay.json"] = json.dumps(replays[f"{actor}/{name}"], ensure_ascii=False, indent=2)
            if "rejected_output" in run:
                files[f"{folder}/rejected.txt"] = run["rejected_output"]
                links += f" · [未通过的原始表]({folder}/rejected.txt)"
            experiments.append(f"|{actor} / {name}|{cell(reason)}|{cell(outcome)}|{links}|")
            files[f"{folder}/check.json"] = json.dumps({k:v for k,v in run.items()
                if k not in {"result","rejected_output","code","artifacts","receipt","prompt","report"}},
                ensure_ascii=False, indent=2)
        for v in lane["versions"]:
            for item in v["original"]["sources"]:
                kind = ("方法或规则" if item["ref"] in v["original"].get("method_refs", [])
                        else "原始材料")
                checks.append(f"- {actor} · {kind} · {item['ref']} · {item['where']} · {item['finding']}")
    for n, rnd in enumerate(state["rounds"],1):
        revisions.extend([f"## 第 {n} 轮", rnd["shared"]])
        for actor,v in rnd["replies"].items():
            obj = v["original"]
            revisions.extend(["### " + actor, obj["change"], "#### 证据定位", obj["evidence"]])
            for name in obj.get("runs", []):
                revisions.append(f"[补验 {name}](runs/{actor}/{name}/output.txt)")
    flow = state.get("automatic")
    if flow:
        checks.extend(["## 客户端与运行时", "以下是客户端实际回显或本机配置，未回显型号时只记录配置。",
                       json.dumps(flow["clients"], ensure_ascii=False), json.dumps(flow["sql"], ensure_ascii=False)])
        for tag, call in flow["calls"].items():
            checks.append(f"### {tag} · {call['actor']}")
            for n, item in enumerate(call["attempts"], 1):
                info = item.get("client", {})
                count = len(item["frames"])
                ack = len(item.get("returned", []))
                msg = (f"- 尝试 {n} · {item['status']} · 收件 {ack}/{count} · "
                       f"末项{'已核' if item.get('tail_checked') else '未核或不适用'} · "
                       f"配置 {info.get('configured', '无')} · 回显 {info.get('actual') or '无'}")
                if item.get("failure"):
                    msg += " · " + item["failure"]
                if info.get("effort"):
                    msg += " · 请求思考档 " + info["effort"]
                for p in item.get("reread", []):
                    msg += f" · 完整附件前次送达 {p['earlier']}，本次单独复核 {p['audit']}"
                if item.get("rejected") is not None:
                    msg += " · 已退回的可见原答保留在包内 study.json，仅供保管端复查"
                if item.get("repaired_escape"):
                    msg += " · 已修正非法 JSON 转义"
                checks.append(msg)
                for e in info.get("web", []):
                    checks.append(f"  - 可见检索事件 {e['field']} · {e['value']}")
                if item.get("web_requested") and not info.get("web"):
                    checks.append("  - 允许检索，本次无可定位的检索事件。")
            reply = call.get("reply", {})
            if tag.startswith("audit.") and reply.get("findings"):
                checks.extend(["完整附件分批复核", reply["findings"]])
            if reply.get("notes"):
                checks.extend(["本路研究说明", str(reply["notes"])])
            links = sorted(set(re.findall(r'https?://[^\s<>"\)）。，]+', str(reply))))
            checks.extend("- 模型报告的来源 " + url for url in links)
    files[PAGES[0]] = "\n\n".join(experiments[:2]) + "\n\n" + "\n".join(experiments[2:]) + "\n"
    files[PAGES[1]] = "\n\n".join(revisions)
    files[PAGES[2]] = "\n\n".join(checks)
    return files
