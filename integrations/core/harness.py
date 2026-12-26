"""Shared harness primitives for research-max integrations (core + adapter)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import time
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


def workspace_inventory(workspace, *, resolve=inside, skip_git=False):
    """Hash the files actually present, without following directory links."""
    root = Path(workspace)
    result = {}
    for base, dirs, files in os.walk(root, followlinks=False):
        if skip_git and ".git" in dirs:
            dirs.remove(".git")
        for name in dirs:
            resolve(root, (Path(base) / name).relative_to(root).as_posix())
        for name in files:
            if skip_git and name == ".git":
                continue
            relative = (Path(base) / name).relative_to(root).as_posix()
            result[relative] = sha256_file(resolve(root, relative))
    return result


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
        # Windows denies replace while another reader holds the target without FILE_SHARE_DELETE.
        # Only retry the atomic rename, never rerun a client or a computation.
        for delay in (0.01, 0.025, 0.05, 0.1, 0.2, 0.4, None):
            try:
                os.replace(tmp_path, dest)
                break
            except PermissionError as exc:
                if delay is None or getattr(exc, "winerror", None) not in (5, 32, 33):
                    raise
                time.sleep(delay)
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
    execution_provenance: str = ""

    def to_dict(self) -> dict[str, Any]:
        require(self.status in VALID_STATUSES, f"非法状态: {self.status}")
        data = asdict(self)
        data.pop("accepted", None)
        if not self.execution_provenance:
            data.pop("execution_provenance")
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


def run_dirs(root: Path | str, run_id: str | None = None) -> list[Path]:
    """Locate direct runs, dated sessions and pre-migration Antigravity records."""
    base = Path(root).resolve()
    name = safe_name(run_id) if run_id is not None else "*"
    paths = {base} if run_id is None or base.name == run_id else set()
    for prefix in ("", "*/", ".research-harness/runs/", "*/.research-harness/runs/"):
        paths.update(base.glob(prefix + name))
    return sorted(p for p in paths if p.is_dir() and any(
        (p / f).is_file() for f in ("run.json", "receipt.json", "request.json")
    ))


def unique_run(root: Path | str, run_id: str) -> Path:
    matches = run_dirs(root, run_id)
    require(matches, f"未找到运行记录: {run_id}")
    require(len(matches) == 1, f"编号 {run_id} 不唯一，请将 --root 指向具体会话目录")
    base = Path(root).resolve()
    return matches[0] if matches[0] == base else inside(base, matches[0].relative_to(base).as_posix())


def _report_integrity(folder: Path, data: dict, status: str) -> str:
    if status != "returned":
        return "not_applicable"
    expected = data.get("report_sha256") or data.get("sha256")
    try:
        report = inside(folder, data.get("path", "REPORT.md"))
        if not report.is_file():
            return "missing"
        if not expected:
            return "unverified"
        return "ok" if sha256_file(report) == expected else "mismatch"
    except (OSError, ValueError):
        return "unreadable"


def find_runs(root: Path | str, run_id: str | None = None) -> list[dict[str, Any]]:
    """Return dispatch status and independent, current report integrity."""
    base = Path(root).resolve()
    folders = [unique_run(base, run_id)] if run_id is not None else run_dirs(base)
    records = []
    for folder in folders:
        new = (folder / "run.json").is_file()
        file = folder / ("run.json" if new else "receipt.json")
        if not file.is_file():
            continue
        data = read_json(inside(base, file.relative_to(base).as_posix()))
        status = data.get("status", "unknown") if new else data.get("state", data.get("status", "unknown"))
        records.append({
            "id": folder.name, "layout": "new" if new else "legacy",
            "dir": str(folder), "record_path": str(file), "status": status,
            "report_integrity": _report_integrity(folder, data, status), "data": data,
        })
    return sorted(records, key=lambda x: (x["id"], x["dir"]))
