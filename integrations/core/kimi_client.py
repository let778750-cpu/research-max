"""Kimi Code CLI subscription transport. The model sees only the current stdin."""
from collections import Counter
from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
from tempfile import TemporaryDirectory
import tomllib

from . import experiment
from .harness import digest, require


PROVIDER = "managed:kimi-code"
BASE = "https://api.kimi.com/coding/v1"
OAUTH = {"storage": "file", "key": "oauth/kimi-code"}
TOOLS = {"WebSearch", "FetchURL"}


def home_dir():
    return Path(os.environ.get("KIMI_CODE_HOME") or Path.home() / ".kimi-code").resolve()


def catalog(home):
    config = tomllib.loads((home / "config.toml").read_text(encoding="utf-8-sig"))
    models = {m["model"]: m for alias, m in config["models"].items()
              if m.get("provider") == PROVIDER and alias == "kimi-code/" + m["model"]}
    return config, models


def selected(config, models, options):
    model = options.get("model") or config.get("default_model", "").removeprefix("kimi-code/")
    require(model in models and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", model),
            "Kimi Code 当前订阅目录无此型号，请核对登录后的模型清单")
    item = models[model]
    levels = item.get("support_efforts", [])
    effort = options.get("effort")
    if effort is None and levels:
        effort = config.get("thinking", {}).get("effort") or item.get("default_effort")
    require(effort is None or effort in levels, "Kimi Code 当前型号不支持该思考档位")
    return model, effort


def local_config(model, item, effort, web):
    # Render only public routing fields. Never import user hooks, MCP or plugins.
    alias = "kimi-code/" + model
    caps = [c for c in item.get("capabilities", []) if c in ("thinking", "always_thinking", "tool_use")]
    lines = [f'default_model = "{alias}"', f'[providers."{PROVIDER}"]', 'type = "kimi"',
             f'base_url = "{BASE}"', 'api_key = ""', f'[providers."{PROVIDER}".oauth]',
             'storage = "file"', 'key = "oauth/kimi-code"', f'[models."{alias}"]',
             f'provider = "{PROVIDER}"', f'model = "{model}"', f'capabilities = {json.dumps(caps)}',
             f'max_context_size = {int(item["max_context_size"])}']
    for field in ("protocol", "beta_api", "adaptive_thinking", "support_efforts"):
        if field in item:
            lines.append(f"{field} = {json.dumps(item[field])}")
    if effort:
        lines += [f"default_effort = {json.dumps(effort)}", "[thinking]", "enabled = true",
                  f"effort = {json.dumps(effort)}"]
    if web:
        for action in ("search", "fetch"):
            section = "services.moonshot_" + action
            lines += [f"[{section}]", f'base_url = "{BASE}/{action}"', f"[{section}.oauth]",
                      'storage = "file"', 'key = "oauth/kimi-code"']
    return "\n".join(lines) + "\n"


@contextmanager
def auth_reference(home, target):
    """Let the official CLI refresh in place. Never copy tokens to a study."""
    source = home / "credentials"
    require(source.is_dir() and source.resolve() == source, "请核对 Kimi 登录存储位置")
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(source), str(target))
    else:
        target.symlink_to(source, target_is_directory=True)
    try:
        require(target.resolve() == source, "Kimi 登录引用不符")
        yield
    finally:
        if os.name == "nt":
            target.rmdir()  # remove the junction only
        else:
            target.unlink()


def result(events, model, version, web):
    from .research_clients import web_traces
    require(events and events[0].get("type") == "system.version" and events[0].get("version") == version,
            "Kimi Code 客户端版本已改变或缺少版本事件")
    end = events[-1]
    cid = end.get("session_id")
    require(end.get("type") == "session.resume_hint" and isinstance(cid, str) and cid, "Kimi 会话未完整结束")
    messages, traces, active, counts = [], [], set(), Counter()
    for event in events[1:-1]:
        require(event.get("session_id", cid) == cid, "Kimi 会话改变")
        role = event.get("role")
        if role == "tool":
            ref = event.get("tool_call_id")
            require(ref in active, "Kimi 工具回执不匹配")
            active.remove(ref)
        elif role == "assistant":
            require(not active, "Kimi 工具请求未闭合")
            if event.get("tool_calls"):
                for call in event["tool_calls"]:
                    fn = call["function"]
                    require(web and fn["name"] in TOOLS and call["id"] and call["id"] not in active,
                            "Kimi 使用未获准的工具")
                    active.add(call["id"])
                    counts[fn["name"]] += 1
                    traces.append(json.loads(fn["arguments"]))
            else:
                require(isinstance(event.get("content"), str) and event["content"].strip(), "Kimi 缺少正文")
                messages.append(event["content"])
        elif event.get("status_code") in (402, 429):
            raise ValueError("客户端配额或速率受限")
        else:
            raise ValueError("Kimi 客户端异常或未知事件")
    require(not active and len(messages) == 1 and events[-2].get("content") == messages[0],
            "Kimi 会话缺少唯一终稿")
    return messages, dict(session=digest(cid.encode()), configured=model, actual=None,
                          events=dict(counts, agent_message=1), web=web_traces(traces))


