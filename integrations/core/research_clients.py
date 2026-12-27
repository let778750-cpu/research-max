"""Actual text clients for approved R23 jobs. Public SQL runs only at the broker."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import re
import time
import tomllib

from . import experiment
from .harness import digest, privacy_scan, require


def web_traces(events):
    """Persist only observable public query/URL fields. Never retain raw streams or tool reasoning."""
    found = []
    def visit(obj, name=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k.lower() not in ("reasoning", "thought", "thinking", "metadata", "headers",
                                      "response", "output", "result", "credentials", "cookies"):
                    visit(v, k.lower())
        elif isinstance(obj, list):
            for v in obj:
                visit(v, name)
        elif isinstance(obj, str) and name in ("query", "queries", "url", "urls", "uri"):
            if obj.strip() and not privacy_scan(obj) and not re.search(
                r"(?i)(?:api[_-]?key|access[_-]?token|signature|auth|session|password|secret)\s*=", obj
            ) and (name.startswith("quer") or re.match(r"https?://[^/@\s]+/", obj)):
                pair = {"field": name, "value": obj}
                if pair not in found:
                    found.append(pair)
    for obj in events:
        visit(obj)
    return found


def observe_stream(update):
    """Bound streaming deltas in memory. Only counts go to the owner's progress view."""
    counts = Counter()
    last = 0.0
    opened_at = None
    def observe(event):
        nonlocal last, opened_at
        kind = event.get("event") or event.get("type")
        if kind == "step_update":
            step = event["step_update"]
            if step.get("step_type") != "tool":
                event["step_update"] = {k:step[k] for k in ("step_type","conversation_id") if k in step}
        elif kind in {"item.started", "item.updated", "item.completed"}:
            item = event.get("item", {})
            typ = item.get("type")
            if typ == "tool_call":
                # Only the exact empty-of-payload native wrapper can be checked below.
                if set(item) != {"type", "id", "tool"} or item.get("tool") != "exec":
                    event["item"] = {"type": typ}
                counts["wrappers"] += int(kind == "item.completed")
                if kind == "item.started":
                    opened_at = counts["web_items"]
                elif kind == "item.completed":
                    if opened_at == counts["web_items"]:
                        counts["without_web"] += 1
                    opened_at = None
            elif typ == "web_search":
                counts["web_items"] += int(kind == "item.completed")
                if kind == "item.completed":
                    action = item.get("action")
                    name = action.get("type") if isinstance(action, dict) else None
                    # Fixed counters only. Do not log unknown provider strings.
                    key = name if name in ("search", "open_page", "find_in_page", "other") else "unclassified"
                    counts["action_" + key] += 1
                if kind != "item.completed":
                    event["item"] = {k:item.get(k) for k in ("type", "id", "call_id")}
            elif kind != "item.completed" or typ != "agent_message":
                event["item"] = {"type":item.get("type")}
        counts["events"] += 1
        if kind in {"result", "turn.completed"}:
            counts["results"] += 1
        if update and (not last or time.monotonic() - last >= 45 or kind in {"result","turn.completed"}):
            last = time.monotonic()
            update(dict(counts))
        return event
    return observe


def _verified_web_frames(events, web):
    """Recognize an envelope only by its complete nested native web events.

    No generic exec, tool args, unpaired events, hidden tool kinds or web in
    a closed phase. Retain only structural counts, never transport identifiers.
    """
    outer, active, used = None, {}, set()
    frames = inside = completed = 0
    for event in events:
        kind = event.get("type")
        if kind not in ("item.started", "item.completed", "item.updated"):
            require(outer is None and not active, "Codex 检索边界跨越回合或出现异常事件")
            continue
        it = event["item"]
        typ = it.get("type")
        if typ in {"agent_message", "reasoning", "todo_list"}:
            require(not outer and not active, "Codex 检索段夹入非检索事件")
            continue
        require(typ in {"web_search", "tool_call"}, "Codex 出现范围外的项目事件")
        require(web, "Codex 本阶段未授权原生检索")
        key = it.get("id")
        require(isinstance(key, str) and key, "Codex 工具结构或事件编号不符")
        if typ == "tool_call":
            require(set(it) == {"type","id","tool"} and it["tool"] == "exec",
                    "Codex 未授权的通用工具或附加载荷")
            if kind == "item.started":
                require(not outer and not active and key not in used, "Codex 工具段嵌套或重复")
                outer, inside = key, 0
                used.add(key)
            else:
                require(kind == "item.completed", "Codex 工具段出现非首尾事件")
                require(key == outer, "Codex 工具段首尾编号不符")
                require(not active, "Codex 工具结束时内部检索未闭合")
                require(inside, "Codex 工具段未含原生检索")
                frames += 1
                outer = None
            continue
        call = it.get("call_id")
        require(isinstance(call, str) and call, "Codex 检索缺少调用编号")
        if kind == "item.started":
            require(key not in used, "Codex 重复的检索项目")
            active[key] = call
            used.add(key)
            continue
        require(active.get(key) == call, "Codex 检索调用首尾不匹配")
        if kind == "item.completed":
            action = it.get("action")
            verb = action.get("type") if isinstance(action, dict) else None
            require(verb in {"search","open_page","find_in_page"}, "Codex 检索动作不在授权范围")
            del active[key]
            completed += 1
            inside += int(outer is not None)
    require(not outer and not active, "Codex 检索或工具段未闭合")
    return {"web_envelopes": frames, "native_web": completed}


