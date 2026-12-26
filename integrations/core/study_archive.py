"""Portable evidence bundle. Never recrawl a project or unpack an untrusted archive."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

from .harness import atomic_write, digest, inside, require, safe_name, sha256_file
from .study import fingerprint, load, verify
from .research_records import PAGES, indexes, replay, verify_auto, verify_replays


def markdown(folder, state):
    title = state["question"]
    label = "离线模拟" if state["simulation"] else "本地会话，模型身份另核"
    intro = f"# {title}\n\n{label} · 主持端 {state['host']} · {state['phase']}"
    nav = " · ".join(f"[{page[:-3]}]({page})" for page in PAGES)
    original = (folder / "BRIEF.md").read_text(encoding="utf8")
    actual = state.get("automatic", {}).get("brief", original)
    raw = [intro, nav, "## 共同提问", actual]
    if original != actual:
        raw.extend(["## 主持者拟题前的任务", original])
    summary = [intro, "## 研究判断", "实验判断依据　" + state["reason"]]
    if state.get("conclusion"):
        c = state["conclusion"]
        summary.extend([c["conclusion"], "## 取舍依据", c["basis"], "## 争议和限制", c["disputes"]])
    else:
        summary.extend(["## 未完成", state.get("stop", "尚未结束")])
    summary.extend(["## 回查", "[完整原始记录](原始记录.md) · [材料及版本](材料.md) · "
                    "[逐次请求与回执](study.json)"])
    materials = ["# 本场材料", "按标识回查输入副本。动作记录中的区间表示工具返回范围，阅读理解另核。"]
    summary.append(nav)
    files = indexes(state, replay(folder, state) if state.get("automatic") else None)
    for actor, lane in state["lanes"].items():
        raw.append(f"## {actor} 的独立研究")
        for number, packet in enumerate(lane["versions"], 1):
            entry = packet["original"]
            raw.extend([f"### 第 {number} 版", entry["report"], "### 定位与依据"])
            for ref in entry["sources"]:
                label = "方法或规则 · " if ref["ref"] in entry.get("method_refs", []) else ""
                raw.append(f"- {label}{ref['ref']} · {ref['where']}　{ref['finding']}")
                if ref.get("quote"):
                    raw.append("原文摘录　" + ref["quote"])
            raw.extend(["### 方法比较", entry["comparison"], "### 反证", entry["counter"],
                        "### 适用限制", entry["limits"]])
            path = f"reports/{actor}-{number}.md"
            files[path] = packet["anonymous"]
            summary.append(f"- {actor} · [研究报告第 {number} 版]({path})")
        for key, run in lane["runs"].items():
            base = f"runs/{actor}/{safe_name(key)}"
            failed = "error" in run
            outcome = "失败" if failed else "产生输出，科学结论待核"
            ext = "sql" if run["executor"] == "public_sql" else "txt"
            link = (f"{actor} · {key} · {outcome} · 执行方 {run['executor']} · "
                    f"[实现]({base}/code.{ext}) · [输出或错误]({base}/output.txt)")
            summary.append("- " + link)
            raw.extend([f"### {key}", run.get("design", "原生实验"), link, "输入　" + run["ref"]])
            if failed:
                raw.append("失败原因　" + run["error"])
            files[base + "/code." + ext] = run["code"]
            files[base + "/output.txt"] = run["error"] if failed else run["result"]
            if "receipt" in run:
                raw.extend([run["prompt"], run["report"]])
                for file, text in run["artifacts"].items():
                    files[base + "/artifacts/" + safe_name(file)] = text
        for need in lane["needs"]:
            raw.append(f"缺件　{need['item']} · {need['impact']} · " + need.get("resolved", "未补齐"))
    for i, discussion in enumerate(state["rounds"], 1):
        raw.extend([f"## 匿名互审第 {i} 轮", "主持者另列争议", discussion["focus"]])
        for actor, response in discussion["replies"].items():
            text = response["original"]
            raw.extend([f"### {actor}", text["reply"], "核对依据", text["evidence"],
                        "维持或订正的理由", text["change"]])
    for label, catalog in [("共同", state["catalog"])] + [
            (k, v.get("extra", {})) for k, v in state["lanes"].items()]:
        for ref, info in catalog.items():
            sha = info["sha256"]
            materials.append(f"- {label} · {ref} · {info['title']} · [{info['ext']} 原件](objects/{sha}) · {sha}")
    files["材料.md"] = "\n\n".join(materials)
    files["原始记录.md"] = "\n\n".join(raw)
    files["问题归纳.md"] = "\n\n".join(summary)
    return {key: v.encode() for key, v in files.items()}


def verify_zip(path):
    try:
        with ZipFile(path) as z:
            names = z.namelist()
            require(len(set(names)) == len(names), "归档存在重复文件")
            manifest = json.loads(z.read("manifest.json"))
            require(set(names) == set(manifest) | {"manifest.json"}, "归档文件清单不匹配")
            for key, sha in manifest.items():
                require("\\" not in key and ":" not in key and ".." not in Path(key).parts
                        and not Path(key).is_absolute(), "非法归档名")
                require(digest(z.read(key)) == sha, "归档材料已改变")
            bundle = json.loads(z.read("study.json"))
            state = bundle["state"]
            require(fingerprint(state) == bundle["sha256"] and manifest["BRIEF.md"] == state["brief_sha256"],
                    "研究记录与原始输入不一致")
            for catalog in [state["catalog"]] + [v.get("extra", {}) for v in state["lanes"].values()]:
                for info in catalog.values():
                    sha = info["sha256"]
                    require(manifest.get("objects/" + sha) == sha, "原件缺失或版本不符")
            require({"问题归纳.md", "原始记录.md", "材料.md"} <= manifest.keys(), "缺少阅读入口")
            if state.get("automatic"):
                verify_auto(state)
                require(all(p in manifest for p in PAGES), "自动研究缺少索引")
                replays = {}
                for actor, lane in state["lanes"].items():
                    for key, run in lane["runs"].items():
                        base = f"runs/{actor}/{key}"
                        ext = "sql" if run["executor"] == "public_sql" else "txt"
                        require(z.read(f"{base}/code.{ext}") == run["code"].encode() and
                                z.read(f"{base}/output.txt") == (run.get("error") or run["result"]).encode(),
                                "原始实验与归档不符")
                        if ext == "sql" and "result" in run:
                            replays[f"{actor}/{key}"] = json.loads(z.read(f"{base}/replay.json"))
                verify_replays(state, replays)
                for key, expected in indexes(state, replays).items():
                    require(z.read(key) == expected.encode(), "研究索引与实验回执不符")
    except (KeyError, BadZipFile, UnicodeError) as exc:
        raise ValueError("归档不完整") from exc
    return dict(integrity="ok", entries=len(manifest), sha256=sha256_file(path), accepted=False)


def publish(folder):
    verify(folder)
    state = load(folder)
    require(state["phase"] in {"finished", "incomplete"}, "先结束或标明未完成原因")
    dest = inside(folder.parent, folder.name + ".zip")
    require(not dest.exists(), "原件包已存在，不能覆盖")
    verify_auto(state)
    files = markdown(folder, state)
    files["study.json"] = (folder / "study.json").read_bytes()
    files["BRIEF.md"] = (folder / "BRIEF.md").read_bytes()
    manifest = {k: digest(v) for k, v in files.items()}
    with TemporaryDirectory(dir=folder, prefix=".packing-") as tmp:
        temp = Path(tmp) / "pack.zip"
        with ZipFile(temp, "x", compression=ZIP_DEFLATED) as z:
            for key, raw in files.items():
                z.writestr(key, raw)
            for catalog in [state["catalog"]] + [v.get("extra", {}) for v in state["lanes"].values()]:
                for meta in catalog.values():
                    key = "objects/" + meta["sha256"]
                    if key not in manifest:
                        z.write(inside(folder, key), key)
                        manifest[key] = meta["sha256"]
            z.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        receipt = verify_zip(temp)
        for name in ("原始记录.md", "问题归纳.md", "材料.md", *PAGES):
            # The reading pages and their linked files can also be opened without extraction.
            atomic_write(inside(folder, name), files[name])
        for key, raw in files.items():
            if key.startswith(("reports/", "runs/")):
                atomic_write(inside(folder, key), raw)
        temp.rename(dest)
    return dict(package=dest.name, **receipt)


def file_in_project(folder, target, packages):
    """File a new verified session only. Existing indexes and sessions are never updated."""
    import os
    import shutil
    from urllib.parse import quote

    case = safe_name(folder.name)
    root = Path(target).resolve(strict=True)
    store = Path(packages).resolve(strict=True)
    require(root.is_dir() and store.is_dir() and root.drive == store.drive, "请指定同盘的讨论目录与原件包目录")
    require(not root.is_relative_to(folder) and not store.is_relative_to(folder), "正式目录须在过程记录外")
    source = inside(folder.parent, case + ".zip")
    receipt = verify_zip(source)
    with ZipFile(source) as z:
        state = json.loads(z.read("study.json"))["state"]
        require(fingerprint(load(folder)) == fingerprint(state), "原件包与场次不一致")
        require(state["phase"] in {"incomplete", "finished"}, "场次尚未结束")
        raw_dir = inside(root, "原始记录/" + case)
        summary = inside(root, "问题归纳/" + case + ".md")
        packaged = inside(store, case + ".zip")
        require(not any(f.exists() for f in (raw_dir, summary, packaged)), "同名问答、归纳或归档已存在")
        def href(start, dest):
            return quote(Path(os.path.relpath(dest, start)).as_posix(), safe="/._-")

        link = href(raw_dir, packaged)
        intro = f"[对应原件包]({link}) · [问题归纳]({href(raw_dir, summary)})\n\n"
        body = z.read("原始记录.md").decode("utf8")
        # Only rewrite program-generated links. Preserve the participants' original Markdown.
        pages = z.read("材料.md").decode("utf8")
        import re
        pages = re.sub(r"\]\(objects/[a-f0-9]{64}\)", "](" + link + ")", pages)
        first, sep, links = z.read("问题归纳.md").decode("utf8").rpartition("\n## 回查\n")
        require(sep, "缺少归纳回查入口")
        path = href(summary.parent, raw_dir)
        links = links.replace("](study.json)", "](" + href(summary.parent, packaged) + ")")
        links = re.sub(r"\]\((原始记录\.md|材料\.md|实验索引\.md|互审与订正\.md|查证与收件\.md|(?:reports|runs)/[^)]+)\)",
                       lambda m: "](" + path + "/" + m[1] + ")", links)
        pages = f"[原件包]({link}) · 以下摘要对应包内 objects 目录的同名文件。\n\n" + pages
        with TemporaryDirectory(dir=root, prefix=".study-") as tmp:
            work = Path(tmp)
            stage = work / "records"
            atomic_write(stage / "原始记录.md", intro + body, exclusive=True)
            atomic_write(stage / "材料.md", pages, exclusive=True)
            for k in z.namelist():
                if k in PAGES or k.startswith(("runs/", "reports/")):
                    atomic_write(inside(stage, k), z.read(k), exclusive=True)
            staged_summary = atomic_write(work / "summary.md", first + sep + links, exclusive=True)
            staged_package = Path(shutil.copyfile(source, work / "package.zip"))
            require(sha256_file(staged_package) == receipt["sha256"], "原件包移交校验失败")
            raw_dir.parent.mkdir(exist_ok=True)
            summary.parent.mkdir(exist_ok=True)
            # Exclusive creation prevents a second writer from replacing an old package.
            with staged_package.open("rb") as src, packaged.open("xb") as dest:
                shutil.copyfileobj(src, dest)
            require(sha256_file(packaged) == receipt["sha256"], "请核对未完整发布的原件包")
            stage.rename(raw_dir)
            atomic_write(summary, staged_summary.read_bytes(), exclusive=True)
    return dict(case=case, raw=str(raw_dir / "原始记录.md"), summary=str(summary),
                package=str(packaged), sha256=receipt["sha256"], accepted=False)
