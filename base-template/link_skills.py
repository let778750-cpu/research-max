#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""link_skills.py — 将 research-max 技能扁平挂载到基座工作区的客户端技能目录。

默认把每个技能目录分别挂载到：
  <root>/.claude/skills/<skill-name>
  <root>/.agents/skills/<skill-name>

特性：
- 跨平台：Windows 优先创建目录联接（junction，无需管理员权限），失败时尝试符号链接；
  POSIX 使用符号链接；--copy 则复制目录内容（不复制 __pycache__/.pyc/.git）。
- 幂等：已指向正确目标的链接或已复制目录重复执行不会报错或重建。
- 防覆盖：绝不覆盖已存在的真实目录、文件或指向别处的链接；预检发现任一冲突即整批中止（零写入）并非零退出。
- 可检查与可卸载：--check 只读校验不写任何文件；--unlink 只移除本工具清单记录且目标未变的项。
- 自动维护 .gitignore（跳过 .claude/skills、.agents/skills 与清单文件），避免本地链接入库。

用法示例：
  python base-template/link_skills.py --root <基座根目录> --check
  python base-template/link_skills.py --root <基座根目录>
  python base-template/link_skills.py --root <基座根目录> --copy --skills figure-craft paper-writing
  python base-template/link_skills.py --root <基座根目录> --unlink

只用本地文件，不联网、不调用模型。退出码：0 成功；1 检查失败或部分目标未达成；2 参数错误。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
from pathlib import Path
from typing import Iterable

SKILLS = (
    "research-topic",
    "research-execution",
    "paper-writing",
    "figure-craft",
    "report-writing",
    "turn-report",
    "effort-guard",
)

SKILL_HOSTS = (".claude/skills", ".agents/skills")
MANIFEST_NAME = ".research-max-links.json"
GITIGNORE_ENTRIES = ("/.claude/skills/", "/.agents/skills/", f"/{MANIFEST_NAME}")
SKILL_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
COPY_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".git", ".pytest_cache")


class LinkToolError(Exception):
    pass


def norm_path(p: Path) -> str:
    return os.path.normcase(os.path.normpath(str(p.resolve())))


def is_link_like(path: Path) -> bool:
    """识别符号链接与 Windows 目录 junction 等 reparse point。"""
    if path.is_symlink():
        return True
    if os.name == "nt":
        try:
            st = os.lstat(path)
            attrs = getattr(st, "st_file_attributes", 0)
            return bool(attrs & stat.FILE_ATTRIBUTE_REPARSE_POINT)
        except OSError:
            return False
    return False


def rel_posix(path: Path, root: Path) -> str:
    return path.relative_to(root).as_posix()


def load_manifest(root: Path) -> dict:
    mp = root / MANIFEST_NAME
    if not mp.exists():
        return {"version": 1, "links": []}
    try:
        data = json.loads(mp.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise LinkToolError(f"清单文件无法解析：{mp}（{exc}）。请人工核对后处理，脚本不会覆盖未知状态。") from exc
    if not isinstance(data, dict) or not isinstance(data.get("links"), list):
        raise LinkToolError(f"清单格式不符合预期：{mp}")
    return data


def save_manifest(root: Path, data: dict) -> None:
    mp = root / MANIFEST_NAME
    if not data["links"]:
        mp.unlink(missing_ok=True)
        return
    tmp = mp.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(mp)


def ensure_gitignore(root: Path) -> list[str]:
    """确保基座 .gitignore 忽略技能目录与清单，返回追加的行。"""
    gi = root / ".gitignore"
    existing_text = gi.read_text(encoding="utf-8") if gi.exists() else ""
    lines = existing_text.splitlines()

    def covered(entry: str) -> bool:
        variants = {entry, entry.rstrip("/"), entry.lstrip("/"), entry.rstrip("/").lstrip("/")}
        return any(line.strip() in variants for line in lines)

    missing = [e for e in GITIGNORE_ENTRIES if not covered(e)]
    if missing:
        addition = ""
        if lines and lines[-1].strip() != "":
            addition += "\n"
        addition += "\n# research-max skills (managed by base-template/link_skills.py)\n"
        addition += "\n".join(missing) + "\n"
        with gi.open("a", encoding="utf-8", newline="\n") as f:
            f.write(addition)
    return missing


def create_dir_link(link: Path, target: Path) -> str:
    """创建目录链接，返回模式名称 junction / symlink。"""
    link.parent.mkdir(parents=True, exist_ok=True)
    target_abs = target.resolve()
    if os.name == "nt":
        proc = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target_abs)],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if proc.returncode == 0 and is_link_like(link) and norm_path(link) == norm_path(target_abs):
            return "junction"
        # mklink 失败时清理可能的残留并重试符号链接（开发者模式下可用）
        if os.path.lexists(link):
            try:
                link.unlink()
            except OSError:
                pass
    try:
        os.symlink(str(target_abs), str(link), target_is_directory=True)
        return "symlink"
    except OSError as exc:
        raise LinkToolError(
            f"无法为 {link} 创建链接（{exc}）。Windows 可在设置中开启“开发人员模式”，或改用 --copy 复制安装。"
        ) from exc