def codex_result(events, model, *, web=False):
    require(events and events[-1].get("type") == "turn.completed", "Codex 未完整结束")
    cid = next((e.get("thread_id") for e in events if e.get("type") == "thread.started"), None)
    items = [x["item"] for x in events if x.get("type") == "item.completed"]
    types = Counter(x["type"] for x in items)
    require(cid and sum(e.get("type") == "thread.started" for e in events) == 1 and
            all(e.get("thread_id", cid) == cid for e in events), "Codex 会话数量或标识不符")
    require(all(e.get("type") not in {"turn.failed","error"} for e in events) and not types.get("error"),
            "Codex 客户端回合或项目报错")
    scope = _verified_web_frames(events, web)
    messages = [x["text"] for x in items if x.get("type") == "agent_message"]
    require(messages, "Codex 缺答复")
    actual = next((x["model"] for x in events if x.get("model")), None)
    require(not actual or actual == model, "Codex 回显型号不匹配")
    traces = web_traces(x for x in items if x["type"] == "web_search")
    return [messages[-1]], dict(session=digest(cid.encode()), configured=model, actual=actual,
                                events=dict(types), web=traces, scope=scope)


def agy_result(events, model):
    init = events[0] if events else {}
    cid = init.get("conversation_id")
    info = init.get("init", {})
    require(cid and info.get("model") == model and info.get("permission_mode") == "strict",
            "Antigravity 会话、型号或权限不符")
    steps = [x["step_update"] for x in events if x.get("event") == "step_update"]
    types = Counter(s.get("step_type", "unknown") for s in steps)
    require(set(types) <= {"user_input", "agent_response", "tool", "error_message",
                           "checkpoint", "thinking", "model_response"} and
            all(x.get("conversation_id", cid) == cid for x in steps) and
            all(x.get("conversation_id", cid) == cid for x in events), "会话改变或越界工具")
    for step in steps:
        if step.get("step_type") == "tool":
            names = [step.get(k) for k in ("tool_name","name","tool") if isinstance(step.get(k), str)]
            require(not any(re.search(r"(?i)command|shell|terminal|file|directory|agent|workspace|mcp", x)
                            for x in names), "未授权的本地工具")
    messages = []
    for e in events:
        if e.get("event") != "result":
            continue
        obj = e["result"]
        if obj.get("status") != "SUCCESS" or obj.get("error"):
            error = str(obj.get("error", ""))
            if re.search("deadline|time.?out|timed out", error, re.I):
                raise TimeoutError("原生请求超时")
            if re.search("quota|exhausted|rate limit|too many requests", error, re.I):
                raise ValueError("客户端配额或速率受限")
            raise ValueError(f"原生客户端请求失败，已完整返回 {len(messages)} 段")
        require((obj.get("conversation_id") or e.get("conversation_id")) == cid, "会话标识改变")
        messages.append(obj.get("response") or "")
    require(messages, "Antigravity 缺答复")
    trace = web_traces(x for x in steps if x.get("step_type") == "tool")
    return messages, dict(session=digest(cid.encode()), configured=model, actual=info["model"],
                          events=dict(types), web=trace)


