#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_visuals.py — 离线生成 README 视觉资产（深浅主题 Banner、架构图、互审流程图、Before/After 实测对比卡、真实终端演示卡、社交预览图）。

- 所有 SVG 均为自包含矢量图（无外链图片、无外部字体下载），可直接通过 <img> 引用在 GitHub 展示。
- 终端演示卡的所有命令都在本机临时沙盒里真实执行并捕获输出（真实路径传给子进程，仅展示文本替换为 <scratch>）；
  完整未删减原始命令与输出保存在 docs/assets/demo-terminal-transcript.txt 供核对。
- social-preview.png 使用本机字体绘制 1280×640 PNG；GitHub 社交预览图需在仓库 Settings 手动上传（API 不支持）。

用法：
  python scripts/build_visuals.py
"""

from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

REPO = Path(__file__).resolve().parents[1]
ASSETS = REPO / "docs" / "assets"
DIAGRAMS = REPO / "docs" / "diagrams"

MONO_STACK = "'Cascadia Code','JetBrains Mono',Consolas,'Courier New',monospace"
SANS_STACK = "'Segoe UI','Helvetica Neue',Arial,'PingFang SC','Microsoft YaHei',sans-serif"
CJK_SANS_STACK = "'Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif"

# 排版 token 规则：空白单独成 token；连续拉丁字母/数字/常见符号视为一个不可拆词；其余（中文等）逐字成 token
TOKEN_RE = re.compile(r"\s+|[A-Za-z0-9_./\\<>:=#@~*%+-]+|\S")
NO_LINE_START_PUNCT = set("，。、；：？！）】》」』,.!?;:%")


# ---------------------------------------------------------------------------
# 真实离线命令捕获
# ---------------------------------------------------------------------------

def run_cmd(args: list[str], cwd: Path, stdin_text: str | None = None) -> tuple[int, str]:
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(
        [sys.executable, "-B", *args],
        cwd=cwd,
        env=env,
        input=stdin_text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (p.stdout or "").strip()
    if p.stderr and p.stderr.strip():
        keep = [ln for ln in p.stderr.splitlines() if "findfont:" not in ln and ln.strip()]
        if keep:
            out = (out + "\n" if out else "") + "\n".join(keep)
    return p.returncode, out


def _reply_sample_constants() -> dict[str, str]:
    test_py = REPO / "turn-report" / "scripts" / "test_reply_lint.py"
    ns: dict[str, str] = {}
    tree = ast.parse(test_py.read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("GOOD_SAMPLE", "HEDGED_SAMPLE") and isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
                ns[name] = node.value.value
    return ns


def capture_terminal_data(work: Path) -> dict:
    rel_infra = "research-execution/scripts/research_infra.py"
    rel_recipe = "figure-craft/templates/recipes/convergence.py"
    rel_figlint = "figure-craft/scripts/figure_lint.py"
    rel_reply = "turn-report/scripts/reply_lint.py"

    scratch = work / "scratch-run"
    dest = scratch / "demo-study"  # 真实路径传给子进程
    fig_dir = dest / "figures"
    pdf_real = fig_dir / "convergence.pdf"
    dest_disp = "<scratch>/demo-study"
    pdf_disp = f"{dest_disp}/figures/convergence.pdf"

    # 全部真实执行
    init_code, init_out = run_cmd([rel_infra, "init", "--dest", str(dest), "--name", "DemoStudy", "--task-format", "markdown"], cwd=REPO)
    check_code, check_out = run_cmd([rel_infra, "check", "--root", str(dest)], cwd=REPO)
    recipe_code, recipe_out = run_cmd([rel_recipe, "--profile", "ieee", "--width", "single", "--lang", "en", "--out", str(fig_dir), "--formats", "pdf"], cwd=REPO)
    lint_code, lint_out = run_cmd([rel_figlint, str(pdf_real), "--profile", "ieee", "--columns", "single"], cwd=REPO)
    samples = _reply_sample_constants()
    good_code, good_out = run_cmd([rel_reply, "--stdin", "--json"], cwd=REPO, stdin_text=samples["GOOD_SAMPLE"])
    hedged_code, hedged_out = run_cmd([rel_reply, "--stdin", "--json"], cwd=REPO, stdin_text=samples["HEDGED_SAMPLE"])

    def scrub(s: str) -> str:
        """替换真实临时路径与仓库路径的普通、正斜杠、JSON 双反斜杠三种写法。"""
        s_root, s_scr = str(REPO), str(scratch)
        for needle, repl in [
            (s_scr.replace("\\", "\\\\"), "<scratch>"),
            (s_scr.replace("\\", "/"), "<scratch>"),
            (s_scr, "<scratch>"),
            (s_root.replace("\\", "\\\\"), "<research-max>"),
            (s_root.replace("\\", "/"), "<research-max>"),
            (s_root, "<research-max>"),
        ]:
            s = s.replace(needle, repl)
        return s

    full_blocks = [
        (f"$ python {rel_infra} init --dest {dest_disp} --name DemoStudy --task-format markdown", init_code, scrub(init_out)),
        (f"$ python {rel_infra} check --root {dest_disp}", check_code, scrub(check_out)),
        (f"$ python {rel_recipe} --profile ieee --width single --lang en --out {dest_disp}/figures --formats pdf", recipe_code, scrub(recipe_out)),
        (f"$ python {rel_figlint} {pdf_disp} --profile ieee --columns single", lint_code, scrub(lint_out)),
        (f"$ python {rel_reply} --stdin --json   # stdin = GOOD_SAMPLE from test_reply_lint.py", good_code, scrub(good_out)),
        (f"$ python {rel_reply} --stdin --json   # stdin = HEDGED_SAMPLE from test_reply_lint.py", hedged_code, scrub(hedged_out)),
    ]
    transcript = [
        "research-max — Offline CLI demo transcript (real captured outputs; no network; no model calls)",
        "Placeholder note: <scratch> = a disposable temporary directory created and deleted for this run.",
        "Reproduce with PYTHONUTF8=1 (or python -X utf8) and Python 3.12+ (matplotlib, numpy, pymupdf installed).",
        "GOOD_SAMPLE and HEDGED_SAMPLE are the fixture strings defined in turn-report/scripts/test_reply_lint.py.",
        "",
    ]
    for cmd, code, out in full_blocks:
        transcript.append(cmd)
        transcript.append(f"[exit code: {code}]")
        transcript.append(out)
        transcript.append("")
    write_text = ASSETS / "demo-terminal-transcript.txt"
    write_text.parent.mkdir(parents=True, exist_ok=True)
    write_text.write_text("\n".join(transcript).rstrip() + "\n", encoding="utf-8", newline="\n")

    # 由真实返回的 JSON / 文本结构化整理为终端卡展示行（字段值原样取自 JSON，不编数字）
    init_j = json.loads(init_out)
    check_j = json.loads(check_out)
    good_j = json.loads(good_out)
    hedged_j = json.loads(hedged_out)
    recipe_lines = [ln.strip() for ln in scrub(recipe_out).splitlines() if ln.strip()]
    recipe_verdict = next((ln for ln in recipe_lines if "版面问题" in ln or "未通过" in ln or "失败" in ln), recipe_lines[0] if recipe_lines else "")
    lint_lines = [ln.strip() for ln in scrub(lint_out).splitlines() if ln.strip()]
    lint_summary = [ln for ln in lint_lines if ln.startswith("结论：") or ln.startswith("  [") or ln.startswith("[")]

    card_blocks = [
        {
            "cmds": [f"python {rel_infra} init --dest <scratch>/demo-study --name DemoStudy"],
            "exit": init_code,
            "lines": [
                ("info", f'task_source = "{init_j["task_source"]}"  (writes TASKS.md and PLAN.md skeleton)'),
                ("info", f'next: {init_j["next"]}'),
            ],
        },
        {
            "cmds": [f"python {rel_infra} check --root <scratch>/demo-study"],
            "exit": check_code,
            "lines": [
                ("pass" if check_j["ok"] else "fail", f'ok = {str(check_j["ok"]).lower()}  |  errors = {len(check_j["errors"])}  |  counts = {json.dumps(check_j["counts"])}  |  ready_tasks = {json.dumps(check_j["ready_tasks"])}'),
                ("warn", f'warning: {check_j["warnings"][0]}'),
            ],
        },
        {
            "cmds": [f"python {rel_recipe} --profile ieee --width single --lang en"],
            "exit": recipe_code,
            "lines": [("info", "output files: convergence.pdf, convergence.preview.png, convergence.gray.png (+manifest)")] if recipe_code == 0 else [("fail", recipe_verdict)],
            "extra_lines": [("info", f"recipe self-check: {recipe_verdict}  [recipe exit {recipe_code}]")],
        },
        {
            "cmds": [f"python {rel_figlint} <scratch>/demo-study/figures/convergence.pdf --profile ieee"],
            "exit": lint_code,
            "lines": [("pass" if lint_code == 0 else "fail", ln.lstrip("[] ").replace("最小字号：", "font: ") if not ln.startswith("结论：") else ln) for ln in (lint_summary or lint_lines[-2:])],
        },
        {
            "cmds": [f"python {rel_reply} --stdin --json   # evidence-anchored sample (GOOD_SAMPLE)"],
            "exit": good_code,
            "lines": [
                ("pass" if good_j["verdict"] == 0 else "fail", f'verdict = {good_j["verdict"]} ({good_j["verdict_text"]})  |  CJK chars = {good_j["stats"]["cjk"]}  |  evidence anchors = {good_j["stats"]["anchors"]} ({good_j["stats"]["density_per_kcjk"]}/kCJK)'),
            ] + [("pass", f'[{c["level"]}] {c["id"]} {c["name"]}: {c["message"][:38]}') for c in good_j["checks"][:2]],
        },
        {
            "cmds": [f"python {rel_reply} --stdin --json   # hedged boilerplate (HEDGED_SAMPLE)"],
            "exit": hedged_code,
            "lines": [
                ("fail", f'verdict = {hedged_j["verdict"]} ({hedged_j["verdict_text"]})  |  CJK chars = {hedged_j["stats"]["cjk"]}  |  evidence anchors = {hedged_j["stats"]["anchors"]}'),
            ] + [("fail", f'[fail] {c["id"]} {c["name"]}: {c["message"]}') for c in hedged_j["checks"] if c["level"] == "fail"],
        },
    ]
    # 统一给 recipe 块附加 layout_audit 行
    card_blocks[2]["lines"] = card_blocks[2]["extra_lines"] + card_blocks[2]["lines"]
    for b in card_blocks:
        b.pop("extra_lines", None)
    return {"blocks": card_blocks}


# ---------------------------------------------------------------------------
# 换行工具：英文单词/路径不中断、行首不出现闭合标点
# ---------------------------------------------------------------------------

def char_px(ch: str, ascii_px: float, cjk_px: float) -> float:
    return ascii_px if ord(ch) < 128 else cjk_px


def tok_width(tok: str, ascii_px: float, cjk_px: float) -> float:
    return sum(char_px(ch, ascii_px, cjk_px) for ch in tok)


def wrap_by_px(text: str, max_px: float, ascii_px: float, cjk_px: float) -> list[str]:
    toks = TOKEN_RE.findall(text)
    lines: list[str] = []
    cur = ""
    cur_w = 0.0

    def flush():
        nonlocal cur, cur_w
        if cur.strip():
            lines.append(cur.rstrip())
        cur, cur_w = "", 0.0

    for tok in toks:
        if tok.isspace():
            if cur and not cur.endswith(" "):
                cur += " "
                cur_w += ascii_px
            continue
        tw = tok_width(tok, ascii_px, cjk_px)
        # 极长 token（超出整行宽度）才允许内部硬拆
        if tw > max_px and len(tok) > 1:
            if cur.strip():
                flush()
            part, pw = "", 0.0
            for ch in tok:
                cw = char_px(ch, ascii_px, cjk_px)
                if part and pw + cw > max_px:
                    lines.append(part)
                    part, pw = "", 0.0
                part += ch
                pw += cw
            cur, cur_w = part, pw
            continue

        if not cur and tok in NO_LINE_START_PUNCT and lines:
            # 闭合标点并回上一行（略微超宽 1 个标点也优于行首悬挂）
            lines[-1] += tok
            continue
        if cur and cur_w + tw > max_px:
            # 如果当前 token 是闭合标点，直接附在当前行尾
            if tok in NO_LINE_START_PUNCT:
                cur += tok
                cur_w += tw
                continue
            flush()
            cur, cur_w = tok, tw
        else:
            cur += tok
            cur_w += tw
    flush()
    return lines


def svg_escape(t: str) -> str:
    return escape(t, {'"': "&quot;"})


def est_width(text: str, font_size: float, mono: bool = False) -> float:
    """保守估算文本像素宽（用于胶囊尺寸计算，偏大一点保证内边距充足）。"""
    if mono:
        return len(text) * font_size * 0.64
    return sum(font_size * (0.62 if ord(ch) < 128 else 1.04) for ch in text)


def wrap_safe(text: str, max_px: float, font_size: float) -> list[str]:
    """按偏保守字宽换行，保证换行后不超出容器宽度。"""
    return wrap_by_px(text, max_px, font_size * 0.6, font_size * 1.02)


def icon_svg(kind: str, cx: float, cy: float, color: str, scale: float = 1.0) -> str:
    """纯几何线性小图标（不依赖 emoji 字体，跨平台渲染一致），以 (cx, cy) 为中心。"""
    s = scale
    stroke = f'stroke="{color}" stroke-width="{1.8 * s:.2f}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "doc":
        return (
            f'<g {stroke}>'
            f'<rect x="{cx - 8*s:.1f}" y="{cy - 10*s:.1f}" width="{16*s:.1f}" height="{20*s:.1f}" rx="{2.5*s:.1f}"/>'
            f'<line x1="{cx - 4*s:.1f}" y1="{cy - 4*s:.1f}" x2="{cx + 4*s:.1f}" y2="{cy - 4*s:.1f}"/>'
            f'<line x1="{cx - 4*s:.1f}" y1="{cy:.1f}" x2="{cx + 4*s:.1f}" y2="{cy:.1f}"/>'
            f'<line x1="{cx - 4*s:.1f}" y1="{cy + 4*s:.1f}" x2="{cx + 2*s:.1f}" y2="{cy + 4*s:.1f}"/>'
            f'</g>'
        )
    if kind == "shield":
        return (
            f'<g {stroke}>'
            f'<path d="M {cx:.1f} {cy - 11*s:.1f} L {cx + 9*s:.1f} {cy - 7*s:.1f} V {cy + 1*s:.1f} C {cx + 9*s:.1f} {cy + 7*s:.1f}, {cx + 4*s:.1f} {cy + 10*s:.1f}, {cx:.1f} {cy + 11*s:.1f} C {cx - 4*s:.1f} {cy + 10*s:.1f}, {cx - 9*s:.1f} {cy + 7*s:.1f}, {cx - 9*s:.1f} {cy + 1*s:.1f} V {cy - 7*s:.1f} Z"/>'
            f'<path d="M {cx - 4*s:.1f} {cy} L {cx - 1*s:.1f} {cy + 3*s:.1f} L {cx + 4.5*s:.1f} {cy - 3*s:.1f}"/>'
            f'</g>'
        )
    if kind == "lock":
        return (
            f'<g {stroke}>'
            f'<rect x="{cx - 8*s:.1f}" y="{cy - 1*s:.1f}" width="{16*s:.1f}" height="{11*s:.1f}" rx="{2.5*s:.1f}"/>'
            f'<path d="M {cx - 5*s:.1f} {cy - 1*s:.1f} V {cy - 5*s:.1f} A {5*s:.1f} {5*s:.1f} 0 0 1 {cx + 5*s:.1f} {cy - 5*s:.1f} V {cy - 1*s:.1f}"/>'
            f'<circle cx="{cx:.1f}" cy="{cy + 4*s:.1f}" r="{1.3*s:.1f}" fill="{color}" stroke="none"/>'
            f'</g>'
        )
    if kind == "review":
        return (
            f'<g {stroke}>'
            f'<path d="M {cx - 10*s:.1f} {cy - 5*s:.1f} A {9*s:.1f} {9*s:.1f} 0 0 1 {cx + 8*s:.1f} {cy - 6*s:.1f}"/>'
            f'<polyline points="{cx + 4*s:.1f},{cy - 10*s:.1f} {cx + 8.5*s:.1f},{cy - 6*s:.1f} {cx + 4*s:.1f},{cy - 2*s:.1f}"/>'
            f'<path d="M {cx + 10*s:.1f} {cy + 5*s:.1f} A {9*s:.1f} {9*s:.1f} 0 0 1 {cx - 8*s:.1f} {cy + 6*s:.1f}"/>'
            f'<polyline points="{cx - 4*s:.1f},{cy + 10*s:.1f} {cx - 8.5*s:.1f},{cy + 6*s:.1f} {cx - 4*s:.1f},{cy + 2*s:.1f}"/>'
            f'</g>'
        )
    if kind == "check":
        return (
            f'<g {stroke}>'
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{10.5*s:.1f}"/>'
            f'<polyline points="{cx - 4.5*s:.1f},{cy:.1f} {cx - 1.2*s:.1f},{cy + 3.4*s:.1f} {cx + 4.8*s:.1f},{cy - 3.4*s:.1f}"/>'
            f'</g>'
        )
    if kind == "scale":
        return (
            f'<g {stroke}>'
            f'<line x1="{cx:.1f}" y1="{cy - 10*s:.1f}" x2="{cx:.1f}" y2="{cy + 9*s:.1f}"/>'
            f'<line x1="{cx - 10*s:.1f}" y1="{cy - 5*s:.1f}" x2="{cx + 10*s:.1f}" y2="{cy - 5*s:.1f}"/>'
            f'<line x1="{cx - 6*s:.1f}" y1="{cy + 9*s:.1f}" x2="{cx + 6*s:.1f}" y2="{cy + 9*s:.1f}"/>'
            f'<path d="M {cx - 13*s:.1f} {cy + 3*s:.1f} L {cx - 10*s:.1f} {cy - 5*s:.1f} L {cx - 7*s:.1f} {cy + 3*s:.1f} Z"/>'
            f'<path d="M {cx + 7*s:.1f} {cy + 3*s:.1f} L {cx + 10*s:.1f} {cy - 5*s:.1f} L {cx + 13*s:.1f} {cy + 3*s:.1f} Z"/>'
            f'</g>'
        )
    raise ValueError(f"unknown icon kind: {kind}")


# ---------------------------------------------------------------------------
# 1) Banner（1280×300）
# ---------------------------------------------------------------------------

def build_banner() -> tuple[Path, Path]:
    out_light = ASSETS / "banner.svg"
    out_dark = ASSETS / "banner-dark.svg"
    out_light.parent.mkdir(parents=True, exist_ok=True)

    flow_cards = [
        ("doc", "文献全文核验", "fulltext.md · 物理页锚点", "D8", "#2563EB", "#EFF6FF"),
        ("shield", "协议冻结与关卡", "先冻结指标 · 保留负结果", "G0–G9", "#4F46E5", "#EEF2FF"),
        ("lock", "封存后匿名互审", "首答互不可见 · 哈希封存", "SHA-256", "#0891B2", "#ECFEFF"),
        ("scale", "证据锚定交付", "机械通过 ≠ 科学验收", "accepted:false", "#059669", "#ECFDF5"),
    ]

    def render(theme: str) -> str:
        dark = theme == "dark"
        bg1, bg2 = ("#0B1220", "#14264A") if dark else ("#F8FAFC", "#EDF4FF")
        border = "#233554" if dark else "#DCE7F7"
        title_fg = "#F8FAFC" if dark else "#0F172A"
        sub_fg = "#CBD5E1" if dark else "#334155"
        en_fg = "#7DD3FC" if dark else "#1D4ED8"
        card_fill = "#111E38" if dark else "#FFFFFF"
        card_stroke = "#263B63" if dark else "#E2E8F0"
        pill_bg = "#16294A" if dark else "#FFFFFF"
        pill_fg = "#BAE6FD" if dark else "#1E40AF"
        pill_stroke = "#2B4C7E" if dark else "#BFDBFE"
        chip_fg_default = "#38BDF8" if dark else "#2563EB"
        spine_color = "#38BDF8" if dark else "#3B82F6"
        mono_muted = "#94A3B8" if dark else "#64748B"

        rx, rw, rh = 868, 348, 52
        ys = [40, 108, 176, 244]
        fc_svg = [
            '<defs><linearGradient id="spine" x1="0" y1="0" x2="0" y2="1">'
            '<stop offset="0%" stop-color="#3B82F6"/><stop offset="100%" stop-color="#10B981"/>'
            '</linearGradient></defs>',
            f'<line x1="{rx-28}" y1="{ys[0]+26}" x2="{rx-28}" y2="{ys[-1]+26}" stroke="{spine_color}" stroke-width="2.5" stroke-linecap="round"/>',
        ]
        for (kind, title, sub, tag, accent, soft), y in zip(flow_cards, ys):
            bright = {"#2563EB": "#60A5FA", "#4F46E5": "#A5B4FC", "#0891B2": "#22D3EE", "#059669": "#34D399"}[accent]
            chip_fg = bright if dark else accent
            chip_bg = "#132847" if dark else soft
            tw = est_width(title, 15.5)
            sw = est_width(sub, 11.5)
            cw = est_width(tag, 11, mono=True) + 18
            chip_x = rx + rw - 14 - cw
            assert rx + 62 + max(tw, sw) + 10 <= chip_x, f"banner card text overlaps tag: {title} / {tag}"
            fc_svg.append(f'<rect x="{rx}" y="{y}" width="{rw}" height="{rh}" rx="12" fill="{card_fill}" stroke="{card_stroke}" stroke-width="1.2"/>')
            fc_svg.append(f'<circle cx="{rx-28}" cy="{y+26}" r="5" fill="{bright if dark else accent}" stroke="{card_fill}" stroke-width="2"/>')
            fc_svg.append(f'<rect x="{rx+14}" y="{y+9}" width="34" height="34" rx="9" fill="{chip_bg}"/>')
            fc_svg.append(icon_svg(kind, rx + 31, y + 26, chip_fg, scale=0.86))
            fc_svg.append(f'<text x="{rx+62}" y="{y+23}" font-family="{CJK_SANS_STACK}" font-size="15.5" font-weight="700" fill="{title_fg}">{svg_escape(title)}</text>')
            fc_svg.append(f'<text x="{rx+62}" y="{y+41}" font-family="{CJK_SANS_STACK}" font-size="11.5" fill="{mono_muted}">{svg_escape(sub)}</text>')
            fc_svg.append(f'<rect x="{chip_x:.1f}" y="{y+16}" width="{cw:.1f}" height="21" rx="10.5" fill="{chip_bg}"/>')
            fc_svg.append(f'<text x="{chip_x + cw/2:.1f}" y="{y+30.5}" text-anchor="middle" font-family="{MONO_STACK}" font-size="11" font-weight="700" fill="{chip_fg}">{svg_escape(tag)}</text>')

        pills = ["7 项自包含技能", "离线机械自检 · 0 API", "D8 全文缺件暂停", "基座工作区模板"]
        px = 64
        pill_svg = []
        for label in pills:
            w = est_width(label, 14) + 28
            pill_svg.append(f'<rect x="{px:.1f}" y="268" width="{w:.1f}" height="36" rx="18" fill="{pill_bg}" stroke="{pill_stroke}" stroke-width="1.2"/>')
            pill_svg.append(f'<text x="{px + w/2:.1f}" y="291" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="14" font-weight="600" fill="{pill_fg}">{svg_escape(label)}</text>')
            px += w + 12
        assert px - 12 <= rx - 24, f"banner pills overflow into right column: {px}"

        return f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="336" viewBox="0 0 1280 336" role="img" aria-label="research-max: Evidence-first Agent Skills for Scientific Research">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg1}"/>
      <stop offset="100%" stop-color="{bg2}"/>
    </linearGradient>
    <linearGradient id="accent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2563EB"/>
      <stop offset="60%" stop-color="#06B6D4"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
    <pattern id="grid" width="28" height="28" patternUnits="userSpaceOnUse">
      <path d="M 28 0 L 0 0 0 28" fill="none" stroke="{'#60A5FA' if dark else '#2563EB'}" stroke-opacity="{'0.07' if dark else '0.06'}" stroke-width="1"/>
    </pattern>
  </defs>
  <rect x="0.75" y="0.75" width="1278.5" height="334.5" rx="19" fill="url(#bg)" stroke="{border}" stroke-width="1.5"/>
  <rect x="1" y="1" width="1278" height="334" rx="19" fill="url(#grid)"/>
  <rect x="0.75" y="0.75" width="1278.5" height="5" rx="2.5" fill="url(#accent)"/>
  <rect x="64" y="40" width="38" height="38" rx="10" fill="url(#accent)"/>
  <g transform="translate(83,59)" stroke="#FFFFFF" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <polyline points="-8,-2 -3,3 8,-7"/>
    <line x1="-8" y1="9" x2="6" y2="9" opacity="0.85"/>
  </g>
  <text x="114" y="65" font-family="{MONO_STACK}" font-size="13" font-weight="600" fill="{chip_fg_default}" letter-spacing="1.6">AGENT SKILLS SPEC · PYTHON 3.12+ · OFFLINE CHECKS</text>
  <text x="62" y="150" font-family="{SANS_STACK}" font-size="68" font-weight="800" fill="{title_fg}" letter-spacing="-1.8">research-max</text>
  <text x="64" y="196" font-family="{SANS_STACK}" font-size="25" font-weight="600" fill="{en_fg}">Evidence-first Agent Skills for Scientific Research</text>
  <text x="64" y="236" font-family="{CJK_SANS_STACK}" font-size="21" font-weight="500" fill="{sub_fg}">证据优先科研技能库 · 薄入口按需加载 · 先独立成案再匿名互审</text>
  {''.join(pill_svg)}
  {''.join(fc_svg)}
</svg>
"""

    out_light.write_text(render("light"), encoding="utf-8", newline="\n")
    out_dark.write_text(render("dark"), encoding="utf-8", newline="\n")
    return out_light, out_dark


