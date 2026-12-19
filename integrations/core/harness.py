"""Shared harness primitives for research-max integrations (core + adapter)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile
from typing import Any

TEMPLATE = Path(__file__).resolve().parents[2] / "research-execution" / "templates" / "跨Harness交接.md"
MAX_BYTES = 120_000

PRIVACY_RE = re.compile(
    r"(?i)(?:(?<![\w])[a-z]:[\\/]|/(?:users|home)/|-----BEGIN .*PRIVATE KEY|"
    r"[\w.+-]+@[\w.-]+\.[a-z]{2,}|(?:api[_-]?key|password|authorization|secret|token)\s*[:=]"
    r"|(?:ya29\.|sk-|ghp_|github_pat_)[\w.-]{12,})"
)

VALID_STATUSES = frozenset({"prepared", "running", "returned", "failed"})


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


digest = sha256_bytes


def sha256_file(path: Path | str) -> str:
    h = sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def require(ok: Any, reason: str) -> None:
    if not ok:
        raise ValueError(reason)


def safe_name(value: str) -> str:
    require(
        isinstance(value, str)
        and re.fullmatch(r"[\w][\w.-]{0,85}", value)
        and not value.endswith(".")
        and not re.fullmatch(r"(?i)(?:con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?", value),
        "使用简短、不带目录的唯一名称",
    )
    return value


def inside(root: Path | str, rel: str) -> Path:
    root_path = Path(root).resolve()
    require(isinstance(rel, str) and bool(rel), "须使用项目内相对路径，分隔符用 /")
    p = Path(rel)
    require(
        not p.anchor
        and bool(p.parts)
        and ".." not in p.parts
        and "\\" not in rel
        and ":" not in rel,
        "须使用项目内相对路径，分隔符用 /",
    )
    current = root_path
    for part in p.parts:
        current = current / part
        require(
            not current.is_symlink() and not getattr(current, "is_junction", lambda: False)(),
            "路径含符号链接或目录联接",
        )
    require(current.resolve().is_relative_to(root_path), "路径越界")
    return current


under = inside


def atomic_write(path: Path | str, data: str | bytes, *, exclusive: bool = False) -> Path:
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode("utf-8") if isinstance(data, str) else bytes(data)
    if exclusive:
        with dest.open("xb") as fh:
            fh.write(raw)
        return dest
    tmp_path: Path | None = None
    try:
        with NamedTemporaryFile(
            mode="wb", dir=dest.parent, prefix=f".{dest.name}.", suffix=".tmp", delete=False
        ) as tf:
            tmp_path = Path(tf.name)
            tf.write(raw)
            tf.flush()
            os.fsync(tf.fileno())
        os.replace(tmp_path, dest)
        tmp_path = None
    finally:
        if tmp_path is not None and tmp_path.exists():
            try:
                tmp_path.unlink()
            except OSError:
                pass
    return dest


def write_json(path: Path | str, obj: Any, *, exclusive: bool = False) -> Path:
    payload = json.dumps(obj, ensure_ascii=False, indent=2) + "\n"
    return atomic_write(path, payload, exclusive=exclusive)


def read_json(path: Path | str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _extract_block(template_text: str, key: str) -> str:
    start_tag = f"<!-- {key}:start -->"
    end_tag = f"<!-- {key}:end -->"
    require(start_tag in template_text and end_tag in template_text, f"模板缺少 {key} 区块")
    return template_text.split(start_tag, 1)[1].split(end_tag, 1)[0]


def load_brief_titles(template: Path | str = TEMPLATE) -> list[str]:
    text = Path(template).read_text(encoding="utf-8")
    titles = re.findall(r"^## (.+)$", _extract_block(text, "brief"), re.M)
    require(len(titles) == 5, "任务说明模板五栏不完整")
    return titles


def load_modes(template: Path | str = TEMPLATE) -> dict[str, str]:
    text = Path(template).read_text(encoding="utf-8")
    block = _extract_block(text, "modes")
    entries = re.findall(r"^- (\w+) \| (.+)$", block, re.M)
    require(bool(entries), "任务说明模板 modes 为空")
    modes: dict[str, str] = {}
    for name, desc in entries:
        require(name not in modes, f"任务说明模板存在重复 mode: {name}")
        modes[name] = desc.strip()
    return modes


def guidance(template: Path | str = TEMPLATE) -> tuple[list[str], dict[str, str]]:
    return load_brief_titles(template), load_modes(template)


def check_brief(text: str, template: Path | str = TEMPLATE) -> list[str]:
    issues: list[str] = []
    if not isinstance(text, str) or not text.strip():
        return ["brief 为空"]
    if "\x00" in text:
        issues.append("brief 含空字节")
    norm = text.replace("\r\n", "\n")
    if len(norm.encode("utf-8")) > MAX_BYTES:
        issues.append(f"brief 超过 {MAX_BYTES} 字节上限")
    titles = load_brief_titles(template)
    fields = re.split(r"^## (.+)$", norm, flags=re.M)
    found_titles = fields[1::2]
    bodies = fields[2::2]
    if found_titles != titles:
        issues.append(f"五栏标题不齐全或顺序不符（期望 {titles}，实际 {found_titles}）")
    else:
        for t, body in zip(titles, bodies):
            if not body.strip():
                issues.append(f"栏目为空: {t}")
    if "待填" in norm:
        issues.append("brief 包含未替换的“待填”")
    return issues


def privacy_scan(text: str) -> list[str]:
    if not text:
        return []
    return [m.group(0) for m in PRIVACY_RE.finditer(text)]


def new_run(root: Path | str, slug: str, *, run_id: str | None = None) -> tuple[str, Path]:
    safe_slug = safe_name(slug)
    root_path = Path(root).resolve()
    root_path.mkdir(parents=True, exist_ok=True)
    if run_id is None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        rid = safe_name(f"{stamp}_{safe_slug}")
    else:
        rid = safe_name(run_id)
    run_dir = inside(root_path, rid)
    require(not run_dir.exists(), f"运行目录已存在，不能覆盖: {rid}")
    run_dir.mkdir(parents=True, exist_ok=False)
    return rid, run_dir


@dataclass
class RunRecord:
    tool: str = "codex"
    model: str = ""
    mode: str = ""
    blind: bool = True
    created: str = field(default_factory=now)
    brief_sha256: str = ""
    materials: list[dict[str, str]] = field(default_factory=list)
    images: list[dict[str, str]] = field(default_factory=list)
    argv: list[str] = field(default_factory=list)
    status: str = "prepared"
    reason: str = ""
    started_at: str = ""
    finished_at: str = ""
    exit_code: int | None = None
    commands: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)
    report_sha256: str = ""

    def to_dict(self) -> dict[str, Any]:
        require(self.status in VALID_STATUSES, f"非法状态: {self.status}")
        data = asdict(self)
        data.pop("accepted", None)
        return data

    def save(self, run_dir: Path | str) -> Path:
        return write_json(Path(run_dir) / "run.json", self.to_dict())

    @classmethod
    def load(cls, path: Path | str) -> "RunRecord":
        p = Path(path)
        if p.is_dir():
            p = p / "run.json"
        raw = read_json(p)
        allowed = {f for f in cls.__dataclass_fields__}
        filtered = {k: v for k, v in raw.items() if k in allowed}
        return cls(**filtered)


def find_runs(root: Path | str) -> list[dict[str, Any]]:
    """Discover both new (<root>/<id>/run.json) and legacy (.research-harness/runs/<id>/receipt.json) runs."""
    root_path = Path(root).resolve()
    if not root_path.exists():
        return []
    found: dict[tuple[str, str], dict[str, Any]] = {}

    def _add_new(run_json: Path) -> None:
        run_dir = run_json.parent
        rid = run_dir.name
        data = read_json(run_json)
        key = ("new", str(run_dir))
        found[key] = {
            "id": rid,
            "layout": "new",
            "dir": str(run_dir),
            "record_path": str(run_json),
            "status": data.get("status", "unknown"),
            "data": data,
        }

    def _add_legacy(receipt_json: Path) -> None:
        run_dir = receipt_json.parent
        rid = run_dir.name
        data = read_json(receipt_json)
        key = ("legacy", str(run_dir))
        found[key] = {
            "id": rid,
            "layout": "legacy",
            "dir": str(run_dir),
            "record_path": str(receipt_json),
            "status": data.get("state", data.get("status", "unknown")),
            "data": data,
        }

    # New layout directly under root: <root>/<id>/run.json
    for rj in sorted(root_path.glob("*/run.json")):
        if rj.is_file():
            _add_new(rj)
    # Also support root itself being a run dir
    if (root_path / "run.json").is_file():
        _add_new(root_path / "run.json")

    # Legacy layout: <root>/.research-harness/runs/<id>/receipt.json
    legacy_base = root_path / ".research-harness" / "runs"
    if legacy_base.is_dir():
        for rec in sorted(legacy_base.glob("*/receipt.json")):
            if rec.is_file():
                _add_legacy(rec)
    # Flattened legacy runs (e.g. <root>/<id>/receipt.json or <root>/<session>/<id>/receipt.json)
    for pat in ("*/receipt.json", "*/*/receipt.json"):
        for rec in sorted(root_path.glob(pat)):
            if rec.is_file() and not (rec.parent / "run.json").is_file():
                _add_legacy(rec)

    return sorted(found.values(), key=lambda x: (x["id"], x["dir"]))
