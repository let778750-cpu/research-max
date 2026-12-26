"""Isolated standalone Codex CLI adapter for research-max."""

from __future__ import annotations

import argparse
from contextlib import contextmanager
from tempfile import TemporaryDirectory
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import tomllib
from typing import Any

_INTEGRATIONS_DIR = Path(__file__).resolve().parents[1]
if str(_INTEGRATIONS_DIR) not in sys.path:
    sys.path.insert(0, str(_INTEGRATIONS_DIR))

from core import experiment, study  # noqa: E402
from core.harness import (  # noqa: E402
    RunRecord,
    atomic_write,
    check_brief,
    find_runs,
    load_modes,
    new_run,
    now,
    privacy_scan,
    require,
    sha256_bytes,
    sha256_file,
)

DEFAULT_ROOT = Path(r"D:\Codex")
DEFAULT_CLI_DIR = DEFAULT_ROOT / "cli"
DEFAULT_HOME = DEFAULT_ROOT / "home"
DEFAULT_PROFILE = DEFAULT_ROOT / "profile"
DEFAULT_WORKSPACE_ROOT = DEFAULT_ROOT / "workspace"
DEFAULT_TMP = DEFAULT_ROOT / "tmp"
DEFAULT_MODEL = "gpt-6.3-astra"
MIN_VERSION = (0, 179, 0)
MAX_IMAGE_BYTES = 20 * 1024 * 1024
IMAGE_EXTS = frozenset({".png", ".jpg", ".webp"})
ENV_WHITELIST = frozenset({"SYSTEMROOT", "PATH", "PATHEXT", "COMSPEC", "USERNAME"})

_SHELL_PREFIX_RE = re.compile(
    r'^\s*"?[A-Za-z]:\\+Windows\\+System32\\+(?:WindowsPowerShell\\+v1\.0\\+powershell\.exe|cmd\.exe)"?\s+',
    re.I,
)
_DRIVE_PATH_RE = re.compile(r"(?<![\w])([A-Za-z]:[\\/][^\s\"'`;|<>()]+)")


def find_codex_exe(explicit: str | None = None, cli_dir: Path = DEFAULT_CLI_DIR) -> Path | None:
    if explicit:
        p = Path(explicit)
        return p if p.is_file() else None
    nm = cli_dir / "node_modules"
    if nm.is_dir():
        for cand in sorted(nm.rglob("codex.exe")):
            if cand.is_file():
                return cand
        cmd = nm / ".bin" / "codex.cmd"
        if cmd.is_file():
            return cmd
    return None


def _cmd_prefix(exe: Path) -> list[str]:
    if exe.suffix.lower() == ".py":
        return [sys.executable, "-X", "utf8", "-B", str(exe)]
    return [str(exe)]


def _parse_version(text: str) -> tuple[int, int, int] | None:
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", text or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def _default_model_from_config(home: Path) -> str:
    cfg = home / "config.toml"
    if cfg.is_file():
        try:
            data = tomllib.loads(cfg.read_text(encoding="utf-8"))
            if isinstance(data.get("model"), str) and data["model"].strip():
                return data["model"].strip()
        except Exception:
            pass
    return DEFAULT_MODEL


def build_env(
    *,
    home: Path,
    tmp_root: Path,
    profile_root: Path,
    redirect_profile: bool = True,
) -> dict[str, str]:
    env: dict[str, str] = {}
    for k, v in os.environ.items():
        if k.upper() in ENV_WHITELIST:
            if k.upper() == "PATH":
                parts = [
                    p
                    for p in v.split(os.pathsep)
                    if "CodexPrimaryRuntime" not in p
                    and "OpenAI.Codex" not in p
                    and ".codex" not in p.lower()
                ]
                env[k] = os.pathsep.join(parts)
            else:
                env[k] = v
    tmp_root.mkdir(parents=True, exist_ok=True)
    env["CODEX_HOME"] = str(home)
    env["PYTHONUTF8"] = "1"
    env["TEMP"] = str(tmp_root)
    env["TMP"] = str(tmp_root)
    if redirect_profile:
        roaming = profile_root / "AppData" / "Roaming"
        local = profile_root / "AppData" / "Local"
        roaming.mkdir(parents=True, exist_ok=True)
        local.mkdir(parents=True, exist_ok=True)
        env["USERPROFILE"] = str(profile_root)
        env["HOME"] = str(profile_root)
        env["APPDATA"] = str(roaming)
        env["LOCALAPPDATA"] = str(local)
    else:
        for k in ("USERPROFILE", "HOME", "APPDATA", "LOCALAPPDATA"):
            if k in os.environ:
                env[k] = os.environ[k]
    return env


