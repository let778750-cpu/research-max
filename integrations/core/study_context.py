"""Separate, receipt-checked reread of a repeated appendix when the combined task is too large."""
from . import study
from .harness import digest, require
from .research_delivery import challenge
from .study_assets import nonempty

# Leave room for a model to work after reading a long set of numeric tables.
REREAD_BYTES = 700_000
APPENDIX_BYTES = 32_000
MARK = "【核对点】"


def render(prompt, pieces, calls):
    """Reconstruct what the final call saw. Keep original and audit prompts in the evidence package."""
    end = 0
    out = []
    for p in pieces:
        start, stop = p["start"], p["stop"]
        require(end <= start < stop <= len(prompt), "复核附件区间无效")
        body = prompt[start:stop]
        call = calls[p["audit"]]
        require(digest(body.encode()) == p["sha256"] and body + "\n" + MARK in call["prompt"] and
                call["attempts"][-1].get("tail_checked"), "完整附件缺少独立复核回执")
        out.extend([prompt[end:start], "\n\n## 本路对上列报告原始实验附件的逐项复核\n",
                    "本次分批读取，同一研究者已另行核查完整附件。以下核查意见仅作证据，"
                    "请保留不确定性。不要据此推断未报告的数值或身份。\n",
                    call["reply"]["findings"], "\n"])
        end = stop
    out.append(prompt[end:])
    return "".join(out)


def candidates(state, actor, tag, prompt, *, minimum=None):
    """A reviewer always gets the whole peer report. Only repeat reads qualify."""
    chair = tag == "summary" or tag.startswith("focus.")
    if not chair and not (tag.startswith(actor + ".") and tag.split(".")[1] != "0"):
        return
    calls = state["automatic"]["calls"]
    options = []
    for who, lane in state["lanes"].items():
        if not lane["sealed"] or (not chair and who != actor):
            continue
        entry = lane["versions"][-1]
        full = entry["anonymous"]
        origin = entry["original"]
        if not origin.get("runs") or prompt.count(full) != 1:
            continue
        # Only recheck appendices sent intact to this role in an earlier successful request.
        earlier = next((k for k,c in calls.items() if k != tag and c["actor"] == actor and c.get("reply")
                        and (k.startswith("focus.") if chair else k.startswith(actor + "."))
                        and not c["attempts"][-1].get("reread") and c["attempts"][-1].get("tail_checked")
                        and full in c["prompt"]), None)
        if not earlier:
            continue
        short = study.dossier(lane, dict(origin, runs=[]))
        require(full.startswith(short), "原始实验附件与封存稿不匹配")
        body = full[len(short):]
        start = prompt.index(full) + len(short)
        stop = start + len(body)
        if len(body.encode()) < (APPENDIX_BYTES if minimum is None else minimum) or prompt[stop:].lstrip().startswith(MARK):
            continue
        options.append((len(body.encode()),start,stop,earlier,short))
    yield from sorted(options, reverse=True)


def same_batch_series(ref, tag, actor):
    """A reread belongs to just one reviewer, round and supplemental material version."""
    parent = ref.removeprefix("audit.").rsplit(".", 1)[0]
    if not ref.startswith("audit."):
        return False
    if parent == tag:
        return True
    if not tag.startswith(actor + ".") or parent.rpartition(".")[0] != tag.rpartition(".")[0]:
        return False
    return int(parent.rpartition(".")[-1]) < int(tag.rpartition(".")[-1])


def prepare(owner, actor, tag, prompt, cache):
    if tag.startswith("audit."):
        return prompt, []
    prior = (cache or {}).get("attempts", [])
    checkpoint = any(a.get("client", {}).get("events", {}).get("checkpoint") for a in prior)
    if len(prompt.encode()) < REREAD_BYTES and not checkpoint:
        return prompt, []
    state = owner.state()
    pieces = []
    delivered = prompt
    for i, (_, start, stop, earlier, short) in enumerate(candidates(state, actor, tag, prompt), 1):
        body = prompt[start:stop]
        # The audit gets the entire relevant report including every script and table.
        task = ("请单独复查下方一份已封存报告的全部实验附件，核对每项设计、口径、关键数值、"
                "异常和证据边界。以原文可回查的实验编号逐项列明，严禁臆造。仅交 JSON，"
                "findings 为实质复核正文，indices 为实际核对的实验序号整数数组。")
        audit = f"audit.{tag}.{i}"
        count = len([x for x in body.splitlines() if x.startswith("## 实验 ") and x.removeprefix("## 实验 ").strip().isdigit()])
        def validate(v):
            nonempty(v, "findings")
            numbers = v["indices"]
            require(isinstance(numbers, list) and all(type(k) is int for k in numbers)
                    and sorted(numbers) == list(range(1, count+1)), "实验附件逐项复核不全")
            require(study.anonymous(v["findings"]) == v["findings"], "附件复核须匿名")
        question = task + "\n" + state["automatic"]["brief"] + "\n" + short + body + "\n" + MARK + "\n" + task
        calls = state["automatic"]["calls"]
        if audit not in calls and tag.startswith(actor + "."):
            # Later supplemental SQL changes the review, never the sealed report being reread.
            audit = next((name for name, c in calls.items() if same_batch_series(name, tag, actor)
                          and c["actor"] == actor and c.get("reply") and c["prompt"].startswith(question)
                          and c["attempts"][-1].get("tail_checked")), audit)
        response = owner.ask(actor, audit, question, validate, tail=challenge(body))
        validate(response)
        pieces.append(dict(start=start,stop=stop,sha256=digest(body.encode()),audit=audit,earlier=earlier))
        pieces.sort(key=lambda p:p["start"])
        delivered = render(prompt, pieces, owner.state()["automatic"]["calls"])
        if len(delivered.encode()) < REREAD_BYTES:
            break
    return delivered, pieces


def verify(state, key, message):
    calls = state["automatic"]["calls"]
    who = message["actor"]
    for meta in message["attempts"]:
        pieces = meta.get("reread", [])
        if not pieces:
            continue
        valid = {(start,stop) for _,start,stop,_,_ in candidates(state, who, key, message["prompt"], minimum=1)}
        for part in pieces:
            earlier = calls[part["earlier"]]
            audit = calls[part["audit"]]
            body = message["prompt"][part["start"]:part["stop"]]
            require((part["start"],part["stop"]) in valid and earlier["actor"] == audit["actor"] == who
                    and body in earlier["prompt"] and earlier["attempts"][-1].get("tail_checked")
                    and same_batch_series(part["audit"], key, who), "复核附件身份或来源错误")
        rendered = render(message["prompt"], pieces, calls)
        require(digest(rendered.encode()) == meta["effective"], "复核投递与原始输入不一致")
        if key.startswith(who + "."):
            lane = state["lanes"][who]
            for n in range(1, int(key.split(".")[1])+1):
                require(lane["inbox"][f"peer:{n}"] in rendered, "复核不得缩减对方原文")
