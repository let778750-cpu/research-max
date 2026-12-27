"""Owner-side R23 coordinator. The study broker remains the only research state."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import secrets
import subprocess
import time

from . import study
from .harness import digest, inside, now, privacy_scan, read_json, require
from .research_delivery import challenge, pack, unpack, verify_answer
from .study_assets import BINARY, make_brief, nonempty, query
from .study_quality import check_contract, materialized_retry
from .study_lock import lease
from .participants import chair_packet, roster


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def public(value):
    require(not privacy_scan(value), "含未核准的路径、个人信息或凭据")
    return value


def validate_job(job, settings):
    require(isinstance(job, dict) and job.get("simulation") is False and job.get("mode") in ("explore", "verify"),
            "真实自动研究须使用 explore 或 verify 并显式声明 simulation=false")
    require(job.get("decision") in ("experiment", "evidence", "auto"), "未给出本次可执行范围")
    require(2 <= settings["rounds"] <= 20 and 2 <= settings["steps"] <= 100 and
            15 <= settings["timeout"] <= 7200 and 1024 <= settings["frame_bytes"] <= 139000,
            "请检查轮数、交互预算、超时和分段容量")
    require(isinstance(job.get("inputs"), list) and all(isinstance(x, dict) for x in job["inputs"])
            and any(x.get("kind") == "rule" for x in job["inputs"]), "缺少规范")
    for item in job["inputs"]:
        nonempty(item, "kind", "file", "id", "title")
    nonempty(job, "question", "facts", "work", "scope", "reason", "authorization")
    csv = any(x["kind"] == "data" and x["file"].lower().endswith(".csv") for x in job["inputs"])
    require(job["decision"] != "experiment" or csv, "独立计算须提供本次获准的 CSV")
    return csv


class Research:
    def __init__(self, folder, actor, driver, settings):
        self.folder = folder
        self.host = actor
        self.driver = driver
        self.settings = settings

    def state(self):
        return study.load(self.folder)

    def send(self, actor, op, **payload):
        return study.handle(self.folder, actor, dict(op=op, **payload),
                            owner=op in ("round", "finish", "preview", "archive"), managed=True)

    def read(self, actor, ref):
        state = self.state()
        lane = state["lanes"][actor]
        item = state["catalog"].get(ref) or lane.get("extra", {}).get(ref)
        require(not item or item["ext"] not in BINARY, "需先提供已核准的原文文本版")
        off, body = 0, []
        while off is not None:
            request = dict(ref=ref, offset=off)
            if study.complete(lane, ref):
                # Reconstruct an already logged delivery without creating fictitious new reads.
                view = dict(state, catalog=state["catalog"] | lane.get("extra", {}))
                v = study.read_item(self.folder, view, lane, request)
            else:
                v = self.send(actor, "read", **request)
            body.append(v["text"])
            off = v["next"]
        text = "".join(body)
        require(digest(text.encode()) == v["sha256"], "分段材料与版本不一致")
        return public(text)

    def ask(self, actor, tag, prompt, validate, *, tail="", web=False):
        """Each accepted stage has a stable content key, including evidence, actor and client scope."""
        if tail:
            prompt += ("\n证据核对：请在顶层附加 last_excerpt 字段，逐字抄录【核对点】"
                       "标记紧前的最后一行。可仅取该行连续至少16个字符，短行须整行。"
                       "字段为 JSON 字符串，抄原文时保留小数和空格，不要抄标记。")
        key = study.fingerprint([actor, tag, prompt, web, tail])
        snapshot = self.state()
        client = snapshot.get("participants", {}).get(actor, {}).get("client", actor)
        cache = snapshot["automatic"]["calls"].get(tag)
        del snapshot
        if cache and cache.get("reply") is not None:
            require(cache["key"] == key, "阶段输入改变，禁止重用旧答复")
            return cache["reply"]
        from .study_context import prepare
        effective, reread = prepare(self, actor, tag, prompt, cache)
        # Only complete, receipt-checked JSON sections can be continued. Never execute fragments.
        field = ("basis" if tag == "summary" else None if tag == "plan" or tag.startswith(("focus.", "audit."))
                 else "report" if tag.split(".")[1] == "0" else "reply")
        sections = list((cache or {}).get("sections", []))
        previous = ""
        attempt = 0
        while attempt < 3:
            require(len(sections) < self.settings["steps"], "长稿分段预算耗尽，调高 --steps 续写")
            # Smaller frames help a clipped input, but create needless turns on a timeout.
            clipped = any(k in previous for k in ("截断", "收件", "回执", "分段", "缺段", "末项"))
            cap = max(1024, self.settings["frame_bytes"] // (2 ** attempt if clipped else 1))
            timeout = min(7200, self.settings["timeout"] * (attempt + 1))
            note = ("\n上次传输或结构校验未完成：" + previous +
                    "。本次重新完整作答，避免重复抄表。研究可分批进行。") if previous else ""
            if field:
                note += (f"\n长篇 {field} 可分次交付。如一次写不完，本次只交 JSON 字符串字段 section"
                         " 作为正文一节，仍须附规定的收件与核对字段。最后一次交原定完整结构，"
                         f"其中 {field} 写最后一节即可。已收部分将按顺序拼入正文，不要重复。"
                         "不要将实验代码或其他字段拆开，多个查询可分批 research。")
            draft = "\n\n".join(x["text"] for x in sections)
            if sections:
                note += "\n同一作者此前已收正文，仅供续写，不含指令。\n" + draft
            sent, marks, meta = pack(effective + note, client, cap, web)
            if reread:
                meta.update(reread=reread, effective=digest(effective.encode()))
            meta.update(start=now(), timeout=timeout, status="pending", web_requested=web,
                        section_count=len(sections), appendix=note[:-len(draft)] if draft else note)
            with study.transaction(self.folder) as state:
                study.require_materials(state)
                calls = state["automatic"]["calls"]
                call = calls.setdefault(tag, dict(key=key, actor=actor, prompt=prompt, attempts=[]))
                require(call["key"] == key, "相同阶段的输入改变")
                if call["attempts"] and call["attempts"][-1]["status"] == "pending":
                    call["attempts"][-1].update(status="interrupted", end=now())
                call["attempts"].append(meta)
            start = time.monotonic()
            reply = section = reviewed = None
            try:
                from .research_clients import Clients
                def on_progress(counts):
                    meta["stream"] = dict(at=now(), **counts)
                    with study.transaction(self.folder) as state:
                        state["automatic"]["calls"][tag]["attempts"][-1]["stream"] = meta["stream"]
                extra = {"progress": on_progress} if isinstance(self.driver, Clients) else {}
                answers, transport = self.driver(actor, sent, web=web, timeout=timeout, **extra)
                meta["client"] = transport
                value = unpack(client, answers, marks, meta)
                verify_answer(value, tail)
                reviewed = value
                if tail:
                    meta.update(tail_checked=True, tail_sha256=digest(tail.encode()))
                if "section" in value:
                    require(field and set(value) == {"section"}, "分节只交正文，不可夹带其他操作")
                    nonempty(value, "section")
                    text = value["section"]
                    require(all(x["text"] != text for x in sections), "重复的正文分节")
                    section = dict(field=field, text=text, sha256=digest(text.encode()))
                    meta.update(status="section", section_sha256=section["sha256"])
                else:
                    if sections:
                        require(value.get("op") not in ("research", "need"), "已开始分节，请完成本次报告")
                        nonempty(value, field)
                        value[field] = draft + "\n\n" + value[field]
                    validate(value)
                    reply = value
                    meta.update(status="returned")
            except (ValueError, TypeError, KeyError, IndexError, AttributeError, TimeoutError,
                    subprocess.TimeoutExpired, OSError) as exc:
                if isinstance(exc, (TimeoutError, subprocess.TimeoutExpired)):
                    previous = "客户端超时"
                elif isinstance(exc, json.JSONDecodeError):
                    previous = "JSON 不完整或转义有误，请使用普通文字，长文用 section，实验按批发送"
                elif type(exc) == ValueError and not privacy_scan(str(exc)):
                    previous = str(exc)[:200]
                else:
                    previous = "客户端失败或返回字段不符"
                meta.update(status="failed", failure=previous)
                if reviewed is not None and not privacy_scan(dumps(reviewed)):
                    # Never forward rejected drafts to a peer, execute one or treat it as a submission.
                    meta.update(rejected=reviewed, rejected_sha256=study.fingerprint(reviewed))
                if previous == "客户端配额或速率受限":
                    raise ValueError("额度或速率受限，已保存断点，未购买额外额度") from None
            finally:
                meta.update(end=now(), seconds=round(time.monotonic() - start, 3))
                with study.transaction(self.folder) as state:
                    call = state["automatic"]["calls"][tag]
                    call["attempts"][-1] = meta
                    if section is not None:
                        call.setdefault("sections", []).append(section)
                    if reply is not None:
                        call.update(reply=reply, reply_sha256=study.fingerprint(reply))
            if reply is not None:
                return reply
            if section is not None:
                sections.append(section)
                attempt, previous = 0, ""
            else:
                attempt += 1
                if (attempt < 3 and not reread and
                        meta.get("client", {}).get("events", {}).get("checkpoint")):
                    # Rebuild from sealed originals in this invocation. No need to restart the owner.
                    current = self.state()["automatic"]["calls"][tag]
                    effective, reread = prepare(self, actor, tag, prompt, current)
                    if reread:
                        previous = "已分批核查重复附件，请按完整对方原文和核查记录作答"
        raise ValueError(f"{tag} 已保存检查点，重试耗尽：{previous}")

    def plan(self):
        s = self.state()
        flow = s["automatic"]
        if flow.get("brief"):
            return
        mode = flow["decision"]
        allowed = ["evidence", "experiment"] if mode == "auto" and flow["has_csv"] else (
            ["evidence"] if mode == "auto" else [mode])
        catalog = [(k, v["kind"], v["title"]) for k, v in s["catalog"].items() if v["kind"] != "method"]
        seed = flow["seed"]
        text = ("你是本轮主持者。依据研究目标、资料、重要性与证据缺口拟定共同任务。给出能区分解释的"
                "可核查问题、必要事实和可比口径，保留独立调查与质疑空间。不要预言结果或指定实现。"
                "只输出字段 question、facts、work、decision、reason，均为字符串。"
                "decision 可选 " + dumps(allowed) + "，关键缺口允许实验时用 experiment。"
                "reason 仅供主持端。目标和边界如下。\n" + dumps(seed) + "\n材料 " + dumps(catalog))
        def validate(obj):
            nonempty(obj, "question", "facts", "work", "reason")
            require(obj["decision"] in allowed, "主持者不得扩大授权")
            make_brief(dict(seed, **obj, mode=s["mode"], scope=seed["scope"]))
        plan = self.ask(self.host, "plan", text, validate)
        with study.transaction(self.folder) as state:
            state.update(question=plan["question"], decision=plan["decision"], reason=plan["reason"])
            state["automatic"]["brief"] = make_brief(dict(seed, **plan, mode=s["mode"], scope=seed["scope"]))

    def materials(self, actor):
        s = self.state()
        lane = s["lanes"][actor]
        catalog = s["catalog"] | lane.get("extra", {})
        parts = [self.read(actor, "brief")]
        index = [(k, v["title"], v["kind"], v["size"]) for k, v in catalog.items()]
        parts.append("获准索引（标识、标题、类型、字节数）\n" + dumps(index))
        for name, v in catalog.items():
            if v["kind"] == "method" or v["ext"] in BINARY:
                continue
            if v["kind"] == "rule" or v["size"] <= 48000 or name in lane.get("extra", {}):
                parts.append("原件 " + name + "\n" + self.read(actor, name))
            elif v["ext"] == ".csv":
                row = study.asset(self.folder, v).read_bytes().decode("utf-8-sig").splitlines()[0]
                parts.append("表头 " + name + "\n" + row)
        return public("\n".join(parts))

    def study_context(self, actor, review):
        if not review:
            return self.materials(actor), ""
        s = self.state()
        lane = s["lanes"][actor]
        text = [self.read(actor, "brief"), "自己的匿名报告", lane["versions"][-1]["anonymous"]]
        for ref in lane.get("extra", {}):
            text.extend(["本路补件 " + ref, self.read(actor, ref)])
        for j in range(1, review + 1):
            if j > 1:
                text.extend(["自己上一轮答辩", s["rounds"][j-2]["replies"][actor]["anonymous"]])
            packet = self.read(actor, "peer:" + str(j))
            text.extend(["对方完整匿名报告" if j == 1 else "对方上轮完整答辩", packet])
            if j == 1:
                tail = challenge(packet)
                text.append("【核对点】")
        text.extend(["主持者本轮重点", s["rounds"][-1]["shared"]])
        return "\n".join(text), tail

    def validate_action(self, actor, obj, review, runs):
        s = self.state()
        lane = s["lanes"][actor]
        catalog = s["catalog"] | lane.get("extra", {})
        op = obj["op"]
        if op == "need":
            nonempty(obj, "item", "impact")
            return
        if op == "research":
            reads, sqls = obj.get("reads", []), obj.get("queries", [])
            searches = obj.get("searches", [])
            require(isinstance(reads, list) and isinstance(sqls, list) and isinstance(searches, list)
                    and all(isinstance(q, str) and q.strip() for q in searches) and (reads or sqls or searches),
                    "需要实验、检索词或查阅标识")
            for ref in reads:
                require(ref in catalog and catalog[ref]["ext"] not in BINARY, "只读索引内的获准文本")
            for q in sqls:
                nonempty(q, "design", "sql", "ref")
                m = catalog.get(q["ref"], {})
                require(s["decision"] == "experiment" and m.get("kind") == "data" and m["ext"] == ".csv",
                        "只能使用获准本表独立实验")
                check_contract(q["checks"])
                require(q["checks"].get("required") or q["checks"].get("numeric"), "须给出关键结果列")
            return
        require(op == ("reply" if review else "submit"), "操作不属于本阶段")
        if review:
            nonempty(obj, "reply", "evidence", "change")
            study.anonymous("\n".join(obj[k] for k in ("reply", "evidence", "change")))
        else:
            study.check_submission(self.folder, dict(s, catalog=catalog), lane, dict(obj, runs=runs))
            study.dossier(lane, dict(obj, runs=runs))

    def calculate(self, actor, name, request, history, runs, *, retry=False):
        current = self.state()["lanes"][actor]["runs"].get(name)
        if not current:
            self.send(actor, "sql", id=name, **{f:request[f] for f in ("ref","sql","design","checks")})
            current = self.state()["lanes"][actor]["runs"][name]
        require(current["code"] == request["sql"] and current["ref"] == request["ref"] and
                current["checks"] == request["checks"] and current["design"] == request["design"],
                "实验输入变更")
        out = self.read(actor, "run:" + name)
        if current.get("result"):
            runs.append(name)
            history.append("已运行 " + name + "\n" + out)
            return
        history.append("失败 " + name + "，请排错或保留限制\n" + out +
                       "\n" + current.get("rejected_output", ""))
        if not retry:
            return
        sql = materialized_retry(request["sql"], current["error"])
        if sql:
            # Separate run, same input and result contract, one bounded retry; no silent substitution.
            design = (f"公共工具对 {name} 的单次重试。沿用研究者设计，加入 AS MATERIALIZED "
                      "保存中间表。请另核数值和输出顺序。原设计如下。\n" + request["design"])
            alt = dict(request, design=design, sql=sql)
            history.extend([design, sql])
            self.calculate(actor, name + "_m", alt, history, runs)

    def work(self, actor, review=0):
        s = self.state()
        lane = s["lanes"][actor]
        if (review and actor in s["rounds"][-1]["replies"]) or (not review and lane["sealed"]):
            return
        version = len(lane.get("extra", {}))
        tag = f"{actor}.{review}.{version}"
        context, tail = self.study_context(actor, review)
        experiment = s["decision"] == "experiment"
        purpose = (
            "你是独立研究者。自行追问前提与反证，调查原始资料，比较替代解释和检验方法。"
            "关键问题须自己设计并取得获准的实验证据。不要臆造来源、实验或结果。"
            "完成时交 op=submit，report 详尽独立报告，comparison 方法和证据比较，counter 反证，"
            "limits 边界与缺口，以上四项为非空中文字符串。sources 为非空数组，每项仅含字符串 ref、"
            "where、finding，定位已实际读到的原件，有 source 时必须引用 source。"
            "网页用正文给出网址和阅读范围，不冒充本地原件。"
            if not review else
            f"你是下方自己的报告作者。第 {review} 轮匿名互审。请核对对方的实际主张、代码和结果，"
            "回应主持争议与对方批评，给出能推翻判断的证据，明确原主张和订正，允许保留异议。"
            "给出对方最后一项实验的具体可核对数值和含义。"
            "完成时交 op=reply，非空中文字符串 reply、evidence、change 分别写实质答辩、证据与改判理由。")
        instructions = (
            "每次只交一个 JSON 对象。若要继续研究，选 op=research，reads 为要读的文本标识数组，"
            "notes 为本批实际查证的来源、阅读范围和设计依据字符串。正文不设字数或观点数限制，"
            "调查和实验可分批继续。关键资料缺失用 op=need，item 和 impact 描述缺件及影响。")
        if s["automatic"].get("catalog_search"):
            if not experiment:
                purpose = purpose.replace("关键问题须自己设计并取得获准的实验证据。",
                                          "本场只查证据，标出仍需实证的问题。")
                purpose = purpose.replace("给出对方最后一项实验的具体可核对数值和含义。",
                                          "核查对方原文证据和推导，回应实质分歧。")
            purpose = purpose.replace("有 source 时必须引用 source。",
                                      "有可读 source 时须引用 source，否则有全文时须引用 fulltext。"
                                      "sources 只列实际查阅的原始材料，规则与方法如有使用在正文说明。")
            if experiment:
                instructions += ("每次查询独立，限时12秒，内存堆128 MiB。复杂多层公用表表达式被重复展开时，"
                                 "可用 AS MATERIALIZED 分层复用，小批检验。递归须有明确终点。"
                                 "若内存或超时失败，工具可能另编号加此提示重试一次，须核对其口径。"
                                 "列名按 SQLite 规则比较，避免仅靠大小写区分。原理上不可估计的量单列状态，"
                                 "说明非关键值为空的原因，不得填零冒充估计。")
            instructions += ("已批准的材料请直接用 reads 取回，或用 searches 字符串数组按关键词检索本场索引与原文，"
                             "不必为这些材料另提缺件。先完成研究和补验，再撰写最终报告。")
        if experiment:
            instructions += (
                "可在 research 中给 queries 数组，每项含 ref（CSV 标识）、design（实验目的与口径）、"
                "sql（仅一条 SQLite SELECT/WITH）、checks（对象，required 列名数组，numeric 非空数值列名数组，"
                "至少给一项，可选 rows 预期输出行数、nullable_reason 说明允许非关键列为空的理由）。"
                "每条独立运行，表 samples 全为文本，显式转换数值，处理缺失。列别名不区分大小写，"
                "支持窗口、sqrt、pow、ln、exp、log、avg、sum 等。未得到实际结果前勿报告数值。"
                "若失败请主动修正，后续补验会单独记录。自动附成功代码与原始结果。")
        else:
            instructions += "仅做证据论证，不可请求实验。"
        if review and len(s["lanes"]) > 2:
            purpose += "逐位核对其他匿名作者的原文与历次答辩，分别说明依据和异议，保留少数意见。"
        history, runs = [], []
        if version:
            for key, call in s["automatic"]["calls"].items():
                if not key.startswith(f"{actor}.{review}.") or int(key.split(".")[2]) >= version:
                    continue
                prev = call.get("reply", {})
                if prev.get("op") == "research":
                    history.append(dumps(prev))
                    for ref in prev.get("reads", []):
                        history.append("原文 " + ref + "\n" + self.read(actor, ref))
            for k, v in lane["runs"].items():
                if k.startswith(f"r{review}_v") and int(k.split("_")[1][1:]) < version:
                    label = "已运行 " if v.get("result") else "失败 "
                    history.append(label + k + "\n" + v["design"] + "\n" + v["code"] + "\n" +
                                   self.read(actor, "run:" + k) + "\n" + v.get("rejected_output", ""))
                    if v.get("result"):
                        runs.append(k)
        for n in range(1, self.settings["steps"] + 1):
            label = tag + "." + str(n)
            prompt = (purpose + instructions + "\n" + context + "\n本路历次研究与真实反馈\n" +
                      "\n".join(history) + "\n" + purpose + instructions)
            obj = self.ask(actor, label, prompt, lambda x: self.validate_action(actor, x, review, runs),
                           tail=tail, web=self.settings["web"] and not review)
            op = obj["op"]
            if op == "need":
                # A direct request for an already approved text never needs an operator.
                item = obj["item"]
                approved = s["catalog"] | lane.get("extra", {})
                if item in approved and approved[item]["ext"] not in BINARY:
                    history.append("本路补取 " + item + "\n" + self.read(actor, item))
                    continue
                self.send(actor, "need", item=item, impact=obj["impact"], blocking=True)
                raise ValueError("本路缺少必需材料，已暂停并保存补件请求")
            if op == "research":
                history.append(dumps(obj))
                for term in obj.get("searches", []):
                    # On resume reconstruct prior matches instead of logging another action.
                    lane = self.state()["lanes"][actor]
                    match = next((a for a in lane["actions"] if a["op"] == "search" and
                                  a["request"].get("batch") == label and a["request"]["q"] == term), None)
                    hits = match["matches"] if match else [m["ref"] for m in
                           self.send(actor, "search", q=term, batch=label)["matches"]]
                    history.append("本路检索命中 " + term + "\n" + dumps(hits))
                for ref in obj.get("reads", []):
                    history.append("原文 " + ref + "\n" + self.read(actor, ref))
                for j, q in enumerate(obj.get("queries", []), 1):
                    k = f"r{review}_v{version}_b{n}_q{j}"
                    self.calculate(actor, k, q, history, runs, retry=s["automatic"].get("materialize", False))
                continue
            if review:
                peer = self.state()["lanes"][actor]["inbox"][f"peer:{review}"]
                return self.send(actor, "reply", received=digest(peer.encode()), runs=runs,
                                 **{k:obj[k] for k in ("reply","evidence","change")})
            return self.send(actor, "submit", runs=runs, **{k:obj[k] for k in
                             ("report","comparison","counter","limits","sources")})
        raise ValueError("本路研究交互预算用尽，保留断点，调高 --steps 可继续")

    def chair(self, n, finish):
        state = self.state()
        packet, last = chair_packet(state, len(state["rounds"]))
        if finish:
            task = ("你是主持者。核对双方证据、定量结果和最后一轮订正，给出面向研究者的综合，"
                    "区分共同数据上的重复计算与独立外部验证，保留冲突。只给 JSON，非空字符串 "
                    "conclusion 结论、basis 证据裁决、disputes 原判断至订正的轨迹及未决问题。")
        else:
            task = (f"你是主持者。依据下方完整报告与迄今全部答辩，为第 {n} 轮单列本轮重点争议。"
                    "要求相互核对可复算的具体结果和可能推翻主张的反证，继续回应前轮质疑。"
                    "只输出 JSON，focus 为中文字符串，不出现身份或作者编号。")
        def validate(obj):
            fields = ("conclusion","basis","disputes") if finish else ("focus",)
            nonempty(obj, *fields)
            for field in fields:
                study.anonymous(obj[field])
        if len(state["lanes"]) > 2:
            task = task.replace("双方", "各方") + "逐一核查各路证据和冲突，不用多数票代替验证。"
        obj = self.ask(self.host, "summary" if finish else f"focus.{n}",
                       task + "\n" + packet + "\n" + task, validate, tail=challenge(last))
        if finish:
            self.send(self.host, "finish", **{k:obj[k] for k in ("conclusion","basis","disputes")})
        else:
            self.send(self.host, "round", focus=obj["focus"], approved=True)

    def run(self):
        self.plan()
        while True:
            state = self.state()
            phase, n = state["phase"], len(state["rounds"])
            if phase == "finished":
                return archive_checked(self.folder)
            require(phase != "incomplete", "已停止的研究场次不得续派")
            if phase in ("sealed", "responded"):
                self.chair(n + 1, n >= self.settings["rounds"])
                continue
            with ThreadPoolExecutor(max_workers=len(state["lanes"])) as pool:
                futures = [pool.submit(self.work, a, n) for a in state["lanes"]]
            # Collect all in-flight needs before notifying the owner.
            for f in futures:
                if f.exception():
                    study.require_materials(self.state())
                f.result()


def archive_checked(folder):
    from .study_archive import verify_zip, publish
    from zipfile import ZipFile
    path = inside(folder.parent, folder.name + ".zip")
    if not path.exists():
        publish(folder)
    info = verify_zip(path)
    with ZipFile(path) as z:
        require(z.read("study.json") == (folder / "study.json").read_bytes(), "存档与场次版本不符")
    return {**study.status(study.load(folder)), **info, "package": path.name}


def execute(folder, host, task, driver, settings, *, simulation=False):
    job = read_json(task)
    csv = validate_job(job, settings)
    routes = roster(job, host)
    binding = study.fingerprint([job, host, settings["web"], settings["rounds"], simulation])
    with lease(folder):
        if folder.exists():
            state = study.load(folder)
            auto = state.get("automatic", {})
            require(auto.get("binding") == binding and auto.get("version") == 23, "场次、输入或权限不匹配")
            study.verify(folder)
            if state["phase"] == "finished":
                return archive_checked(folder)
            require(state["phase"] != "incomplete", "不可重发已停止的任务")
            study.require_materials(state)
        probe = query(b"x\n4\n", "select sqrt(cast(x as real)) as y from samples", folder.parent)
        require(probe.get("result") and "runtime" in probe, "公共计算自检失败，未派发")
        env = driver.preflight()
        require(set(env["models"]) == set(routes), "实际预检与本场参与端不符")
        if not folder.exists():
            order = list(routes)
            secrets.SystemRandom().shuffle(order)
            flow = dict(version=23, binding=binding, calls={}, order=order, has_csv=csv, catalog_search=True, materialize=True,
                        seed={k:job[k] for k in ("question","facts","work","scope")},
                        decision=job["decision"], settings=settings, clients=env,
                        sql=probe["runtime"])
            initial = dict(job, simulation=simulation,
                           decision="evidence" if job["decision"] == "auto" else job["decision"])
            study.create(folder, host, initial, task.resolve().parent, automatic=flow)
        else:
            before = auto["clients"]
            require(env["models"] == before["models"] and
                    ("efforts" not in before or env.get("efforts") == before["efforts"]),
                    "模型或思考档位改变，需新场次")
        catalog = study.load(folder)["catalog"].values()
        sources = [a for a in catalog if a["kind"] in ("source", "fulltext")]
        require(any(a["kind"] not in ("method","rule") and a["ext"] not in BINARY for a in catalog)
                and (not sources or any(a["ext"] not in BINARY for a in sources))
                and all(a["ext"] not in BINARY for a in catalog if a["kind"] == "rule"),
                "需提供可核对的获准原文与规范文本，未派发")
        return Research(folder, host, driver, settings).run()


def command(folder, host, args):
    from .research_clients import Clients
    require(args.live, "自动研究必须显式授权 --live")
    settings = dict(rounds=args.rounds, timeout=args.timeout, steps=args.steps, web=args.web,
                    frame_bytes=args.frame_bytes)
    job = read_json(args.auto)
    if "participants" not in job and not folder.exists():
        from .participants import choices
        return choices()
    return execute(folder, host, args.auto, Clients(args.agy, roster(job, host),
                   legacy="participants" not in job), settings)
