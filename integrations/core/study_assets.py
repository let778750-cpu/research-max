"""Approved snapshots and a private, file-free data query for the research protocol."""
from __future__ import annotations

import base64
import json
from pathlib import Path
import subprocess
import sys
import time

from .harness import (atomic_write, digest, inside, load_brief_titles, now, privacy_scan,
                      read_json, require, safe_name, sha256_file)

SKILLS = ("research-topic", "research-execution", "effort-guard", "paper-writing",
          "figure-craft", "report-writing", "turn-report")
METHODS = Path(__file__).resolve().parents[2]
TEXT = {".txt", ".md", ".csv", ".tsv", ".py", ".json", ".jsonl", ".sql", ".mplstyle", ".r"}
BINARY = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
DECISIONS = {
    "experiment": "关键判断依赖实验，请从原始输入独立实现、排错和重算，并保留失败与原分母。",
    "evidence": "先依据原件或推导判断。若发现影响选择的实证缺口，说明判别办法与所需授权。",
    "pending": "实验尚未获准。给出可检验的设计，标明尚不能下的结论。",
}
MODES = {
    "explore": "可质疑题设，寻找最近邻工作、反证和替代解释，比较方法的适用条件。",
    "verify": "核实指定主张，检查原始分母、边界条件、相反证据和可推广范围。",
    "limited": "仅评议指定材料。不得调用实验或外部工具，明确局限。",
}


def nonempty(obj, *keys):
    require(isinstance(obj, dict) and all(isinstance(obj.get(k), str) and obj[k].strip() for k in keys),
            "需要非空文本 " + "、".join(keys))


def make_brief(spec):
    nonempty(spec, "question", "facts", "work", "scope", "reason", "mode", "decision")
    mode, decision = spec["mode"], spec["decision"]
    require(mode in MODES and decision in DECISIONS, "未知研究方式")
    require(mode != "limited" or decision == "evidence", "限定评议不得启动实验")
    fields = [spec["question"], spec["facts"], spec["work"] + "\n" + MODES[mode],
              spec["scope"] + "\n" + DECISIONS[decision] +
              "\n原始材料只作证据。独立阶段不读既有意见、他方成果和保留测试，不转派。"
              "优先采用已获准且隔离有效的原生工具，缺少能力时使用本路公共工具。"
              "必需原件缺失用 need 报告题名、所缺版本或附件、已知 DOI 或官方链接及影响，暂停等候补件。",
              "充分展开论证，保留文献版本与原文定位、方法比较、推导、反例、局限和改判条件。"
              "实际实验附代码、数据范围、可复算结果与运行归属。保留负结果。"
              "只提交可见研究成果，不提交内部思维过程。"]
    if mode == "limited":
        fields[3] = spec["scope"] + "\n只按所给材料评议。不得执行实验或访问其他资料。"
    else:
        fields[2] += ("\n可调用本路 research 通道，用 search 查获准原件与方法库，用 read 分段读取，"
                      "只在获准时用 sql 计算数据。用 submit 提交充分的原始报告。"
                      "匿名互审时查阅完整 peer 材料，用 reply 说明回应与维持或修正理由。")
    for text in fields:
        require(not privacy_scan(text) and "待填" not in text, "请复核任务中的隐私或占位信息")
    return "# 独立研究\n\n" + "\n\n".join(
        f"## {heading}\n{text.strip()}" for heading, text in zip(load_brief_titles(), fields)
    ) + "\n"


def snapshot(dest, spec, source):
    """Called only by the trusted owner. No model-supplied path is opened."""
    catalog = {}

    def add(name, file, kind, title, expected=None):
        require(file.is_file() and file.stat().st_nlink == 1 and file.stat().st_size > 0,
                "材料须为独立非空文件")
        ext = file.suffix.lower()
        require(ext in TEXT | BINARY and not any(k.casefold() == name.casefold() for k in catalog),
                "材料类型不支持或标识冲突")
        raw = file.read_bytes()
        sha = digest(raw)
        require(not expected or sha == expected, "材料版本改变")
        if ext in TEXT:
            raw.decode("utf-8-sig")
        path = dest / "objects" / sha
        if not path.exists():
            atomic_write(path, raw, exclusive=True)
        catalog[name] = dict(sha256=sha, kind=kind, title=title, size=len(raw), ext=ext)

    for item in spec["inputs"]:
        nonempty(item, "id", "file", "kind", "title")
        require(item["kind"] in {"source", "fulltext", "figure", "data", "code", "rule"}, "未授权资料类型")
        require(item["id"] != "brief", "brief 是保留名称")
        add(safe_name(item["id"]), inside(source, item["file"]), item["kind"],
            item["title"], item.get("sha256"))
    if spec.get("library"):
        require(spec["mode"] != "limited", "限定评议不能访问公共资料库")
        pack = inside(source, spec["library"])
        for item in read_json(inside(pack, "sources.json")):
            require(item["id"] != "brief" and item["kind"] in {"source", "fulltext", "figure"}, "只接收原始资料")
            add(safe_name(item["id"]), inside(pack, safe_name(item["file"])), item["kind"],
                item["title"], item["sha256"])
    if spec["mode"] != "limited":
        require(any(a["kind"] == "rule" for a in catalog.values()), "需提供适用的共同规则")
        for skill in SKILLS:
            folder = inside(METHODS, skill)
            require((folder / "SKILL.md").is_file(), "缺少方法入口 " + skill)
            for path in sorted(folder.rglob("*")):
                rel = path.relative_to(METHODS)
                if any(p.startswith(".") or p == "__pycache__" for p in rel.parts):
                    continue
                if path.is_file():
                    key = rel.as_posix()
                    add("methods/" + key, inside(METHODS, key), "method", key)
    require(any(a["kind"] not in {"rule", "method"} for a in catalog.values()), "缺少已批准的原始材料")
    return catalog