def create_copy(link: Path, target: Path) -> None:
    link.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(target, link, ignore=COPY_IGNORE)


def inspect_target(link: Path, target: Path, want_copy: bool, manifest_record: dict | None) -> str:
    """返回目标当前状态：missing / ok / conflict，并解释原因。"""
    if not os.path.lexists(link):
        return "missing"
    if want_copy:
        if is_link_like(link) or not link.is_dir():
            return "conflict: 目标是链接或文件，但本次指定了 --copy；如需替换请先 --unlink"
        if manifest_record and manifest_record.get("mode") == "copy":
            m_target = manifest_record.get("target", "")
            if m_target and norm_path(Path(m_target)) == norm_path(target) and (link / "SKILL.md").is_file():
                return "ok"
        return "conflict: 目标已存在非本工具管理的目录（或复制来源不同），脚本不覆盖"

    if is_link_like(link):
        try:
            if norm_path(link) == norm_path(target):
                return "ok"
        except OSError:
            return "conflict: 链接目标无法解析（悬空链接）"
        return f"conflict: 链接已指向其他位置（{link.resolve()}）"
    return "conflict: 目标已是普通目录或文件，脚本绝不覆盖人工内容"


def add_manifest_record(records: list[dict], rel: str, target: Path, mode: str) -> None:
    for rec in records:
        if rec["path"] == rel:
            rec["target"] = str(target.resolve())
            rec["mode"] = mode
            return
    records.append({"path": rel, "target": str(target.resolve()), "mode": mode})


def plan_targets(root: Path, skills: Iterable[str], hosts: Iterable[str]) -> list[tuple[str, Path, Path]]:
    items = []
    for host in hosts:
        for skill in skills:
            rel = f"{host}/{skill}"
            items.append((rel, root / host / skill, skill))
    return items


def do_link(root: Path, repo: Path, skills: list[str], copy: bool) -> int:
    for skill in skills:
        src = repo / skill
        if not (src / "SKILL.md").is_file():
            print(f"[错误] 源技能缺少 SKILL.md：{src}", file=sys.stderr)
            return 2

    data = load_manifest(root)
    records = data["links"]
    rec_by_rel = {r["path"]: r for r in records}
    errors: list[str] = []
    changed = False
    gitignore_touched = False

    # 先处理 --copy 且目标已是本工具管理的链接/旧复制：不自动删除，要求先 unlink，避免误删
    planned = plan_targets(root, skills, SKILL_HOSTS)
    statuses: list[tuple[str, Path, Path, str]] = []
    for rel, link, skill_name in planned:
        target = repo / skill_name
        st = inspect_target(link, target, copy, rec_by_rel.get(rel))
        statuses.append((rel, link, target, st))

    blocking_conflicts = [s for s in statuses if s[3].startswith("conflict")]
    if blocking_conflicts:
        for rel, _, _, st in blocking_conflicts:
            print(f"[冲突] {rel}: {st}，跳过（已存在内容保持不变）", file=sys.stderr)
        return 1

    for rel, link, target, st in statuses:
        if st == "missing":
            try:
                if copy:
                    create_copy(link, target)
                    mode = "copy"
                else:
                    mode = create_dir_link(link, target)
            except (OSError, LinkToolError) as exc:
                errors.append(f"{rel}: {exc}")
                continue
            add_manifest_record(records, rel, target, mode)
            changed = True
            print(f"[已挂载:{mode}] {rel} -> {target}")
        else:
            rec = rec_by_rel.get(rel)
            mode = "copy" if copy else ("junction" if os.name == "nt" else "symlink")
            if rec and rec.get("mode"):
                mode = rec["mode"]
            add_manifest_record(records, rel, target, mode)
            if rec is None:
                changed = True
            print(f"[已就绪] {rel}")

    # 写 manifest（保持排序稳定）
    records.sort(key=lambda r: r["path"])
    if changed or not (root / MANIFEST_NAME).exists():
        root.mkdir(parents=True, exist_ok=True)
        save_manifest(root, data)
    added_gi = ensure_gitignore(root)
    gitignore_touched = bool(added_gi)
    if gitignore_touched:
        print(f"[.gitignore] 已追加忽略项：{', '.join(added_gi)}")

    if errors:
        for e in errors:
            print(f"[错误] {e}", file=sys.stderr)
        return 1
    return 0


