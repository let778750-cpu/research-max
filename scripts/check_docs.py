#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check_docs.py — 仓库文档、技能规范、链接与隐私边界的离线自动检查（CI 必过项）。

纯标准库即可运行（若环境装有 PyYAML 则优先用其解析 frontmatter），不联网、不调用模型。

检查项：
1. 七项技能目录存在、SKILL.md frontmatter 合法（name==目录名、原中文 description 前缀保留、长度 ≤1024、含 license、正文 ≤500 行）。
2. 技能隔离铁律：技能内 Markdown 链接（含图片与 HTML img）不越出本技能目录；跨技能纯文本提及不报错。
3. 技能内反引号引用的 references/ templates/ scripts/ 文件确实存在（忽略通配符与 <占位>）。
4. 全仓 Markdown 相对链接目标存在；本地 #anchor 与跨文件 #anchor 按 GitHub slugger 规则匹配（自动跳过代码块与行内代码）。
   模板文件（templates/ 目录内或 *.template.md，及 project-agents 模板）只查私有路径、不查占位目标链接，并打印跳过计数。
5. 私有绝对路径、私有仓库/目录名、个人用户目录、常见密钥格式扫描（覆盖 md/py/json/txt/svg/yml/yaml/cff/notice 等文本）。
6. .claude-plugin/plugin.json 与 marketplace.json 的 skills 列表完整覆盖七项技能且路径存在。
7. README.md 与 README.en.md 的相对链接目标、图片路径（含 <source srcset>）集合完全一致（保证中英同构）；
   extract_links 亦覆盖参考式链接定义与 <picture> srcset，所有 Markdown/HTML/参考式本地链接均检查目标与锚点。
8. base-template/ 不是第八个技能（无 SKILL.md），模板保留占位符未填真实项目数据。
9. 根 LICENSE（MIT）、NOTICE（CC BY-NC 4.0 例外）、LICENSES/、CITATION.cff 齐备；画廊 manifest 中所有文件 SHA-256 与副本一致。

退出码：0 全部通过；1 有检查未通过。
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

try:
    import yaml  # type: ignore
except Exception:
    yaml = None

REPO = Path(__file__).resolve().parents[1]

SKILLS = (
    "research-topic",
    "research-execution",
    "paper-writing",
    "figure-craft",
    "report-writing",
    "turn-report",
    "effort-guard",
)

ORIG_ZH_DESC = {
    "research-topic": "提出或评估新的科研主张、重构问题、查新、精读与证据综合。已有事实简答和纯编辑不触发。",
    "research-execution": "接续研究、组织跨模型讨论与交接、设计验证、做实验、分析数据或复现。只查既有结论时直接定位原始依据。",
    "paper-writing": "撰写、修订或核验论文、学位论文、开题正文，选刊与投稿修回。答辩演示用 report-writing。",
    "figure-craft": "制作或核查科研数据图、专用图、示意图与架构图。单纯讨论结果或解释概念无需制图。",
    "report-writing": "制作或修订非论文报告、正式工作记录、评审材料、答辩演示或讲稿。普通对话和任务状态更新不触发。",
    "turn-report": "交付正式研究结论、重要变更、复杂交接或失败复盘。进度查询与开放讨论直接答复。",
    "effort-guard": "有实际资源取舍、需保护早期探索、局部验证持续扩张却难改判断或同类失败反复发生时使用。日常修改免填成本表。",
}

SKIP_DIRS = {".git", ".pytest_tmp", "__pycache__", "node_modules", ".pytest_cache"}