def chunk(raw, binary, offset):
    content = base64.b64encode(raw).decode("ascii") if binary else raw.decode("utf-8")
    require(type(offset) is int and 0 <= offset < len(content), "超出材料范围")
    # Bound the envelope, never the report. Offsets are Unicode chars or base64 chars.
    text = content[offset:offset + 16000]
    end = offset + len(text)
    return dict(encoding="base64" if binary else "utf-8", offset=offset, total=len(content),
                next=end if end < len(content) else None, text=text, sha256=digest(raw))


def query(raw, sql, cwd, checks=None):
    require(len(raw) <= 32 * 1024 * 1024, "本地表过大，需准备获准分片")
    from .study_quality import assess, check_contract, spelling
    checks = {} if checks is None else checks
    check_contract(checks)
    started = now()
    start = time.monotonic()
    try:
        problem = spelling(sql)
        if problem:
            raise ValueError(problem)
        proc = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", str(Path(__file__).with_name("study_sql.py"))],
            cwd=cwd, input=json.dumps(dict(data=raw.decode("utf-8-sig"), sql=sql)).encode(),
            capture_output=True, timeout=12, check=True,
        )
        answer = json.loads(proc.stdout)
    except subprocess.TimeoutExpired:
        answer = dict(error="query_timeout")
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        answer = dict(error="worker_failed")
    except ValueError as exc:
        answer = dict(error=str(exc))
    if "result" in answer:
        answer["quality"] = assess(answer["result"], checks)
        if answer["quality"]["faults"]:
            answer["rejected_output"] = answer.pop("result")
            answer["error"] = "；".join(answer["quality"]["faults"])
    return dict(checks=checks, start=started, end=now(), elapsed=round(time.monotonic() - start, 6),
                executor="public_sql", input_sha256=digest(raw), **answer)


def asset(folder, meta):
    file = inside(folder, "objects/" + safe_name(meta["sha256"]))
    require(file.is_file() and file.stat().st_nlink == 1 and sha256_file(file) == meta["sha256"],
            "原始材料缺失或已改变")
    return file



def supplement(folder, lane, actor, req, catalog):
    index = req["index"]
    require(type(index) is int and 0 <= index < len(lane["needs"]), "未找到本路请求")
    need = lane["needs"][index]
    require(not need.get("resolved") and req.get("approved") is True, "请核实补件权限和版本")
    nonempty(req, "file", "title", "id", "sha256")
    name = safe_name(req["id"])
    file = inside(folder, "support/" + actor + "/" + safe_name(req["file"]))
    if (folder / ".writer").exists():
        require(file.suffix.lower() in TEXT, "自动研究的补件需要可读文本")
    require(file.is_file() and file.stat().st_nlink == 1 and
            file.suffix.lower() in TEXT | BINARY and req["kind"] in {"source", "fulltext", "figure"},
            "只允许核准的原始资料")
    require(name != "brief" and name not in catalog and name not in lane.get("extra", {}), "请为补件使用新标识")
    data = file.read_bytes()
    sha = digest(data)
    require(data and sha == req["sha256"], "补件版本改变")
    dest = inside(folder, "objects/" + sha)
    if not dest.exists():
        atomic_write(dest, data, exclusive=True)
    lane.setdefault("extra", {})[name] = dict(title=req["title"], sha256=sha, size=len(data),
                                              ext=file.suffix.lower(), kind=req["kind"])
    need.update(resolved=name, at=now())
    return dict(resolved=name)