def build_architecture() -> tuple[Path, Path]:
    out = ASSETS / "pairing-architecture.svg"
    DIAGRAMS.mkdir(parents=True, exist_ok=True)
    mmd = DIAGRAMS / "pairing-architecture.mmd"
    mmd_src = """flowchart TB
  U[研究者：最终判断与授权来源] --> B3
  subgraph B2[层 2 · 挂载与客户端入口]
    L2A[.claude/skills 单技能扁平挂载]
    L2B[.agents/skills 单技能扁平挂载]
    L2C[AGENTS.md 与 CLAUDE.md GEMINI.md]
  end
  subgraph B1[层 1 · 方法库 research-max]
    S[七项自包含技能：薄入口按需读 references]
    T[离线机械检查：不联网不调模型]
    I[可选 integrations：跨端桥接与匿名互审]
  end
  subgraph B3[层 3 · 领域基座工作区 私有]
    R[薄常驻 AGENTS.md 与根 README 目录地图]
    P[按问题分项目 PLAN.md 与 TASKS.md 分离]
    D[可选领域确定性框架：LLM 提案 程序事务提交]
  end
  subgraph B4[层 4 · 外部支撑层 可选独立]
    F[中央文献库：stable_id 版本归并 页锚点]
    M[三层记忆分离：原文 PLAN TASKS 洞见游标]
    E[投稿经验库：按问题查反例 三级分级]
  end
  L2A --> S
  L2B --> S
  L2C --> R
  R --> P
  F -->|中性供件 剥离批注与阅读状态| I
  M -.->|受邀路与盲审禁读禁写| I
  E -->|按需查反例| P
  I --> P
"""
    mmd.write_text(mmd_src, encoding="utf-8", newline="\n")

    parts = [
        '<rect x="8" y="8" width="1264" height="924" rx="20" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="1.5"/>',
        f'<text x="46" y="56" font-family="{CJK_SANS_STACK}" font-size="26" font-weight="800" fill="#0F172A">research-max × 领域基座：四层搭配架构</text>',
        f'<text x="46" y="86" font-family="{CJK_SANS_STACK}" font-size="15" fill="#475569">方法库管做事规程与机械检查 · 基座管私有材料、状态与授权边界 · 外部支撑按需接入</text>',
        '<rect x="1008" y="32" width="232" height="50" rx="25" fill="#0F172A"/>',
        f'<text x="1124" y="63" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="16" font-weight="600" fill="#F8FAFC">研究者：最终判断与授权</text>',
    ]

    layers = [
        ("层 4", "外部支撑层", "各自独立 · 可选", "#0F766E", "#CCFBF1", [
            ("中央文献库", "stable_id 与版本归并 · source.pdf · 带页锚点 fulltext.md", "不泄笔记/阅读状态：只给受邀路中性供件"),
            ("三层研究记忆（可选）", "原文只读归档 / 项目 PLAN+TASKS / 洞见游标库", "受邀路、盲审与被测系统：禁读禁写 Vault"),
            ("投稿经验库（可选）", "按当前决策问题查反例 · 区分决定状态与同源稿", "三级证据分级；不解除 D8、不进被测系统"),
        ]),
        ("层 3", "领域基座工作区", "你的私有仓库", "#1D4ED8", "#DBEAFE", [
            ("薄常驻 AGENTS + README 地图", "复用 project-agents 薄规范 · README 登记目录与授权", "先辨角色：主持 / 受邀 / 评议 / 被测权限各异"),
            ("按问题组织的项目目录", "README 问题入口 · PLAN 设计 · TASKS 唯一进度", "过程记录与隔离讨论留存回执、哈希与互审"),
            ("领域确定性框架（可选）", "LLM 建模提案与诊断 → 确定性验证 → 事务提交", "LLM 无直接状态写权限；自检 ≠ 科学结论"),
        ]),
        ("层 2", "技能挂载与入口", "一次配置 · 扁平", "#6D28D9", "#EDE9FE", [
            (".claude/skills", "7 个技能目录分别 junction 或 symlink 挂载", "Win junction 免管理员；link_skills.py 幂等"),
            (".agents/skills", "面向 Codex / Kimi / Cursor 等 .agents 宿主", "冲突整批不覆盖；支持 --check 与 --unlink"),
            ("CLAUDE.md · GEMINI.md", "CLAUDE.md 首行 @../AGENTS.md 引入同一根规范", "各客户端共用同一套 D8 与授权底线"),
        ]),
        ("层 1", "方法库", "research-max", "#B45309", "#FEF3C7", [
            ("7 项自包含技能", "选题核验 · 执行关卡 · 论文写作 · 科研绘图", "报告 · 结论交付 · 投入止损（入口 13–29 行）"),
            ("离线机械检查", "research_infra · writing_lint · figure_lint 等", "本地离线运行、不调模型（0 API 费用）"),
            ("可选 integrations", "offline_study.py 零成本离线演练独立与互审", "默认模拟不耗额度；真实 --live 须当轮授权"),
        ]),
    ]

    h = 188
    for idx, (tag, title, sub, accent, fill, cards) in enumerate(layers):
        y0 = 108 + idx * 204
        parts.append(f'<rect x="32" y="{y0}" width="1216" height="{h}" rx="14" fill="#FFFFFF" stroke="{accent}" stroke-opacity="0.35" stroke-width="1.5"/>')
        parts.append(f'<rect x="32" y="{y0}" width="172" height="{h}" rx="14" fill="{fill}"/>')
        parts.append(f'<rect x="190" y="{y0}" width="14" height="{h}" fill="{fill}"/>')
        parts.append(f'<rect x="32" y="{y0}" width="6" height="{h}" rx="3" fill="{accent}"/>')
        parts.append(f'<text x="52" y="{y0+48}" font-family="{SANS_STACK}" font-size="25" font-weight="800" fill="{accent}">{svg_escape(tag)}</text>')
        parts.append(f'<text x="52" y="{y0+86}" font-family="{CJK_SANS_STACK}" font-size="17" font-weight="700" fill="#0F172A">{svg_escape(title)}</text>')
        parts.append(f'<text x="52" y="{y0+112}" font-family="{CJK_SANS_STACK}" font-size="14" fill="#334155">{svg_escape(sub)}</text>')

        cx0, cw, gap = 220, 330, 22
        for i, (ct, cl1, cl2) in enumerate(cards):
            x = cx0 + i * (cw + gap)
            parts.append(f'<rect x="{x}" y="{y0+14}" width="{cw}" height="{h-28}" rx="10" fill="{fill}" fill-opacity="0.45" stroke="{accent}" stroke-opacity="0.25"/>')
            t_wrap = wrap_by_px(ct, cw - 24, 7.6, 14.8)
            assert len(t_wrap) <= 2, f"卡片标题超 2 行：{ct}"
            ty = y0 + 42
            for tl in t_wrap:
                parts.append(f'<text x="{x+14}" y="{ty}" font-family="{CJK_SANS_STACK}" font-size="14.8" font-weight="700" fill="{accent}">{svg_escape(tl)}</text>')
                ty += 20
            body_y = ty + 12
            for txt, is_note in ((cl1, False), (cl2, True)):
                wrapped = wrap_by_px(txt, cw - 26, 6.5, 12.4)
                for wl in wrapped[:2]:
                    color = "#991B1B" if is_note else "#334155"
                    parts.append(f'<text x="{x+14}" y="{body_y}" font-family="{CJK_SANS_STACK}" font-size="12.4" fill="{color}">{svg_escape(wl)}</text>')
                    body_y += 17
                body_y += 6

    for ya, yb in [(296, 312), (500, 516), (704, 720)]:
        parts.append(f'<line x1="640" y1="{ya}" x2="640" y2="{yb-2}" stroke="#64748B" stroke-width="2"/>')
        parts.append(f'<polygon points="636,{yb-7} 644,{yb-7} 640,{yb}" fill="#64748B"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="940" viewBox="0 0 1280 940" role="img" aria-label="research-max and domain base four-layer pairing architecture">
  {chr(10).join(parts)}
</svg>
"""
    out.write_text(svg, encoding="utf-8", newline="\n")
    return out, mmd


# ---------------------------------------------------------------------------
# 3) 真实终端演示卡（1280×960，6 个独立真实命令块）
# ---------------------------------------------------------------------------

def build_terminal_card(captures: dict) -> Path:
    out = ASSETS / "demo-terminal.svg"
    W = 1280
    body = [
        f'<rect x="1" y="1" width="{W-2}" height="__HEIGHT_MINUS_2__" rx="16" fill="#0B1220" stroke="#334155" stroke-width="2"/>',
        f'<rect x="1" y="1" width="{W-2}" height="52" rx="16" fill="#1E293B"/>',
        '<rect x="1" y="36" width="1278" height="18" fill="#1E293B"/>',
        '<circle cx="30" cy="27" r="7" fill="#FB7185"/><circle cx="52" cy="27" r="7" fill="#FBBF24"/><circle cx="74" cy="27" r="7" fill="#34D399"/>',
        f'<text x="640" y="33" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" fill="#CBD5E1">research-max — offline checks (PYTHONUTF8=1 · no network · no model calls)</text>',
    ]

    y = 88
    color_map = {"info": "#CBD5E1", "pass": "#4ADE80", "fail": "#FCA5A5", "warn": "#FBBF24"}
    for blk in captures["blocks"]:
        # 每个命令块独立 cmd 行与右侧 exit 徽标
        for c_idx, cmd in enumerate(blk["cmds"]):
            wrapped_cmd = wrap_by_px(cmd, W - 250, 8.1, 13.5)
            body.append(f'<text x="30" y="{y}" font-family="{MONO_STACK}" font-size="14" font-weight="700" fill="#38BDF8" xml:space="preserve">$ {svg_escape(wrapped_cmd[0])}</text>')
            for extra in wrapped_cmd[1:]:
                y += 20
                body.append(f'<text x="44" y="{y}" font-family="{MONO_STACK}" font-size="14" font-weight="700" fill="#38BDF8" xml:space="preserve">{svg_escape(extra)}</text>')
        ec = blk["exit"]
        badge_fill = "#14532D" if ec == 0 else "#7F1D1D"
        badge_fg = "#86EFAC" if ec == 0 else "#FECACA"
        bw = 72
        body.append(f'<rect x="{W-30-bw}" y="{y-17}" width="{bw}" height="23" rx="11" fill="{badge_fill}"/>')
        body.append(f'<text x="{W-30-bw/2}" y="{y}" text-anchor="middle" font-family="{MONO_STACK}" font-size="12.5" font-weight="700" fill="{badge_fg}">exit {ec}</text>')
        y += 24

        for level, line in blk["lines"]:
            wrapped = wrap_by_px(line, W - 96, 7.7, 13.0)
            for idx, wl in enumerate(wrapped[:2]):
                body.append(f'<text x="44" y="{y}" font-family="{MONO_STACK}" font-size="13" fill="{color_map[level]}" xml:space="preserve">{"↳ " if idx == 0 else "  "}{svg_escape(wl)}</text>')
                y += 19
        y += 16

    H = int(y + 62)
    footer_y = H - 30
    body.append(f'<line x1="30" y1="{footer_y-26}" x2="{W-30}" y2="{footer_y-26}" stroke="#1E293B" stroke-width="1.5"/>')
    body.append(f'<text x="30" y="{footer_y}" font-family="{CJK_SANS_STACK}" font-size="13.5" fill="#94A3B8">真实离线捕获 · 完整未删减命令与输出见 docs/assets/demo-terminal-transcript.txt · 原则：机械检查通过 ≠ 科学验收</text>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Real offline CLI check outputs for research-max">
  {chr(10).join(body)}
</svg>
""".replace("__HEIGHT_MINUS_2__", str(H - 2))
    out.write_text(svg, encoding="utf-8", newline="\n")
    return out


# ---------------------------------------------------------------------------
# 4) 社交预览图（1280×640 PNG，四边内容留白 ≥80px，文件 <1MB）
# ---------------------------------------------------------------------------

def build_peer_review_flow() -> Path:
    out = ASSETS / "peer-review-flow.svg"
    stages = [
        (1, "doc", "中性供件", "同一批获准原件", "剥离笔记与批注", "D8 缺件暂停", "#2563EB", "#EFF6FF", "INPUT"),
        (2, "lock", "独立作答封存", "各自独立成案", "首答互不可见", "SHA-256 绑定", "#4F46E5", "#EEF2FF", "SEAL"),
        (3, "review", "匿名原文互审", "交换完整匿名报告", "按场次多轮答辩", "匿名编号一致", "#7C3AED", "#F5F3FF", "REVIEW"),
        (4, "check", "核对与补件", "逐段收件码校验", "补件缺口可追踪", "保留失败记录", "#0891B2", "#ECFEFF", "VERIFY"),
        (5, "scale", "归档与裁定", "归档包逐项复算", "integrity: ok", "accepted: false", "#059669", "#ECFDF5", "ARCHIVE"),
    ]
    w, gap, y0, h = 210, 33, 132, 248
    x0 = (1280 - (5 * w + 4 * gap)) / 2
    parts = [
        '<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 1 L 9 5 L 0 9 z" fill="#94A3B8"/></marker></defs>',
        '<rect x="1" y="1" width="1278" height="558" rx="20" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="2"/>',
        f'<text x="48" y="44" font-family="{MONO_STACK}" font-size="12.5" font-weight="700" fill="#2563EB" letter-spacing="1.6">MULTI-MODEL PEER REVIEW · SEALED CUSTODY PIPELINE</text>',
        f'<text x="48" y="84" font-family="{CJK_SANS_STACK}" font-size="28" font-weight="800" fill="#0F172A">先独立成案封存，再交换完整匿名原文互审</text>',
        f'<text x="48" y="112" font-family="{SANS_STACK}" font-size="14.5" fill="#64748B">Independent drafts sealed before review; custody guarantees process integrity — never scientific acceptance.</text>',
    ]
    for i, (num, icon, title, s1, s2, tag, color, soft, en_tag) in enumerate(stages):
        x = x0 + i * (w + gap)
        cx = x + w / 2
        parts.append(f'<rect x="{x:.1f}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="1.4"/>')
        parts.append(f'<rect x="{x:.1f}" y="{y0}" width="{w}" height="5" rx="2.5" fill="{color}"/>')
        parts.append(f'<circle cx="{x+28:.1f}" cy="{y0+31}" r="14" fill="{color}"/>')
        parts.append(f'<text x="{x+28:.1f}" y="{y0+36}" text-anchor="middle" font-family="{MONO_STACK}" font-size="14" font-weight="700" fill="#FFFFFF">{num}</text>')
        parts.append(f'<text x="{x+w-16:.1f}" y="{y0+35}" text-anchor="end" font-family="{MONO_STACK}" font-size="10.5" font-weight="600" fill="#94A3B8" letter-spacing="1">{en_tag}</text>')
        parts.append(f'<circle cx="{cx:.1f}" cy="{y0+88}" r="26" fill="{soft}"/>')
        parts.append(icon_svg(icon, cx, y0 + 88, color, scale=1.12))
        parts.append(f'<text x="{cx:.1f}" y="{y0+148}" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="18" font-weight="700" fill="#0F172A">{svg_escape(title)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{y0+178}" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="13" fill="#475569">{svg_escape(s1)}</text>')
        parts.append(f'<text x="{cx:.1f}" y="{y0+199}" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="13" fill="#475569">{svg_escape(s2)}</text>')
        pw = min(w - 20, max(104, est_width(tag, 12) + 26))
        tag_fg = "#DC2626" if tag == "accepted: false" else color
        tag_bg = "#FEF2F2" if tag == "accepted: false" else soft
        parts.append(f'<rect x="{cx - pw/2:.1f}" y="{y0+213}" width="{pw:.1f}" height="24" rx="12" fill="{tag_bg}"/>')
        parts.append(f'<text x="{cx:.1f}" y="{y0+229}" text-anchor="middle" font-family="{MONO_STACK if tag.isascii() else CJK_SANS_STACK}" font-size="12" font-weight="700" fill="{tag_fg}">{svg_escape(tag)}</text>')
        if i < 4:
            ax1, ax2 = x + w + 6, x + w + gap - 8
            parts.append(f'<line x1="{ax1:.1f}" y1="{y0+118}" x2="{ax2:.1f}" y2="{y0+118}" stroke="#94A3B8" stroke-width="2" marker-end="url(#arr)"/>')

    by, bh = 404, 118
    parts.append(f'<rect x="48" y="{by}" width="574" height="{bh}" rx="14" fill="#ECFDF5" stroke="#A7F3D0" stroke-width="1.5"/>')
    parts.append(f'<circle cx="88" cy="{by+36}" r="20" fill="#D1FAE5"/>')
    parts.append(icon_svg("check", 88, by + 36, "#059669", scale=1.05))
    parts.append(f'<text x="120" y="{by+42}" font-family="{CJK_SANS_STACK}" font-size="17" font-weight="700" fill="#065F46">保管程序负责核对（可离线机械验证）</text>')
    parts.append(f'<text x="70" y="{by+78}" font-family="{CJK_SANS_STACK}" font-size="13.5" fill="#065F46">材料版本与 SHA-256 绑定 · 逐段收件码 · 互审轮次核对</text>')
    parts.append(f'<text x="70" y="{by+100}" font-family="{CJK_SANS_STACK}" font-size="13.5" fill="#065F46">末项定位与哈希复算 · 完整匿名原件核对 · 保留失败尝试</text>')

    parts.append(f'<rect x="658" y="{by}" width="574" height="{bh}" rx="14" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.5"/>')
    parts.append(f'<circle cx="698" cy="{by+36}" r="20" fill="#FEF3C7"/>')
    parts.append(icon_svg("scale", 698, by + 36, "#B45309", scale=1.0))
    parts.append(f'<text x="730" y="{by+42}" font-family="{CJK_SANS_STACK}" font-size="17" font-weight="700" fill="#92400E">永远留给研究者判断（程序不越权）</text>')
    parts.append(f'<text x="680" y="{by+78}" font-family="{CJK_SANS_STACK}" font-size="13.5" fill="#92400E">不替你判断实验设计是否合理、因果是否成立、创新是否足够</text>')
    parts.append(f'<text x="680" y="{by+100}" font-family="{CJK_SANS_STACK}" font-size="13.5" font-weight="600" fill="#92400E">归档核验全绿也照样返回 accepted: false — 接不接受由人决定</text>')

    out.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="560" viewBox="0 0 1280 560" role="img" aria-label="Multi-model anonymous peer review flow and authority boundaries">\n' + "\n".join(parts) + "\n</svg>\n", encoding="utf-8", newline="\n")
    return out


def build_before_after_reply() -> Path:
    out = ASSETS / "before-after-reply.svg"
    samples = _reply_sample_constants()
    rel_reply = "turn-report/scripts/reply_lint.py"
    g_code, g_out = run_cmd([rel_reply, "--stdin", "--json"], REPO, stdin_text=samples["GOOD_SAMPLE"])
    h_code, h_out = run_cmd([rel_reply, "--stdin", "--json"], REPO, stdin_text=samples["HEDGED_SAMPLE"])
    g = json.loads(g_out)
    hd = json.loads(h_out)
    assert g_code == 0 and h_code == 2, f"expected fixture exit codes 0 and 2, got {g_code} and {h_code}"

    def by_id(j: dict, cid: str) -> dict:
        return next(c for c in j["checks"] if c["id"] == cid)

    h_tr2, h_tr4 = by_id(hd, "TR2"), by_id(hd, "TR4")
    h_tmpl_m = re.search(r"模板化表达\s*(\d+)\s*种", h_tr4["message"])
    h_tmpl_count = int(h_tmpl_m.group(1)) if h_tmpl_m else len(h_tr4["hits"])
    g_tr2, g_tr5 = by_id(g, "TR2"), by_id(g, "TR5")

    def excerpt(sample: str) -> list[str]:
        clean = sample.replace("**", "").replace("`", "")
        raw_lines = [ln.strip() for ln in clean.splitlines() if ln.strip()]
        out_lines: list[str] = []
        for raw in raw_lines[:2]:
            para = raw.lstrip("- ").strip()
            out_lines.extend(wrap_safe(para, 508, 13))
        return out_lines[:5]

    panels = [
        {
            "x": 40, "bg": "#FEF2F2", "border": "#FECACA", "pill_bg": "#DC2626",
            "title": "BEFORE · 套话与免责堆砌", "exit_label": f"exit code: {h_code}",
            "sample_label": "真实测试样本 HEDGED_SAMPLE 摘录",
            "lines": excerpt(samples["HEDGED_SAMPLE"]),
            "metrics": [(str(hd["stats"]["anchors"]), "证据锚点（处）"), (str(len(h_tr2["hits"])), "边界段外免责（处）"), (str(h_tmpl_count), "模板化表达（种）")],
            "notes": [f'[TR2 {h_tr2["level"]}] {h_tr2["message"]}', f'[TR4 {h_tr4["level"]}] {h_tr4["message"]}'],
        },
        {
            "x": 652, "bg": "#F0FDF4", "border": "#BBF7D0", "pill_bg": "#16A34A",
            "title": "AFTER · 结论先行 + 证据锚点", "exit_label": f"exit code: {g_code}",
            "sample_label": "真实测试样本 GOOD_SAMPLE 摘录",
            "lines": excerpt(samples["GOOD_SAMPLE"]),
            "metrics": [(str(g["stats"]["anchors"]), "证据锚点（处）"), (str(g["stats"]["density_per_kcjk"]), "每千字锚点密度"), (str(len(g_tr2["hits"])), "边界段外免责（处）")],
            "notes": [f'[TR2 {g_tr2["level"]}] {g_tr2["message"]}', f'[TR5 {g_tr5["level"]}] {g_tr5["message"]}'],
        },
    ]

    parts = [
        '<rect x="1" y="1" width="1278" height="558" rx="20" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="2"/>',
        f'<text x="44" y="44" font-family="{MONO_STACK}" font-size="12.5" font-weight="700" fill="#2563EB" letter-spacing="1.6">LIVE OFFLINE SELF-CHECK · python reply_lint.py --stdin --json</text>',
        f'<text x="44" y="84" font-family="{CJK_SANS_STACK}" font-size="28" font-weight="800" fill="#0F172A">同一段交付：免责套话堆砌 vs 结论先行与证据锚点</text>',
        f'<text x="44" y="112" font-family="{SANS_STACK}" font-size="14.5" fill="#64748B">Computed from real reply_lint runs on turn-report self-test fixtures every time build_visuals.py runs.</text>',
    ]
    py, ph = 134, 386
    for p in panels:
        x = p["x"]
        parts.append(f'<rect x="{x}" y="{py}" width="588" height="{ph}" rx="16" fill="{p["bg"]}" stroke="{p["border"]}" stroke-width="1.6"/>')
        parts.append(f'<rect x="{x+20}" y="{py+18}" width="224" height="32" rx="16" fill="{p["pill_bg"]}"/>')
        parts.append(f'<text x="{x+132}" y="{py+39}" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="13.5" font-weight="700" fill="#FFFFFF">{svg_escape(p["title"])}</text>')
        parts.append(f'<text x="{x+568}" y="{py+40}" text-anchor="end" font-family="{MONO_STACK}" font-size="15" font-weight="700" fill="{p["pill_bg"]}">{svg_escape(p["exit_label"])}</text>')
        qy, qh = py + 64, 138
        parts.append(f'<rect x="{x+20}" y="{qy}" width="548" height="{qh}" rx="10" fill="#FFFFFF" stroke="{p["border"]}" stroke-width="1"/>')
        parts.append(f'<text x="{x+32}" y="{qy+22}" font-family="{CJK_SANS_STACK}" font-size="11" font-weight="600" fill="#94A3B8">{svg_escape(p["sample_label"])}</text>')
        for li, line in enumerate(p["lines"]):
            parts.append(f'<text x="{x+32}" y="{qy+45 + li*19}" font-family="{CJK_SANS_STACK}" font-size="13" fill="#334155">{svg_escape(line)}</text>')
        ty, th, tw = py + 218, 92, 174
        for mi, (num, label) in enumerate(p["metrics"]):
            tx = x + 20 + mi * (tw + 13)
            parts.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="10" fill="#FFFFFF" stroke="{p["border"]}" stroke-width="1.2"/>')
            parts.append(f'<text x="{tx + tw/2}" y="{ty+46}" text-anchor="middle" font-family="{MONO_STACK}" font-size="32" font-weight="800" fill="{p["pill_bg"]}">{svg_escape(num)}</text>')
            parts.append(f'<text x="{tx + tw/2}" y="{ty+75}" text-anchor="middle" font-family="{CJK_SANS_STACK}" font-size="12.5" font-weight="600" fill="#475569">{svg_escape(label)}</text>')
        short_notes = []
        for n in p["notes"]:
            w_lines = wrap_safe(n, 536, 12)
            if len(w_lines) > 1:
                head = n.split("：", 1)[0]
                short_notes.append(head + "（完整消息见 JSON）")
            else:
                short_notes.append(n)
        short_notes = [wrap_safe(n, 536, 12)[0] for n in short_notes]
        for ni, nl in enumerate(short_notes[:2]):
            parts.append(f'<text x="{x+22}" y="{py+340 + ni*24}" font-family="{CJK_SANS_STACK}" font-size="12" font-weight="600" fill="{p["pill_bg"]}">{svg_escape(nl)}</text>')

    out.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="560" viewBox="0 0 1280 560" role="img" aria-label="Real before and after reply_lint comparison">\n' + "\n".join(parts) + "\n</svg>\n", encoding="utf-8", newline="\n")
    return out


def _load_font(candidates: list[Path], size: int):
    from PIL import ImageFont
    for p in candidates:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    try:
        import matplotlib
        djv = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "DejaVuSans-Bold.ttf"
        if djv.is_file():
            return ImageFont.truetype(str(djv), size)
    except Exception:
        pass
    return ImageFont.load_default(size=size)


def build_social_preview() -> Path:
    from PIL import Image, ImageDraw

    out = ASSETS / "social-preview.png"
    W, H = 1280, 640
    im = Image.new("RGB", (W, H), "#0B1220")
    draw = ImageDraw.Draw(im)

    for gx in range(820, W, 32):
        draw.line([(gx, 0), (gx, H)], fill="#13233B", width=1)
    for gy in range(0, H, 32):
        draw.line([(820, gy), (W, gy)], fill="#13233B", width=1)
    draw.rectangle([0, 0, W, 8], fill="#2563EB")
    draw.rectangle([0, 0, 10, H], fill="#38BDF8")

    win_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    latin_bold = [win_fonts / "segoeuib.ttf", win_fonts / "arialbd.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]
    latin_reg = [win_fonts / "segoeui.ttf", win_fonts / "arial.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")]
    cjk_fonts = [win_fonts / "msyhbd.ttc", win_fonts / "msyh.ttc", win_fonts / "simhei.ttf", Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc")]

    f_title = _load_font(latin_bold, 96)
    f_tag = _load_font(latin_bold, 33)
    f_cjk = _load_font(cjk_fonts, 32)
    f_pill = _load_font(latin_bold, 22)
    f_small = _load_font(latin_reg, 21)

    draw.text((88, 92), "research-max", font=f_title, fill="#F8FAFC")
    draw.text((88, 214), "Evidence-first Agent Skills for Research", font=f_tag, fill="#7DD3FC")
    draw.text((88, 278), "证据优先科研技能库 · 先独立成案再匿名互审", font=f_cjk, fill="#E2E8F0")

    pills = ["7 Agent Skills", "Offline Linters", "Anonymous Review", "Base Templates"]
    x = 88
    for p in pills:
        tw = draw.textbbox((0, 0), p, font=f_pill)[2]
        pw = tw + 44
        draw.rounded_rectangle([x, 380, x + pw, 432], radius=26, fill="#1E293B", outline="#38BDF8", width=2)
        draw.text((x + 22, 392), p, font=f_pill, fill="#BAE6FD")
        x += pw + 18

    draw.text((88, 482), "D8 full-text pause  ·  G0–G9 gates  ·  Paper / Figure / Reply linters", font=f_small, fill="#94A3B8")
    draw.rounded_rectangle([900, 468, 1188, 520], radius=26, fill="#1E293B", outline="#F59E0B", width=2)
    draw.text((924, 482), "accepted: false", font=_load_font(latin_bold, 21), fill="#FCD34D")
    im.save(out, format="PNG", optimize=True)
    assert out.stat().st_size < 1024 * 1024, "social-preview.png 超过 1MB"
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    ASSETS.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="research-max-visuals-") as tmp:
        captures = capture_terminal_data(Path(tmp))

    b_light, b_dark = build_banner()
    a, m = build_architecture()
    pr = build_peer_review_flow()
    ba = build_before_after_reply()
    t = build_terminal_card(captures)
    s = build_social_preview()
    for p in list(ASSETS.glob("*.svg")) + [ASSETS / "demo-terminal-transcript.txt"]:
        txt = p.read_text(encoding="utf-8")
        assert "硕士科研" not in txt and "AI+科研" not in txt and "C:\\\\Users" not in txt, f"{p.name} 检出私有路径片段"
    generated = [b_light, b_dark, a, m, pr, ba, t, ASSETS / "demo-terminal-transcript.txt", s]
    lines = "\n  ".join(f"{p.relative_to(REPO)} ({p.stat().st_size} B)" for p in generated)
    print(f"[完成] 视觉资产已生成：\n  {lines}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
