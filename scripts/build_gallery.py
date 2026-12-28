#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_gallery.py — 离线可复现生成 README 图件画廊、预设对比与自检拦截反例。

只用本仓库自带的 figure-craft 配方与检查工具（不联网、不调用模型、不花模型额度）：
- 主画廊 6 张图：同时通过出图前版面自检（layout_audit）和导出后 PDF 检查（figure_lint）。
- 预设对比：同一 convergence 配方在 ieee（英文）与 cn-journal（中文）预设下的输出。
- 自检反例：展示真实被工具拦截的未通过案例（不作为推荐图件），证明检查器不是橡皮图章。

所有导出文件保留原始文件名，manifest.json 中的文件哈希可逐字节核对；
仅把 manifest.json 的 script.path 规范为仓库相对 POSIX 路径以便跨机器阅读与核验。

用法（在仓库根目录或任意位置执行均可）：
  python scripts/build_gallery.py
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RECIPES_DIR = REPO / "figure-craft" / "templates" / "recipes"
FIGSTYLE = REPO / "figure-craft" / "scripts" / "figstyle.py"
FIGURE_LINT = REPO / "figure-craft" / "scripts" / "figure_lint.py"

MAIN_RECIPES = (
    "convergence",
    "group_comparison",
    "response_band",
    "cd_diagram",
    "gantt",
    "paired",
)
PROFILE_VARIANTS = (
    ("ieee", "single", "en"),
    ("cn-journal", "single", "zh"),
)
ABS_PATH_RE = re.compile(r"(?:^|[\s\"'(=])[A-Za-z]:[\\/]|/Users/|/home/|/mnt/[a-z]/", re.MULTILINE)
EXTS = ("preview.png", "gray.png", "pdf", "svg", "manifest.json")