# 私有路径片段：拼接构造，避免检查器源码本身触发扫描（因此检查器也扫描它自己）
DRIVE_PREFIX = r"(?:^|[\s\"'(=])"  # 避免误匹配 http://
DRIVE_PAT = re.compile(
    DRIVE_PREFIX + r"[A-Za-z]:" + r"[\\/]{1,2}" + r"(?:AI\+" + r"科研|" + r"Users" + r"[\\/]{1,2}24638)"
)
PRIVATE_KEYWORDS = [
    "硕士科研" + "成果及研究方向",
    "AI-academic" + "-research",
    "想法" + "构建",
    "顶会顶刊" + "投稿撤稿经验集合",
    "Evameta-infra" + "-1.0",
]
MAC_HOME_PAT = re.compile(r"/Users/[A-Za-z0-9_.-]+/")
SECRET_PATS = [
    re.compile(r"ghp_[A-Za-z0-9]{36}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{60,}"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
]

MD_LINK_RE = re.compile(r"!?\[[^\]\n]*\]\(([^)\n]+)\)")
HTML_IMG_RE = re.compile(r'<img\s+[^>]*?src\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
HTML_SRCSET_RE = re.compile(r'<source\s+[^>]*?srcset\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
HTML_A_HREF_RE = re.compile(r'<a\s+[^>]*?href\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)
REF_DEF_RE = re.compile(r"^\s{0,3}\[([^\]\n]+)\]:\s*(<[^>\n]+>|\S+)", re.MULTILINE)
REF_USE_ADJ_RE = re.compile(r"\]\[([^\]\n]*)\]")
REF_USE_COLLAPSED_RE = re.compile(r"!?\[([^\]\n]+)\]\[\]")
ANCHOR_TAG_RE = re.compile(r'<a\s+(?:id|name)\s*=\s*["\']([^"\']+)["\']', re.IGNORECASE)

TEXT_SUFFIXES = {
    ".md", ".py", ".json", ".txt", ".svg", ".yml", ".yaml", ".cff", ".mplstyle",
    ".html", ".css", ".mmd", ".toml",
}
TEXT_NAMES = {"LICENSE", "NOTICE", "LICENSES"}


class Checker:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.infos: list[str] = []
        self.passed: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def ok(self, msg: str) -> None:
        self.passed.append(msg)

    def section(self, name: str, fn) -> None:
        before = len(self.errors)
        fn()
        n_err = len(self.errors) - before
        status = "PASS" if n_err == 0 else f"FAIL ({n_err} 处问题)"
        print(f"[{status}] {name}")


def all_files(root: Path) -> list[Path]:
    out = []
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.relative_to(root).parts):
            continue
        if p.is_file():
            out.append(p)
    return sorted(out)


def parse_frontmatter(text: str, path: Path) -> tuple[dict, str]:
    if not text.startswith("---"):
        raise ValueError(f"{path}: 缺少 --- frontmatter 起始行")
    parts = text.split("---", 2)
    if len(parts) < 3:
        raise ValueError(f"{path}: frontmatter 未闭合")
    raw = parts[1]
    if yaml is not None:
        data = yaml.safe_load(raw)
        if not isinstance(data, dict):
            raise ValueError(f"{path}: frontmatter 非键值映射")
        return data, parts[2]
    data = {}
    for ln in raw.splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#") or ":" not in ln:
            continue
        k, v = ln.split(":", 1)
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        data[k.strip()] = v
    return data, parts[2]


def strip_code_blocks_and_spans(md: str) -> str:
    """去掉围栏代码块和不包含链接语法的行内代码，防止把示例字符串误判为真实链接。"""
    out_lines = []
    in_fence = False
    fence_marker = ""
    for line in md.splitlines():
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = "```" if stripped.startswith("```") else "~~~"
            if not in_fence:
                in_fence = True
                fence_marker = marker
                out_lines.append("")
                continue
            elif marker == fence_marker:
                in_fence = False
                fence_marker = ""
                out_lines.append("")
                continue
        if in_fence:
            out_lines.append("")
        else:
            out_lines.append(line)
    text = "\n".join(out_lines)

    def replace_inline(m: re.Match) -> str:
        # 只有紧跟在 [ 后的反引号段才是链接文本（如 [`README.md`](README.md)），其余反引号段一律按代码忽略
        prev_char = text[m.start() - 1] if m.start() > 0 else ""
        if prev_char == "[":
            return m.group(1)
        return " " * len(m.group(0))

    return re.sub(r"`([^`\n]+)`", replace_inline, text)


def extract_links(md: str) -> list[str]:
    clean = strip_code_blocks_and_spans(md)
    links = [m.group(1).strip() for m in MD_LINK_RE.finditer(clean)]
    links += [m.group(1).strip() for m in HTML_IMG_RE.finditer(clean)]
    links += [m.group(1).strip() for m in HTML_A_HREF_RE.finditer(clean)]
    # <picture><source srcset="..."> 深浅色图（srcset 支持逗号分隔候选，逐个检查）
    for m in HTML_SRCSET_RE.finditer(clean):
        for candidate in m.group(1).split(","):
            candidate = candidate.strip().split()[0] if candidate.strip() else ""
            if candidate:
                links.append(candidate)
    # 参考式链接：只解析文中真实定义过的标签（避免把代码下标 x[i] 误当引用）
    defs: dict[str, str] = {}
    for m in REF_DEF_RE.finditer(clean):
        key = m.group(1).strip().lower()
        raw_target = m.group(2).strip()
        if raw_target.startswith("<") and raw_target.endswith(">"):
            raw_target = raw_target[1:-1]
        defs.setdefault(key, raw_target)
    used_keys = [m.group(1).strip().lower() for m in REF_USE_ADJ_RE.finditer(clean)]
    used_keys += [m.group(1).strip().lower() for m in REF_USE_COLLAPSED_RE.finditer(clean)]
    for key in used_keys:
        if key in defs:
            links.append(defs[key])
    return links


def split_target(raw: str) -> tuple[str, str]:
    t = raw.strip()
    if t.startswith("<") and ">" in t:
        end = t.index(">")
        path, rest = t[1:end], t[end + 1:]
    else:
        # 分离可选的 title 部分 [x](a.md "标题")
        m = re.match(r'^([^\s]+)(?:\s+["\'].*["\'])?$', t)
        path, rest = (m.group(1), t[m.end(1):]) if m else (t, "")
    # 路径中的空格在部分 Markdown 里直接书写：若包含未转义空格且不以 # 开头，尝试整段作为路径（title 很少出现）
    if " " in path and not rest:
        pass
    if "#" in path:
        path, anchor = path.split("#", 1)
        return unquote(path), unquote(anchor)
    return unquote(path), ""


def github_slug(text: str, used: dict[str, int]) -> str:
    # 去 HTML 标签与常见 Markdown 强调符号
    t = re.sub(r"<[^>]+>", "", text)
    t = t.strip().strip("#").strip()
    t = t.replace("`", "").replace("*", "")
    t = t.lower()
    chars = []
    for ch in t:
        if ch.isalnum() or ch in ("-", "_", " "):
            chars.append(ch)
        # 其余标点（中英文括号、顿号、点号、冒号、斜杠、加号等）按 GitHub 规则移除
    slug = "".join(chars).replace(" ", "-")
    # 去除连续空格造成的连续 - 不合并（GitHub 保留每个空格对应一个 -）
    n = used.get(slug, 0)
    used[slug] = n + 1
    return slug if n == 0 else f"{slug}-{n}"


_ANCHOR_CACHE: dict[Path, set[str]] = {}


def file_anchors(md_path: Path) -> set[str]:
    key = md_path.resolve()
    if key in _ANCHOR_CACHE:
        return _ANCHOR_CACHE[key]
    text = md_path.read_text(encoding="utf-8", errors="replace")
    clean = strip_code_blocks_and_spans(text)
    used: dict[str, int] = {}
    anchors = set(ANCHOR_TAG_RE.findall(text))
    for ln in clean.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", ln)
        if m:
            anchors.add(github_slug(m.group(2), used))
    _ANCHOR_CACHE[key] = anchors
    return anchors


def is_skipped_link_check(md_path: Path) -> bool:
    rel = md_path.relative_to(REPO).as_posix()
    if md_path.name.endswith(".template.md"):
        return True
    if "/templates/" in f"/{rel}" or rel.startswith("templates/"):
        return True
    if rel in ("project-agents/AGENTS.md",):
        return True
    return False


def scan_private_strings(files: list[Path], c: Checker) -> None:
    hits = []
    scanned = 0
    for p in files:
        if p.suffix.lower() not in TEXT_SUFFIXES and p.name not in TEXT_NAMES:
            continue
        try:
            txt = p.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        rel = p.relative_to(REPO).as_posix()
        for i, line in enumerate(txt.splitlines(), 1):
            if DRIVE_PAT.search(line) or MAC_HOME_PAT.search(line):
                hits.append(f"{rel}:{i} 私有绝对路径: {line.strip()[:80]}")
            for kw in PRIVATE_KEYWORDS:
                if kw in line:
                    hits.append(f"{rel}:{i} 私有仓库/目录名「{kw}」")
            for sp in SECRET_PATS:
                if sp.search(line):
                    hits.append(f"{rel}:{i} 疑似密钥/私钥格式")
    if hits:
        for h in hits[:80]:
            c.err(h)
        if len(hits) > 80:
            c.err(f"另有 {len(hits) - 80} 处私有/密钥扫描命中未列出")
    else:
        c.ok(f"私有路径、私仓名与密钥扫描：{scanned} 个文本文件零命中（检查器自身亦被扫描）")


def check_frontmatter(c: Checker) -> None:
    for s in SKILLS:
        skill_dir = REPO / s
        sm = skill_dir / "SKILL.md"
        if not sm.is_file():
            c.err(f"缺少技能入口：{s}/SKILL.md")
            continue
        txt = sm.read_text(encoding="utf-8")
        try:
            fm, body = parse_frontmatter(txt, sm)
        except ValueError as e:
            c.err(str(e))
            continue
        if fm.get("name") != s:
            c.err(f"{s}/SKILL.md name={fm.get('name')!r} 与目录名不一致")
        desc = str(fm.get("description", ""))
        if not desc or len(desc) > 1024:
            c.err(f"{s}/SKILL.md description 为空或超 1024 字符（{len(desc)}）")
        if not desc.startswith(ORIG_ZH_DESC[s]):
            c.err(f"{s}/SKILL.md 未完整保留原中文 description 前缀")
        if "license" not in fm or not str(fm.get("license", "")).strip():
            c.err(f"{s}/SKILL.md 缺少 license 字段")
        body_lines = len(body.strip().splitlines())
        if body_lines > 500:
            c.err(f"{s}/SKILL.md 正文 {body_lines} 行超过 500 行建议上限")
    if not any(f"SKILL.md" in e for e in c.errors):
        c.ok("7 个 SKILL.md frontmatter、原中文描述前缀与正文行数检查通过")


def check_skill_links_and_refs(c: Checker) -> None:
    link_count, ref_count = 0, 0
    bad = 0
    for s in SKILLS:
        sdir = (REPO / s).resolve()
        if not sdir.is_dir():
            c.err(f"技能目录不存在：{s}")
            bad += 1
            continue
        for md in sorted(sdir.rglob("*.md")):
            raw = md.read_text(encoding="utf-8")
            rel = md.relative_to(REPO).as_posix()
            for link in extract_links(raw):
                path_part, anchor = split_target(link)
                if not path_part:
                    continue
                if path_part.startswith(("http://", "https://", "mailto:", "//", "data:")):
                    continue
                link_count += 1
                resolved = (md.parent / path_part).resolve()
                try:
                    resolved.relative_to(sdir)
                except ValueError:
                    c.err(f"{rel} 技能内链接越界/跨技能：{link}")
                    bad += 1
                    continue
                if not resolved.exists():
                    c.err(f"{rel} 技能内链接目标不存在：{link}")
                    bad += 1
            for token in re.findall(r"`([^`\n]+)`", raw):
                t = token.strip()
                if not re.match(r"^(references|templates|scripts|examples)/", t):
                    continue
                if any(ch in t for ch in "*{<>") or " " in t:
                    continue
                t_clean = t.rstrip("。，,）)")
                ref_count += 1
                # 维护约定第 2 条允许跨技能按名共享脚本（如 report-writing 用 paper-writing/scripts/...）
                if (sdir / t_clean).exists():
                    continue
                shared_in = [other for other in SKILLS if (REPO / other / t_clean).is_file()]
                if shared_in:
                    c.infos.append(f"{rel} 按名共享技能脚本 `{t}`（位于 {'、'.join(shared_in)}）")
                else:
                    c.err(f"{rel} 反引号引用的技能内文件不存在：`{t}`")
                    bad += 1
    if bad == 0:
        c.ok(f"技能隔离（不越界不跨技能链接）与反引号内部文件引用检查通过：{link_count} 个相对链接、{ref_count} 个内部路径引用")


def check_repo_markdown_links(c: Checker) -> None:
    md_files = [p for p in all_files(REPO) if p.suffix.lower() == ".md"]
    checked, skipped_files = 0, 0
    errors_before = len(c.errors)
    for md in md_files:
        raw = md.read_text(encoding="utf-8")
        rel = md.relative_to(REPO).as_posix()
        if is_skipped_link_check(md):
            skipped_files += 1
            continue
        for link in extract_links(raw):
            path_part, anchor = split_target(link)
            if path_part.startswith(("http://", "https://", "mailto:", "//", "data:", "tel:")):
                continue
            checked += 1
            target = md if not path_part else (md.parent / path_part).resolve()
            if not target.exists():
                c.err(f"{rel} 相对链接目标不存在：{link}")
                continue
            if anchor and target.is_file() and target.suffix.lower() == ".md":
                anchors = file_anchors(target)
                if anchor not in anchors:
                    # 尝试 GitHub slug 规范化一次（兼容手写锚点）
                    slug_try = github_slug(anchor.replace("-", " "), {})
                    if slug_try not in anchors:
                        c.err(f"{rel} 链接锚点未匹配：{link}（可用锚点示例：{sorted(anchors)[:6]}）")
    if len(c.errors) == errors_before:
        c.ok(f"全仓非模板 Markdown 链接与锚点检查通过：{len(md_files) - skipped_files} 个文档、{checked} 个本地链接（另 {skipped_files} 个模板文件仅查私有字符串）")


def check_plugin_manifests(c: Checker) -> None:
    pj_path = REPO / ".claude-plugin" / "plugin.json"
    mj_path = REPO / ".claude-plugin" / "marketplace.json"
    if not pj_path.is_file() or not mj_path.is_file():
        c.err("缺少 .claude-plugin/plugin.json 或 marketplace.json")
        return
    pj = json.loads(pj_path.read_text(encoding="utf-8"))
    mj = json.loads(mj_path.read_text(encoding="utf-8"))
    expected = {f"./{s}" for s in SKILLS}
    for label, skills_list in [("plugin.json", pj.get("skills")), ("marketplace.json.plugins[0]", (mj.get("plugins") or [{}])[0].get("skills"))]:
        if not isinstance(skills_list, list) or set(skills_list) != expected:
            c.err(f"{label} 的 skills 列表与七项技能不一致：{skills_list}")
    for rel in pj.get("skills", []):
        if not (REPO / rel / "SKILL.md").is_file():
            c.err(f"plugin.json 声明的技能路径无效：{rel}")
    if pj.get("version") != mj.get("metadata", {}).get("version"):
        c.err("plugin.json version 与 marketplace.json metadata.version 不一致")
    if not any("plugin.json" in e or "marketplace.json" in e or "skills 列表" in e for e in c.errors):
        c.ok("Claude Code plugin.json 与 marketplace.json 声明一致且覆盖全部 7 个技能")


def check_readme_parity(c: Checker) -> None:
    zh = REPO / "README.md"
    en = REPO / "README.en.md"
    if not zh.is_file():
        c.err("缺少 README.md")
        return
    if not en.is_file():
        c.err("缺少完整英文 README.en.md")
        return
    lang_switch_targets = {"README.md", "README.en.md"}

    def link_set(p: Path) -> set[str]:
        out = set()
        for l in extract_links(p.read_text(encoding="utf-8")):
            path_part = split_target(l)[0]
            if not path_part or path_part in lang_switch_targets:
                continue
            if path_part.startswith(("http://", "https://", "mailto:")):
                continue
            out.add(path_part)
        return out

    zh_links = link_set(zh)
    en_links = link_set(en)
    only_zh = sorted(zh_links - en_links)
    only_en = sorted(en_links - zh_links)
    if only_zh or only_en:
        if only_zh:
            c.err(f"README.md 独有而 README.en.md 缺少的相对链接/图片：{only_zh}")
        if only_en:
            c.err(f"README.en.md 独有而 README.md 缺少的相对链接/图片：{only_en}")
    else:
        c.ok(f"中英 README 相对链接与图片路径集合完全一致（共 {len(zh_links)} 个）")


def check_base_template_and_licenses(c: Checker) -> None:
    bt = REPO / "base-template"
    if (bt / "SKILL.md").exists():
        c.err("base-template 下不应存在 SKILL.md（它不是第八项技能）")
    for md in bt.rglob("*.template.md"):
        txt = md.read_text(encoding="utf-8")
        if not any(mark in txt for mark in ("<", "待填", "null", "占位")):
            c.err(f"模板文件缺少占位标记：{md.relative_to(REPO)}")
    required = ["LICENSE", "NOTICE", "LICENSES/CC-BY-NC-4.0.txt", "LICENSES/README.md", "CITATION.cff"]
    for r in required:
        if not (REPO / r).is_file():
            c.err(f"缺少许可/引用文件：{r}")
    if (REPO / "LICENSE").is_file():
        lic = (REPO / "LICENSE").read_text(encoding="utf-8")
        if "MIT License" not in lic or "CC BY-NC" in lic:
            c.err("根 LICENSE 应为纯 MIT 文本（例外声明放 NOTICE/LICENSES）")
    if (REPO / "NOTICE").is_file():
        notice = (REPO / "NOTICE").read_text(encoding="utf-8")
        for needle in ("CC BY-NC 4.0", "ai_tone_detect.py", "ai_tone_report.py"):
            if needle not in notice:
                c.err(f"NOTICE 缺少关键声明：{needle}")
    if not any("模板" in e or "LICENSE" in e or "NOTICE" in e for e in c.errors):
        c.ok("base-template 非第八技能与空白占位检查、MIT/NOTICE/LICENSES/CITATION 齐备性检查通过")


def check_gallery_manifests(c: Checker) -> None:
    gal = REPO / "docs" / "assets" / "gallery"
    manifests = sorted(gal.rglob("*.manifest.json")) if gal.is_dir() else []
    if not manifests:
        c.err("未找到画廊 manifest（docs/assets/gallery）")
        return
    n_files = 0
    for mf in manifests:
        data = json.loads(mf.read_text(encoding="utf-8"))
        for entry in data.get("files", []):
            fp = mf.parent / Path(entry["path"]).name
            if not fp.is_file():
                c.err(f"画廊清单引用的文件缺失：{fp.relative_to(REPO)}")
                continue
            n_files += 1
            digest = hashlib.sha256(fp.read_bytes()).hexdigest()
            if digest != entry["sha256"]:
                c.err(f"画廊文件 SHA-256 与 manifest 不符：{fp.relative_to(REPO)}")
    for asset in ("banner.svg", "pairing-architecture.svg", "demo-terminal.svg", "social-preview.png"):
        p = REPO / "docs" / "assets" / asset
        if not p.is_file() or p.stat().st_size == 0:
            c.err(f"缺少 README 视觉资产：docs/assets/{asset}")
    if not any("画廊" in e or "视觉资产" in e for e in c.errors):
        c.ok(f"画廊 {len(manifests)} 份 manifest 与 {n_files} 个文件 SHA-256 逐字节核验通过，主视觉资产齐备")


def main() -> int:
    c = Checker()
    files = all_files(REPO)
    c.section("私有路径 / 私仓名 / 密钥扫描", lambda: scan_private_strings(files, c))
    c.section("SKILL.md frontmatter 与描述完整性", lambda: check_frontmatter(c))
    c.section("技能隔离铁律与内部引用", lambda: check_skill_links_and_refs(c))
    c.section("仓库级 Markdown 链接与中文锚点", lambda: check_repo_markdown_links(c))
    c.section("插件清单一致性", lambda: check_plugin_manifests(c))
    c.section("中英 README 结构对等", lambda: check_readme_parity(c))
    c.section("base-template 与许可证文件", lambda: check_base_template_and_licenses(c))
    c.section("画廊 manifest 哈希与视觉资产", lambda: check_gallery_manifests(c))

    for m in c.passed:
        print("  ✓", m)
    if c.errors:
        print(f"\n共 {len(c.errors)} 处检查失败：")
        for e in c.errors:
            print("  ✗", e)
        return 1
    print("\n所有文档与规范检查通过。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