class Clients:
    """Each request starts fresh. Multipart AGY exchanges alone share one conversation."""
    def __init__(self, agy, routes, *, legacy=False):
        self.routes = routes
        self.agy = agy
        self.legacy = legacy
        self.models, self.efforts, self.kimi = {}, {}, {}

    def _codex(self):
        from codex import bridge as cd
        self.cd = cd
        self.codex = cd.find_codex_exe()
        require(self.codex, "未找到独立 Codex 客户端")
        experiment.check_work(cd.DEFAULT_WORKSPACE_ROOT)
        with TemporaryDirectory(dir=cd.DEFAULT_WORKSPACE_ROOT, prefix="research-") as t:
            d = cd.doctor(tmp_root=Path(t) / "tmp", profile_root=Path(t) / "profile")
            require(d["ok"] and not d["warnings"], "Codex 登录、版本或隔离配置待核")
            account = json.loads((cd.DEFAULT_HOME / "auth.json").read_bytes()).get("auth_mode")
            require(account == "chatgpt", "仅支持已登录的 ChatGPT 账户，未调用 API 计费")
        return d["version"]

    def preflight(self):
        versions = {}
        for actor, options in self.routes.items():
            client = options["client"]
            if client == "codex":
                if client not in versions:
                    versions[client] = self._codex()
                    home = self.cd.DEFAULT_HOME
                    config = tomllib.loads((home / "config.toml").read_text(encoding="utf-8-sig"))
                self.models[actor] = options.get("model") or self.cd._default_model_from_config(home)
                self.efforts[actor] = ("high" if self.legacy else
                                       options.get("effort") or config.get("model_reasoning_effort"))
            elif client == "kimi-code":
                from .kimi_client import Kimi
                k = self.kimi[actor] = Kimi(options)
                versions[client] = k.preflight()
                self.models[actor], self.efforts[actor] = k.model, k.effort
            else:
                require(client == "antigravity", "未知客户端")
                from antigravity import bridge as ag
                self.ag, self.exe = ag, ag.cli_path(self.agy)
                model = self.models[actor] = options.get("model") or ag.DEFAULT_MODEL
                with ag.clean_session(self.exe.parent) as (cwd, env):
                    q = ag.doctor(self.exe, cwd, env, model, scoped=True)
                require(q["addons"] == "none" and q["quota_available"], "有外部扩展或可用额度不足")
                versions[client] = q["version"]
        return dict(models=self.models, efforts=self.efforts, **versions, extra_credits=False, shell=False)

    def __call__(self, actor, messages, *, web, timeout, progress=None):
        model = self.models[actor]
        client = self.routes[actor]["client"]
        effort = self.efforts.get(actor)
        if client == "kimi-code":
            outputs, meta = self.kimi[actor].run(messages, web, timeout)
        elif client == "codex":
            cd = self.cd
            experiment.check_work(cd.DEFAULT_WORKSPACE_ROOT)
            with TemporaryDirectory(dir=cd.DEFAULT_WORKSPACE_ROOT, prefix="research-") as t:
                work = Path(t)
                cwd = work / "input"
                cwd.mkdir()
                env = cd.build_env(home=cd.DEFAULT_HOME, tmp_root=work / "tmp", profile_root=work / "home")
                cmd = [*cd._cmd_prefix(self.codex), "exec", "--strict-config", "--no-subagents",
                       "--json", "--ephemeral", "--skip-git-repo-check", "--ignore-rules",
                       "--disable", "shell_tool", "--disable", "unified_exec", "--disable", "apps",
                       "--disable", "plugins", "--disable", "image_generation", "--disable", "view_image",
                       "-s", "read-only", "-c",
                       'web_search="' + ("live" if web else "disabled") + '"',
                       *(["-c", "model_reasoning_effort=" + json.dumps(effort)] if effort else []),
                       "-m", model, "-C", str(cwd), "-"]
                events, _ = experiment.run_cli(cmd, cwd, env, "\n".join(messages), timeout,
                                               observe=observe_stream(progress))
                outputs, meta = codex_result([e for _, e in events], model, web=web)
        else:
            require(client == "antigravity", "未知客户端")
            ag = self.ag
            with ag.clean_session(self.exe.parent) as (cwd, env):
                flags = dict(toolPermission="strict", useG1Credits=False, allowNonWorkspaceAccess=False,
                             enableTerminalSandbox=True)
                cmd = [str(self.exe), "--no-server", "--model", model, "--settings", json.dumps(flags),
                       "--disable-slash-commands", "--sandbox", "--input-format", "stream-json",
                       "--output-format", "stream-json", "--print-timeout", f"{timeout}s"]
                payload = "".join(json.dumps(dict(event="user", message=dict(content=x)),
                                             ensure_ascii=False) + "\n" for x in messages)
                events, _ = experiment.run_cli(cmd, cwd, env, payload, timeout + 20,
                                               observe=observe_stream(progress))
                outputs, meta = agy_result([e for _, e in events], model)
        require(web or not (meta["events"].get("web_search") or meta["events"].get("tool")),
                "未授权使用工具的阶段出现工具事件")
        meta.update(web_requested=web, transport="native_cli", client=client, effort=effort)
        return outputs, meta