def do_check(root: Path, repo: Path, skills: list[str], copy: bool) -> int:
    for skill in skills:
        if not (repo / skill / "SKILL.md").is_file():
            print(f"[错误] 源技能缺少 SKILL.md：{repo / skill}", file=sys.stderr)
            return 2
    try:
        data = load_manifest(root)
    except LinkToolError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    rec_by_rel = {r["path"]: r for r in data["links"]}
    ok_count = 0
    bad = 0
    for rel, link, skill_name in plan_targets(root, skills, SKILL_HOSTS):
        st = inspect_target(link, repo / skill_name, copy, rec_by_rel.get(rel))
        if st == "ok":
            ok_count += 1
            print(f"[OK] {rel}")
        else:
            bad += 1
            print(f"[缺失或异常] {rel}: {st}")
    print(f"检查汇总：{ok_count} 项就绪，{bad} 项缺失或异常（目标总数 {ok_count + bad}）。")
    return 0 if bad == 0 else 1


def do_unlink(root: Path) -> int:
    try:
        data = load_manifest(root)
    except LinkToolError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1
    remaining = []
    removed = 0
    root_resolved = root.resolve()
    for rec in sorted(data["links"], key=lambda r: r["path"]):
        rel = rec["path"]
        rel_path = Path(rel)
        link = root / rel_path
        try:
            in_root = norm_path(link.parent).startswith(norm_path(root_resolved) + os.sep) or norm_path(link) == norm_path(root_resolved)
        except OSError:
            in_root = False
        if not in_root or not rel_path.parts or ".." in rel_path.parts or rel_path.is_absolute():
            print(f"[保留] {rel} 路径越出基座根，拒绝处理", file=sys.stderr)
            remaining.append(rec)
            continue
        if not os.path.lexists(link):
            print(f"[已不存在] {rel}（从清单移除）")
            continue
        target = Path(rec.get("target", ""))
        mode = rec.get("mode")
        try:
            if mode in ("junction", "symlink"):
                matches = is_link_like(link) and norm_path(link) == norm_path(target)
            elif mode == "copy":
                matches = (not is_link_like(link)) and link.is_dir()
            else:
                matches = False
            if not matches:
                print(f"[保留] {rel} 当前状态与清单记录不一致，未删除，请人工确认", file=sys.stderr)
                remaining.append(rec)
                continue
            if mode == "copy":
                shutil.rmtree(link)
            elif link.is_symlink():
                link.unlink()
            else:
                # Windows 目录 junction：rmdir 只移除联接本身，不删目标内容
                link.rmdir()
            removed += 1
            print(f"[已卸载] {rel}")
        except OSError as exc:
            print(f"[卸载失败] {rel}: {exc}", file=sys.stderr)
            remaining.append(rec)
    data["links"] = remaining
    save_manifest(root, data)
    print(f"卸载汇总：移除 {removed} 项，保留 {len(remaining)} 项。")
    return 0 if not remaining else 1


def build_parser() -> argparse.ArgumentParser:
    default_repo = Path(__file__).resolve().parent.parent
    p = argparse.ArgumentParser(
        description="将 research-max 技能扁平挂载到基座工作区（.claude/skills 与 .agents/skills）。默认只操作本地文件，不联网。"
    )
    p.add_argument("--repo", type=Path, default=default_repo, help="research-max 仓库根目录（默认取本脚本所在仓库根）")
    p.add_argument("--root", type=Path, default=Path.cwd(), help="目标基座工作区根目录（默认当前工作目录）")
    p.add_argument("--skills", nargs="+", default=list(SKILLS), help=f"要挂载的技能名（默认全部 7 个：{', '.join(SKILLS)}）")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--copy", action="store_true", help="复制技能目录而不是创建链接")
    mode.add_argument("--check", action="store_true", help="只读检查挂载状态，不写任何文件")
    mode.add_argument("--unlink", action="store_true", help="卸载本工具清单记录的技能链接/副本（不动其他文件）")
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.root.expanduser().resolve()
    repo = args.repo.expanduser().resolve()

    for s in args.skills:
        if not SKILL_NAME_RE.match(s):
            print(f"[参数错误] 非法技能名：{s!r}", file=sys.stderr)
            return 2

    try:
        if args.unlink:
            return do_unlink(root)
        if args.check:
            return do_check(root, repo, list(dict.fromkeys(args.skills)), args.copy)
        return do_link(root, repo, list(dict.fromkeys(args.skills)), args.copy)
    except LinkToolError as exc:
        print(f"[错误] {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