class Kimi:
    def __init__(self, options):
        self.home = home_dir()
        config, models = catalog(self.home)
        provider = config["providers"][PROVIDER]
        require(provider.get("type") == "kimi" and provider.get("base_url") == BASE
                and provider.get("oauth") == OAUTH and not provider.get("api_key"),
                "请核对 Kimi Code 官方订阅登录，未启用其他计费通道")
        self.model, self.effort = selected(config, models, options)
        self.item = models[self.model]
        prefix = self.home.parent
        self.work = prefix / "tmp"
        self.node = prefix / "node.exe"
        self.js = prefix / "node_modules/@moonshot-ai/kimi-code/dist/main.mjs"
        if not self.js.is_file():
            path = shutil.which("kimi")
            require(path, "未找到 Kimi Code CLI")
            self.js = Path(path).parent / "node_modules/@moonshot-ai/kimi-code/dist/main.mjs"
        require(self.js.is_file(), "未找到 npm 版 Kimi Code CLI")
        self.command = [str(self.node) if self.node.is_file() else "node", str(self.js)]

    @contextmanager
    def session(self, web):
        experiment.check_work(self.work)
        with TemporaryDirectory(dir=self.work, prefix="research-") as temp:
            root = Path(temp)
            profile, work, home, skills, tmp = (root / k for k in ("profile", "empty", "home", "skills", "tmp"))
            for path in (profile, work, home, skills, tmp):
                path.mkdir()
            env = {k:v for k,v in os.environ.items() if k.upper() in
                   {"SYSTEMROOT", "COMSPEC", "PATH", "PATHEXT", "WINDIR", "PROGRAMFILES", "PROGRAMFILES(X86)"}}
            env.update(HOME=str(profile), USERPROFILE=str(profile), APPDATA=str(profile/"roaming"),
                       LOCALAPPDATA=str(profile/"local"), TMP=str(tmp), TEMP=str(tmp), KIMI_CODE_HOME=str(home),
                       KIMI_CODE_NO_AUTO_UPDATE="1", KIMI_DISABLE_TELEMETRY="1", KIMI_CODE_INFINITE_RETRY="0",
                       KIMI_CODE_MODEL_CATALOG_REFRESH_ON_START="0", KIMI_CODE_MODEL_CATALOG_REFRESH_INTERVAL_MS="0")
            text = local_config(self.model, self.item, self.effort, web)
            (home / "config.toml").write_text(text, encoding="utf8")
            agent = root / "reader.md"
            tools = sorted(TOOLS) if web else []
            agent.write_text("---\nname: reader\ndescription: Independent review\ntools: " + json.dumps(tools)
                             + "\nsubagents: []\n---\nUse only authorized evidence. Return the requested JSON.\n",
                             encoding="utf8")
            flags = ["--agent-file", str(agent), "--skills-dir", str(skills), "-m", "kimi-code/" + self.model,
                     "--prompt", "--stdin", "--output-format", "stream-json"]
            yield work, env, flags

    def preflight(self):
        creds = self.home / "credentials/kimi-code.json"
        require(creds.is_file(), "Kimi Code 尚未登录")
        auth = json.loads(creds.read_bytes())
        require(auth.get("access_token") or auth.get("refresh_token"), "Kimi Code 尚未登录")
        del auth
        with self.session(False) as (work, env, _):
            version = experiment.run_cli([*self.command, "--version"], work, env, "", 30, plain=True)[0].strip()
            require(re.fullmatch(r"\d+\.\d+\.\d+", version), "未识别 Kimi Code 版本")
            help_text = experiment.run_cli([*self.command, "--help"], work, env, "", 30, plain=True)[0]
            require(all(k in help_text for k in ("--stdin", "--agent-file", "--skills-dir", "stream-json")),
                    "当前 Kimi Code CLI 缺少隔离投递参数，请更新")
            experiment.run_cli([*self.command, "doctor", "config"], work, env, "", 30, plain=True)
        self.version = version
        return version

    def run(self, messages, web, timeout):
        with self.session(web) as (work, env, flags):
            with auth_reference(self.home, Path(env["KIMI_CODE_HOME"]) / "credentials"):
                events, _ = experiment.run_cli([*self.command, *flags], work, env, "\n".join(messages), timeout)
        return result([e for _, e in events], self.model, self.version, web)