def _is_under_any(path_str: str, allowed_roots: list[Path]) -> bool:
    cleaned = path_str.rstrip(".,;:")
    try:
        resolved = Path(cleaned).resolve()
    except OSError:
        resolved = Path(os.path.normpath(cleaned))
    for root in allowed_roots:
        try:
            if resolved.is_relative_to(root.resolve()):
                return True
        except (ValueError, OSError):
            if os.path.normcase(str(resolved)).startswith(os.path.normcase(str(root.resolve()))):
                return True
    return False


def _scan_outside_paths(command: str, allowed_roots: list[Path]) -> list[str]:
    body = _SHELL_PREFIX_RE.sub("", command)
    found: list[str] = []
    for m in _DRIVE_PATH_RE.finditer(body):
        raw = m.group(1).rstrip(".,;:")
        if not _is_under_any(raw, allowed_roots):
            flag = f"outside_path:{raw}"
            if flag not in found:
                found.append(flag)
    return found


def _extract_exec_event(ev: dict[str, Any]) -> tuple[bool, str | None, str | None]:
    """Return (is_tool_or_cmd_event, dedup_id, command_text)."""
    ev_type = str(ev.get("type") or "")
    item = ev.get("item") if isinstance(ev.get("item"), dict) else None
    if item is not None:
        item_type = str(item.get("type") or "")
        item_id = str(item.get("id") or "")
        if item_type == "command_execution":
            cmd = item.get("command")
            return True, item_id or None, str(cmd) if cmd else None
        if item_type in ("tool_call", "mcp_tool_call", "exec_command"):
            cmd = item.get("command")
            return True, item_id or None, str(cmd) if cmd else None
    if ev_type in ("command_execution", "exec_command", "tool_call"):
        cmd = ev.get("command")
        return True, str(ev.get("id") or "") or None, str(cmd) if cmd else None
    return False, None, None