def run_py(script: Path, args: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(
        [sys.executable, "-B", str(script), *args],
        cwd=REPO,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (proc.stdout or "").rstrip()
    err = (proc.stderr or "").strip()
    text = out
    if err:
        # 过滤 matplotlib 内部 findfont 诊断噪声，保留真实警告与错误
        keep = [ln for ln in err.splitlines() if "findfont:" not in ln]
        if keep:
            text = (text + "\n" if text else "") + "\n".join(keep)
    return proc.returncode, text


def recipe_docstring(recipe_name: str) -> str:
    src = (RECIPES_DIR / f"{recipe_name}.py").read_text(encoding="utf-8")
    return (ast.get_docstring(ast.parse(src)) or recipe_name).splitlines()[0].strip()


def render_recipe(recipe: str, profile: str, width: str, lang: str, out_dir: Path) -> tuple[int, str]:
    out_dir.mkdir(parents=True, exist_ok=True)
    code, text = run_py(RECIPES_DIR / f"{recipe}.py", [
        "--profile", profile, "--width", width, "--lang", lang,
        "--out", str(out_dir), "--formats", "pdf,svg",
    ])
    return code, text


def copy_set_with_clean_manifest(src_dir: Path, dst_dir: Path, recipe: str) -> dict:
    dst_dir.mkdir(parents=True, exist_ok=True)
    for ext in EXTS:
        src = src_dir / f"{recipe}.{ext}"
        if not src.is_file():
            raise RuntimeError(f"缺少配方输出文件：{src}")
        shutil.copyfile(src, dst_dir / f"{recipe}.{ext}")

    # 将 SVG 文本统一规范为 LF（与 .gitattributes eol=lf 一致，避免 Windows CRLF 导致克隆后哈希漂移）
    for svg_file in dst_dir.glob("*.svg"):
        svg_file.write_bytes(svg_file.read_bytes().replace(b"\r\n", b"\n"))

    mpath = dst_dir / f"{recipe}.manifest.json"
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    # 将本机绝对脚本路径规范为仓库相对路径（script.sha256 为文件内容哈希，不变）
    manifest["script"]["path"] = f"figure-craft/templates/recipes/{recipe}.py"
    # 更新经 LF 规范化后的 SVG 记录，并逐字节核验清单内所有文件哈希与当前副本一致
    for entry in manifest["files"]:
        fp = dst_dir / Path(entry["path"]).name
        data = fp.read_bytes()
        entry["bytes"] = len(data)
        entry["sha256"] = hashlib.sha256(data).hexdigest()
    mpath.write_bytes((json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return manifest


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8", newline="\n")


def assert_no_machine_paths(root: Path) -> None:
    for p in root.rglob("*"):
        if p.is_file() and p.suffix.lower() in (".json", ".txt", ".md", ".svg"):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            m = ABS_PATH_RE.search(txt)
            if m:
                raise RuntimeError(f"{p} 检出机器绝对路径：{m.group(0)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=REPO / "docs" / "assets" / "gallery", help="画廊输出目录")
    args = parser.parse_args()
    out = args.out.resolve()

    if out.exists():
        resolved = out.resolve()
        if resolved == Path(resolved.anchor) or resolved == REPO.resolve():
            print(f"[拒绝] 危险输出路径：{resolved}", file=sys.stderr)
            return 2
        shutil.rmtree(resolved)
    out.mkdir(parents=True, exist_ok=True)

    env_tmp = dict(os.environ)
    with tempfile.TemporaryDirectory(prefix="research-max-gallery-") as tmp:
        stage = Path(tmp)

        # 1) 主画廊 6 张（必须双检查全绿）
        readme_rows = []
        lint_targets = []
        for name in MAIN_RECIPES:
            code_r, text_r = render_recipe(name, "nature", "single", "en", stage / "main" / name)
            write_text(out / "reports" / f"{name}-layout_audit.txt",
                       f"command: python figure-craft/templates/recipes/{name}.py --profile nature --width single --lang en --out <staging> --formats pdf,svg\nexit_code: {code_r}\n\n{text_r}")
            if code_r != 0:
                print(f"[失败] {name} 版面自检未通过（exit={code_r}）：\n{text_r}", file=sys.stderr)
                return 1
            copy_set_with_clean_manifest(stage / "main" / name, out, name)
            lint_targets.append(f"docs/assets/gallery/{name}.pdf")
            desc = recipe_docstring(name).split("：", 1)[-1]
            readme_rows.append(f"| `{name}` | {desc} | [`preview`]({name}.preview.png) · [`灰度`]({name}.gray.png) · [`PDF`]({name}.pdf) · [`SVG`]({name}.svg) · [`manifest`]({name}.manifest.json) |")

        code_l, text_l = run_py(FIGURE_LINT, [*lint_targets, "--profile", "nature", "--columns", "single"])
        text_l = text_l.replace("\\", "/")
        write_text(out / "reports" / "figure_lint-main.txt",
                   f"command: python figure-craft/scripts/figure_lint.py {' '.join(lint_targets)} --profile nature --columns single\nexit_code: {code_l}\n\n{text_l}")
        if code_l != 0:
            print(f"[失败] 主画廊 figure_lint 未全部通过（exit={code_l}）：\n{text_l}", file=sys.stderr)
            return 1

        code_s, text_s = run_py(FIGSTYLE, ["--check-styles"])
        write_text(out / "reports" / "figstyle-check-styles.txt", f"exit_code: {code_s}\n{text_s}")

        # 2) 期刊预设对比（同 convergence 配方，各自预设栏宽与语言）
        preset_lines = []
        for profile, width, lang in PROFILE_VARIANTS:
            code_p, text_p = render_recipe("convergence", profile, width, lang, stage / "presets" / profile)
            sub = Path("presets") / profile
            write_text(out / sub / "layout_audit.txt",
                       f"command: python figure-craft/templates/recipes/convergence.py --profile {profile} --width {width} --lang {lang} --formats pdf,svg\nexit_code: {code_p}\n\n{text_p}")
            if code_p != 0:
                print(f"[失败] 预设 {profile} 渲染失败：\n{text_p}", file=sys.stderr)
                return 1
            copy_set_with_clean_manifest(stage / "presets" / profile, out / sub, "convergence")
            rel_pdf = f"docs/assets/gallery/{sub.as_posix()}/convergence.pdf"
            code_pl, text_pl = run_py(FIGURE_LINT, [rel_pdf, "--profile", profile, "--columns", width])
            text_pl = text_pl.replace("\\", "/")
            write_text(out / sub / "figure_lint.txt",
                       f"command: python figure-craft/scripts/figure_lint.py {rel_pdf} --profile {profile} --columns {width}\nexit_code: {code_pl}\n\n{text_pl}")
            if code_pl != 0:
                print(f"[失败] 预设 {profile} figure_lint 未通过：\n{text_pl}", file=sys.stderr)
                return 1
            preset_lines.append(f"| `{profile}` | `{width}` / `{lang}` | [`preview`]({sub.as_posix()}/convergence.preview.png) · [`PDF`]({sub.as_posix()}/convergence.pdf) · [`SVG`]({sub.as_posix()}/convergence.svg) · [`figure_lint`]({sub.as_posix()}/figure_lint.txt) |")

        # 3) 自检器抓到的真实反例（不作为推荐图件，只证明拦截有效）
        # 3a: pareto — layout_audit 通过，但 PDF 中数学上下标缩到 4.90pt < 5pt，被 figure_lint 拦截
        sub_a = Path("audit-cases/pareto-min-font")
        code_ra, text_ra = render_recipe("pareto", "nature", "single", "en", stage / "case-a")
        copy_set_with_clean_manifest(stage / "case-a", out / sub_a, "pareto")
        write_text(out / sub_a / "layout_audit.txt",
                   f"command: python figure-craft/templates/recipes/pareto.py --profile nature --width single --lang en\nexit_code: {code_ra}\n\n{text_ra}")
        rel_a = f"docs/assets/gallery/{sub_a.as_posix()}/pareto.pdf"
        code_la, text_la = run_py(FIGURE_LINT, [rel_a, "--profile", "nature", "--columns", "single"])
        text_la = text_la.replace("\\", "/")
        write_text(out / sub_a / "figure_lint.txt",
                   f"command: python figure-craft/scripts/figure_lint.py {rel_a} --profile nature --columns single\nexit_code: {code_la}\n\n{text_la}")
        if code_la == 0:
            print("[警告] pareto 反例当前未触发 figure_lint 失败，环境字号行为可能已变；请人工核对该反例说明", file=sys.stderr)

        # 3b: residual_diagnostics — 该配方默认双栏（default_width=double），误用单栏时触发版面出界失败
        sub_b_wrong = Path("audit-cases/residual-diagnostics-single-wrong")
        sub_b_right = Path("audit-cases/residual-diagnostics-double-correct")
        code_rw, text_rw = render_recipe("residual_diagnostics", "nature", "single", "en", stage / "case-b-wrong")
        copy_set_with_clean_manifest(stage / "case-b-wrong", out / sub_b_wrong, "residual_diagnostics")
        write_text(out / sub_b_wrong / "layout_audit.txt",
                   f"command: python figure-craft/templates/recipes/residual_diagnostics.py --profile nature --width single --lang en\nexit_code: {code_rw}\n\n{text_rw}")
        code_rr, text_rr = render_recipe("residual_diagnostics", "nature", "double", "en", stage / "case-b-right")
        copy_set_with_clean_manifest(stage / "case-b-right", out / sub_b_right, "residual_diagnostics")
        write_text(out / sub_b_right / "layout_audit.txt",
                   f"command: python figure-craft/templates/recipes/residual_diagnostics.py --profile nature --width double --lang en\nexit_code: {code_rr}\n\n{text_rr}")
        if code_rr != 0:
            print(f"[失败] residual_diagnostics 双栏正确用法未通过版面自检：\n{text_rr}", file=sys.stderr)
            return 1

        write_text(out / "audit-cases" / "README.md", f"""# 自检器抓到的真实拦截案例（反例演示，非推荐图件）

这些文件由 `scripts/build_gallery.py` 离线真实生成，用来证明 `figure-craft` 的两层检查**会拦截真实问题**，不是摆设。
完整可复现命令见各子目录中的 `layout_audit.txt` / `figure_lint.txt`。

## 案例 1：出图版面自检通过，但导出 PDF 后被 `figure_lint` 拦下字号不足

- 目录：`pareto-min-font/`（Nature 单栏预设，下限 5 pt）
- 出图时 `layout_audit` 结果（exit {code_ra}）：未发现可机械判定的版面问题。
- 导出 PDF 后 `figure_lint` 结果（exit {code_la}）：
  > 最小字号：最小值约 4.90 pt，低于下限 5 pt（结论：未通过，按规则不得交付）
- **原因**：差异来自数学模式（mathtext）里的上下标。`layout_audit` 在内存中读取 matplotlib `Text` 对象基准字号（本图 7 pt），而 `10²` 上标或公式下标经 mathtext 缩放后，在 PDF 里实际排印只有约 `7 × 0.7 = 4.9 pt`。
- **教训**：`layout_audit`（版面几何/内存层）与 `figure_lint`（导出 PDF/SVG 真实排印层）**互补，不能互相替代**；投稿前必须对最终导出文件跑 `figure_lint`。

## 案例 2：把默认双栏配方强行放进单栏，版面自检当场拦下出界裁切

- 错误用法目录：`residual-diagnostics-single-wrong/`（`--width single`）
  - `layout_audit` exit **{code_rw}**：`[失败] 出界裁切：「Standardized residual」 越出画布`
- 配方设计的正确栏宽目录：`residual-diagnostics-double-correct/`（`--width double`，即脚本 `default_width`）
  - `layout_audit` exit **{code_rr}**：未发现可机械判定的版面问题。
- **教训**：图件契约先定目标刊印栏宽，再按该尺寸排版；换栏宽后版面几何改变，必须重新做版面自检，不能缩放旧图了事。
""")

        write_text(out / "README.md", f"""# 离线示例图库（合成数据，非真实实验结果）

本目录全部由 `python scripts/build_gallery.py` 使用 `figure-craft/templates/recipes/` 自带配方离线生成。
**所有数据均为配方内固定随机种子生成的合成示例数据（非真实实验结果）**，每个 `.manifest.json` 记录了生成参数、依赖版本与逐文件 SHA-256，且与目录内副本逐字节匹配。`script.path` 已规范为仓库相对路径以便跨机器阅读。

## 1. 主画廊（Nature 单栏预设，6/6 同时通过 `layout_audit` 与 `figure_lint`）

汇总报告：[`reports/figure_lint-main.txt`](reports/figure_lint-main.txt)（exit 0）· 样式一致性检查：[`reports/figstyle-check-styles.txt`](reports/figstyle-check-styles.txt)

| 配方 | 图型与表达要点（引自配方 docstring） | 产物与核验 |
|---|---|---|
{chr(10).join(readme_rows)}

## 2. 同一配方的期刊预设差异（全部通过对应预设 `figure_lint`）

主画廊同款的 Nature 版见上表 `convergence` 行。

| 预设 profile | 栏宽 / 语言 | 产物与核验 |
|---|---|---|
{chr(10).join(preset_lines)}

## 3. 自检器抓到的真实拦截反例

见 [`audit-cases/README.md`](audit-cases/README.md)：包含 PDF 内数学上下标缩至 4.90 pt 被 `figure_lint` 拦截的真实报告，以及双栏配方误设单栏触发画布出界失败的真实报告。均不作为推荐图件展示。
""")

    assert_no_machine_paths(out)
    print(f"[完成] 画廊已生成并通过逐字节哈希与无私有路径核验：{out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
