"""Owner-only selection. A lane is a study-local identifier, not a model identity."""
import re

from .harness import require, safe_name


LEGACY = ("codex", "antigravity")
CLIENTS = (*LEGACY, "kimi-code")


def roster(spec, host):
    """Names alone use the client's own model. Named lanes can share a client."""
    raw = spec.get("participants", list(LEGACY))
    if isinstance(raw, list):
        require(all(isinstance(x, str) for x in raw) and len(set(raw)) == len(raw), "参与端列表无效或重复")
        raw = {name: {} for name in raw}
    require(isinstance(raw, dict) and len(raw) >= 2 and host in raw, "隔离讨论需包括主持路和至少一位同伴")
    lanes = {}
    for name, options in raw.items():
        require(re.fullmatch("[a-z][a-z0-9_-]*", safe_name(name)) and
                name not in {"plan", "focus", "summary", "audit"}, "研究路标识与控制命令冲突或无效")
        require(isinstance(options, dict) and set(options) <= {"client", "model", "effort"}, "未知参与端选项")
        client = options.get("client", name)
        require(client in CLIENTS and (name not in CLIENTS or client == name), "未接入的客户端或标识不符")
        if "model" in options:
            require(isinstance(options["model"], str) and re.fullmatch(
                r"[A-Za-z0-9][A-Za-z0-9_.-]{0,99}", options["model"]), "请使用客户端的模型 ID")
        if "effort" in options:
            require(client != "antigravity" and options["effort"] in
                    ("none", "minimal", "low", "medium", "high", "xhigh", "max", "ultra", "persistent"),
                    "该客户端或档位不支持 effort")
        lanes[name] = dict(options, client=client)
    return lanes


def choices():
    """Read local aliases only. No model calls, account probes or quota checks."""
    import json
    from codex import bridge as cd
    from antigravity import bridge as ag
    from .kimi_client import catalog, home_dir
    options = {name: {} for name in CLIENTS}
    options["antigravity"] = {"configured": ag.DEFAULT_MODEL}
    try:
        cache = json.loads((cd.DEFAULT_HOME / "models_cache.json").read_bytes())
        options["codex"] = {m["slug"]: [v["effort"] for v in m.get("supported_reasoning_levels", [])]
                            for m in cache["models"] if m.get("visibility") == "list"}
    except (KeyError, OSError, ValueError, TypeError):
        options["codex"] = {"configured": cd._default_model_from_config(cd.DEFAULT_HOME)}
    try:
        _, items = catalog(home_dir())
        options["kimi-code"] = {m: v.get("support_efforts", []) for m, v in items.items()}
    except (KeyError, OSError, ValueError, TypeError):
        pass
    return {"dispatched": False, "source": "本机配置或缓存，账号可用性另核", "choices": options}


def peer_packet(state, actor, number):
    """Include every other author's sealed text, in one stable anonymous order."""
    lanes = state["lanes"]
    order = state.get("automatic", {}).get("order", state.get("order", list(lanes)))
    require(len(order) == len(lanes) and set(order) == set(lanes) and actor in lanes, "匿名互审名单不符")
    papers = []
    for label, who in enumerate(order, 1):
        if who == actor:
            continue
        entry = (lanes[who]["versions"][-1] if number == 1 else
                 state["rounds"][number - 2]["replies"][who])
        body = entry["anonymous"]
        if len(lanes) == 2:
            return body
        papers.append(f"## 匿名作者 {label}\n{body}")
    return "\n\n".join(papers)


def chair_packet(state, rounds):
    """Reconstruct all sealed reports and every reply available to the chair at this round."""
    order = state["automatic"]["order"]
    parts = [state["automatic"]["brief"]]
    for j, actor in enumerate(order, 1):
        parts.extend([f"独立报告 {j}", state["lanes"][actor]["versions"][-1]["anonymous"]])
    for j, rnd in enumerate(state["rounds"][:rounds], 1):
        parts.extend([f"第 {j} 轮重点", rnd["shared"]])
        for k, actor in enumerate(order, 1):
            parts.extend([f"第 {j} 轮作者 {k} 的答复", rnd["replies"][actor]["anonymous"]])
    return "\n".join(parts) + "\n【核对点】", parts[-1]