def doctor(
    *,
    codex_exe: str | None = None,
    home: Path = DEFAULT_HOME,
    workspace_root: Path = DEFAULT_WORKSPACE_ROOT,
    tmp_root: Path = DEFAULT_TMP,
    profile_root: Path = DEFAULT_PROFILE,
    probe: bool = False,
) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    exe = find_codex_exe(codex_exe)
    version_str = ""
    if exe is None:
        warnings.append("codex 可执行文件未找到")
    else:
        try:
            env = build_env(home=home, tmp_root=tmp_root, profile_root=profile_root)
            p = subprocess.run(
                [*_cmd_prefix(exe), "--version"],
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=30,
            )
            version_str = (p.stdout or p.stderr).strip()
            ver = _parse_version(version_str)
            if p.returncode != 0 or ver is None:
                warnings.append(f"无法识别版本: {version_str}")
            elif ver < MIN_VERSION:
                warnings.append(f"版本过低: {version_str} < {'.'.join(map(str, MIN_VERSION))}")
        except Exception as exc:
            warnings.append(f"版本检查失败: {exc}")

    auth_file = home / "auth.json"
    if not auth_file.is_file():
        errors.append(f"缺少认证文件: {auth_file}")

    for agents_cand in (Path(r"D:\AGENTS.md"), DEFAULT_ROOT / "AGENTS.md", home / "AGENTS.md"):
        if agents_cand.exists():
            errors.append(f"禁止存在的规则文件: {agents_cand}")

    cfg_file = home / "config.toml"
    if not cfg_file.is_file():
        warnings.append(f"缺少配置文件: {cfg_file}")
    else:
        try:
            cfg = tomllib.loads(cfg_file.read_text(encoding="utf-8"))
            if cfg.get("mcp_servers"):
                warnings.append("config.toml 包含 mcp_servers")
            if cfg.get("hooks"):
                warnings.append("config.toml 包含 hooks")
        except Exception as exc:
            warnings.append(f"config.toml 解析失败: {exc}")

    probe_result: dict[str, Any] | None = None
    if probe:
        if exe is None:
            errors.append("探针失败: codex 可执行文件不存在")
        else:
            probe_dir = workspace_root / "_probe"
            probe_dir.mkdir(parents=True, exist_ok=True)
            probe_out = tmp_root / "doctor_probe_report.md"
            env = build_env(home=home, tmp_root=tmp_root, profile_root=profile_root)
            p = subprocess.run(
                [
                    *_cmd_prefix(exe),
                    "exec",
                    "--strict-config",
                    "--skip-git-repo-check",
                    "--ephemeral",
                    "--ignore-rules",
                    "-C",
                    str(probe_dir),
                    "-s",
                    "read-only",
                    "-o",
                    str(probe_out),
                    "-",
                ],
                input="只回复 OK\n",
                env=env,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            reply = probe_out.read_text(encoding="utf-8", errors="replace").strip() if probe_out.is_file() else ""
            probe_result = {"exit_code": p.returncode, "reply": reply}
            if p.returncode != 0 or "OK" not in (reply or p.stdout):
                errors.append(f"探针失败: rc={p.returncode}, reply={reply!r}")

    return {
        "ok": not errors,
        "codex": str(exe) if exe else "",
        "version": version_str,
        "warnings": warnings,
        "errors": errors,
        **({"probe": probe_result} if probe_result is not None else {}),
    }


def _run_subprocess(
    argv: list[str],
    prompt: str,
    env: dict[str, str],
    *,
    blind: bool,
    timeout: int,
    allowed_roots: list[Path],
) -> dict[str, Any]:
    proc = subprocess.Popen(
        argv,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    timed_out = threading.Event()

    def _on_timeout() -> None:
        timed_out.set()
        try:
            proc.kill()
        except OSError:
            pass

    timer = threading.Timer(timeout, _on_timeout)
    timer.start()

    stderr_chunks: list[str] = []

    def _drain_stderr() -> None:
        assert proc.stderr is not None
        for line in proc.stderr:
            stderr_chunks.append(line)

    stderr_thread = threading.Thread(target=_drain_stderr, daemon=True)
    stderr_thread.start()

    commands: list[str] = []
    seen_cmd_ids: set[str] = set()
    flags: list[str] = []
    json_events = 0
    blind_violated = False
    executed = used_tool = False

    try:
        assert proc.stdin is not None
        try:
            proc.stdin.write(prompt)
            proc.stdin.flush()
        except BrokenPipeError:
            pass
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass

        assert proc.stdout is not None
        for line in proc.stdout:
            s = line.strip()
            if not s or not s.startswith("{"):
                continue
            try:
                ev = json.loads(s)
            except json.JSONDecodeError:
                continue
            if not isinstance(ev, dict):
                continue
            json_events += 1
            is_exec, dedup_id, cmd_text = _extract_exec_event(ev)
            if not is_exec:
                continue
            used_tool = True
            if blind:
                blind_violated = True
                try:
                    proc.terminate()
                    proc.wait(timeout=3)
                except Exception:
                    try:
                        proc.kill()
                    except OSError:
                        pass
                break
            item = ev.get("item") or {}
            if ev.get("type") == "item.completed" and item.get("type") == "command_execution":
                executed |= item.get("exit_code") == 0 and item.get("status") == "completed"
            if cmd_text:
                key = dedup_id or f"cmd:{len(commands)}:{cmd_text}"
                if key not in seen_cmd_ids:
                    seen_cmd_ids.add(key)
                    commands.append(cmd_text)
                    for fl in _scan_outside_paths(cmd_text, allowed_roots):
                        if fl not in flags:
                            flags.append(fl)

        proc.wait()
    finally:
        timer.cancel()
        stderr_thread.join(timeout=5)
        for stream in (proc.stdout, proc.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass

    return {
        "exit_code": proc.returncode,
        "timed_out": timed_out.is_set(),
        "blind_violated": blind_violated,
        "commands": commands,
        "flags": flags,
        "json_events": json_events,
        "executed": executed,
        "used_tool": used_tool,
        "stderr": "".join(stderr_chunks)[-2000:],
    }


def run_task(
    *,
    root: Path,
    slug: str,
    mode: str,
    brief_path: Path,
    materials: list[Path] | None = None,
    images: list[Path] | None = None,
    blind: bool = False,
    authorized: bool = False,
    model: str | None = None,
    timeout: int = 1800,
    codex_exe: str | None = None,
    home: Path = DEFAULT_HOME,
    workspace_root: Path = DEFAULT_WORKSPACE_ROOT,
    tmp_root: Path = DEFAULT_TMP,
    profile_root: Path = DEFAULT_PROFILE,
) -> dict[str, Any]:
    require(authorized, "必须显式传入 --authorized 才允许运行")
    require(timeout >= 1, "timeout 必须为正整数")
    modes = load_modes()
    require(mode in modes, f"未知 mode: {mode}（允许: {sorted(modes)}）")

    brief_file = Path(brief_path).resolve()
    require(brief_file.is_file(), f"BRIEF 文件不存在: {brief_path}")
    brief_raw = brief_file.read_bytes()
    brief_text = brief_raw.decode("utf-8-sig").replace("\r\n", "\n")
    brief_issues = check_brief(brief_text)
    require(not brief_issues, "BRIEF 校验失败: " + "; ".join(brief_issues))
    leaks = privacy_scan(brief_text)
    require(not leaks, f"BRIEF 触发隐私扫描（{len(leaks)} 处），中止外发")

    img_paths: list[Path] = []
    img_records: list[dict[str, str]] = []
    for img in images or []:
        ip = Path(img).resolve()
        require(ip.is_file(), f"图片不存在: {img}")
        require(ip.suffix.lower() in IMAGE_EXTS, f"不支持的图片格式（仅 png/jpg/webp）: {ip.name}")
        require(ip.stat().st_size <= MAX_IMAGE_BYTES, f"图片超过 20 MB 上限: {ip.name}")
        img_paths.append(ip)
        img_records.append({"name": ip.name, "sha256": sha256_file(ip)})

    mat_paths: list[Path] = []
    for mat in materials or []:
        mp = Path(mat).resolve()
        require(mp.is_file(), f"材料文件不存在: {mat}")
        mat_paths.append(mp)

    exe = find_codex_exe(codex_exe)
    require(exe is not None, "找不到 codex 可执行文件")
    resolved_model = model or _default_model_from_config(home)

    run_id, run_dir = new_run(root, slug)
    dest_brief = run_dir / "BRIEF.md"
    atomic_write(dest_brief, brief_raw)

    workspace = workspace_root.resolve() / run_id
    workspace.mkdir(parents=True, exist_ok=True)
    mat_records: list[dict[str, str]] = []
    if not blind:
        used_names: set[str] = set()
        for mp in mat_paths:
            name = mp.name
            if name in used_names:
                stem, suf = mp.stem, mp.suffix
                idx = 2
                while f"{stem}_{idx}{suf}" in used_names:
                    idx += 1
                name = f"{stem}_{idx}{suf}"
            used_names.add(name)
            shutil.copy2(mp, workspace / name)
            mat_records.append({"name": name, "sha256": sha256_file(mp)})

    report_path = run_dir / "REPORT.md"
    argv = [
        *_cmd_prefix(exe),
        "exec",
        "--json",
        "--ephemeral",
        "--skip-git-repo-check",
        "--ignore-rules",
        "--strict-config",
        "-C",
        str(workspace),
        "-m",
        resolved_model,
        "-s",
        "read-only",
        "-o",
        str(report_path),
    ]
    for ip in img_paths:
        argv.extend(["-i", str(ip)])
    argv.append("-")

    record = RunRecord(
        tool="codex",
        model=resolved_model,
        mode=mode,
        blind=blind,
        created=now(),
        brief_sha256=sha256_bytes(brief_raw),
        materials=mat_records,
        images=img_records,
        argv=argv,
        status="prepared",
    )
    record.save(run_dir)

    stdin_prompt = f"{brief_text.strip()}\n\n## 本次分工（{mode}）\n{modes[mode]}\n"
    if blind:
        stdin_prompt += "严禁调用任何工具或执行任何命令，仅基于以上给定文本独立作答。\n"
    elif os.name == "nt" and mat_records:
        # Windows PowerShell 5 may encode its output pipe in the system code page.
        stdin_prompt += "PowerShell 读取 UTF-8 材料可用 [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false); Get-Content -Encoding UTF8 -LiteralPath <文件>\n"

    record.status = "running"
    record.started_at = now()
    record.save(run_dir)

    allowed_roots = [workspace, tmp_root.resolve()]
    env = build_env(home=home, tmp_root=tmp_root, profile_root=profile_root, redirect_profile=True)
    res = _run_subprocess(
        argv, stdin_prompt, env, blind=blind, timeout=timeout, allowed_roots=allowed_roots
    )
    if res["exit_code"] != 0 and res["json_events"] == 0 and not res["timed_out"]:
        env_fallback = build_env(
            home=home, tmp_root=tmp_root, profile_root=profile_root, redirect_profile=False
        )
        res = _run_subprocess(
            argv, stdin_prompt, env_fallback, blind=blind, timeout=timeout, allowed_roots=allowed_roots
        )
        if "profile_not_redirected" not in res["flags"]:
            res["flags"].append("profile_not_redirected")

    record.finished_at = now()
    record.exit_code = res["exit_code"]
    record.commands = res["commands"]
    record.flags = res["flags"]

    if res["blind_violated"]:
        record.status = "failed"
        record.reason = "tool_use_in_blind"
    elif res["timed_out"]:
        record.status = "failed"
        record.reason = "timeout"
    elif res["exit_code"] != 0:
        record.status = "failed"
        record.reason = f"exit_{res['exit_code']}"
    elif not report_path.is_file() or not report_path.read_text(encoding="utf-8", errors="replace").strip():
        record.status = "failed"
        record.reason = "empty_report"
    else:
        record.status = "returned"
        record.reason = ""
        record.report_sha256 = sha256_file(report_path)
        if res["executed"]:
            record.execution_provenance = "readonly_command"
        elif not res["used_tool"] and res["json_events"]:
            record.execution_provenance = "text_only"

    record.save(run_dir)
    return {"run_id": run_id, "dir": str(run_dir), **record.to_dict()}


@contextmanager
def _experiment_session(work):
    with TemporaryDirectory(dir=work, prefix="codex-exp-") as space:
        base = Path(space)
        cwd = base / "input"
        cwd.mkdir()
        env = build_env(home=DEFAULT_HOME, tmp_root=base / "tmp", profile_root=base / "profile")
        yield cwd, env


def _experiment(cwd, env, prompt, req, record):
    exe = find_codex_exe()
    require(exe is not None and req["sandbox"] == "workspace-write", "缺少独立客户端或实验权限不符")
    home = Path(env["CODEX_HOME"])
    cfg = home / "config.toml"
    config = tomllib.loads(cfg.read_text(encoding="utf-8")) if cfg.exists() else {}
    require(not (home / "AGENTS.md").exists() and not (home / "hooks.json").exists()
            and not config.get("mcp_servers") and not config.get("hooks"), "实验配置继承了规则或外部工具")
    argv = [*_cmd_prefix(exe), "exec", "--json", "--ephemeral", "--skip-git-repo-check",
            "--ignore-rules", "--strict-config", "-C", str(cwd), "-m", req["model"],
            "-s", req["sandbox"], "-c", "sandbox_workspace_write.network_access=false", "-"]
    events, err = experiment.run_cli(argv, cwd, env, prompt, req["timeout"])
    # Only completed shell calls provide execution evidence. Never save reasoning or raw output.
    starts, answer = {}, ""
    require(events and events[-1][1].get("type") == "turn.completed", "缺少完整 Codex 终态")
    for ts, event in events:
        kind, item = event.get("type"), event.get("item", {})
        require(kind not in {"turn.failed", "error"} and not event.get("error"), "Codex 执行失败")
        tag, key = item.get("type"), item.get("id")
        require(tag not in {"mcp_tool_call", "web_search", "collab_tool_call"}, "实验出现额外工具")
        if tag == "agent_message" and kind == "item.completed":
            answer = item.get("text", "")
        if tag == "file_change":
            for change in item.get("changes", []):
                path = Path(change["path"])
                require((cwd / path).resolve().is_relative_to(cwd), "发现工作区外修改")
        if tag != "command_execution":
            continue
        command = item.get("command") or ""
        require(not _scan_outside_paths(command, [cwd, Path(env["TEMP"])]), "发现工作区外路径，需复核")
        if kind == "item.started":
            starts[key] = ts
        if kind == "item.completed":
            ok = item.get("status") == "completed" and item.get("exit_code") == 0
            record["execution"].append(dict(start=starts.pop(key, None), end=ts, status="ok" if ok else "failed",
                                            exit_code=item.get("exit_code"), command_sha256=sha256_bytes(command.encode())))
    require(not starts and not re.search(r"denied|not permitted|permission required", err, re.I),
            "命令未结束或客户端报告权限拒绝")
    if err.strip():
        record["diagnostics"] = "stderr_present"
    return answer


def inspect_runs(root: Path, run_id: str | None = None) -> dict[str, Any]:
    runs = find_runs(root, run_id)
    for entry in runs:
        record = entry["data"]
        if record.get("kind") == "experiment":
            experiment.check(Path(entry["dir"]), record, record["tool"])
    if run_id is not None:
        require(runs, f"尚无运行回执: {run_id}")
        return runs[0]
    return {"root": str(Path(root).resolve()), "count": len(runs), "runs": runs}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Isolated Codex CLI bridge")
    sub = parser.add_subparsers(dest="cmd", required=True)

    experiment.register(sub, DEFAULT_MODEL)
    study.register(sub)
    p_doc = sub.add_parser("doctor")
    p_doc.add_argument("--probe", action="store_true")
    p_doc.add_argument("--codex")
    p_doc.add_argument("--home", type=Path, default=DEFAULT_HOME)
    p_doc.add_argument("--workspace-root", type=Path, default=DEFAULT_WORKSPACE_ROOT)
    p_doc.add_argument("--tmp-root", type=Path, default=DEFAULT_TMP)
    p_doc.add_argument("--profile-root", type=Path, default=DEFAULT_PROFILE)

    p_run = sub.add_parser("run")
    p_run.add_argument("--root", type=Path, required=True)
    p_run.add_argument("--slug", required=True)
    p_run.add_argument("--mode", required=True)
    p_run.add_argument("--brief", type=Path, required=True)
    p_run.add_argument("--material", type=Path, action="append", default=[])
    p_run.add_argument("--image", type=Path, action="append", default=[])
    p_run.add_argument("--blind", action="store_true")
    p_run.add_argument("--authorized", action="store_true")
    p_run.add_argument("--model")
    p_run.add_argument("--timeout", type=int, default=1800)
    p_run.add_argument("--codex")
    p_run.add_argument("--home", type=Path, default=DEFAULT_HOME)
    p_run.add_argument("--workspace-root", type=Path, default=DEFAULT_WORKSPACE_ROOT)
    p_run.add_argument("--tmp-root", type=Path, default=DEFAULT_TMP)
    p_run.add_argument("--profile-root", type=Path, default=DEFAULT_PROFILE)

    p_ins = sub.add_parser("inspect")
    p_ins.add_argument("--root", type=Path, required=True)
    p_ins.add_argument("--run")

    args = parser.parse_args(argv)
    if args.cmd == "research":
        result = study.cli(args, "codex")
        if result is not None:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    if args.cmd in ("prepare-experiment", "experiment"):
        res = (experiment.prepare(args, "codex") if args.cmd == "prepare-experiment" else
               experiment.dispatch(args, "codex", _experiment_session, _experiment))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    if args.cmd == "doctor":
        res = doctor(
            codex_exe=args.codex,
            home=args.home,
            workspace_root=args.workspace_root,
            tmp_root=args.tmp_root,
            profile_root=args.profile_root,
            probe=args.probe,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "run":
        res = run_task(
            root=args.root,
            slug=args.slug,
            mode=args.mode,
            brief_path=args.brief,
            materials=args.material,
            images=args.image,
            blind=args.blind,
            authorized=args.authorized,
            model=args.model,
            timeout=args.timeout,
            codex_exe=args.codex,
            home=args.home,
            workspace_root=args.workspace_root,
            tmp_root=args.tmp_root,
            profile_root=args.profile_root,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["status"] == "returned" else 1
    res = inspect_runs(args.root, args.run)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    records = res["runs"] if args.run is None else [res]
    return int(any(r["report_integrity"] in ("missing", "mismatch", "unreadable") for r in records))


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        print(f"未通过：{exc}", file=sys.stderr)
        raise SystemExit(2)
