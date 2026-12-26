"""Mechanical checks for public SQL. These checks never certify the science."""
from __future__ import annotations

from collections import Counter
import json
import math
import re


def spelling(sql):
    # SQLite folds ASCII case even in quoted identifiers. Exclude literals and comments.
    clean = re.sub(r"'(?:''|[^'])*'|--[^\n]*|/\*.*?\*/", " ", sql, flags=re.S)
    aliases = re.findall(r'(?i)\bas\s+(?:"([^"]+)"|`([^`]+)`|\[([^\]]+)\]|([a-z_]\w*))', clean)
    names = {next(s for s in match if s) for match in aliases}
    names |= set(re.findall(r'\b[A-Za-z]\w*_\w+\b', clean))
    seen = {}
    for name in sorted(names):
        if name.lower() in ("real", "text", "numeric", "integer", "blob"):
            continue
        other = seen.setdefault(name.lower(), name)
        if name != other:
            return f"SQLite 标识符不区分大小写，{other} 与 {name} 可能混用，请改成不同名称"
    return None


def assess(result, checks):
    """Keep untrusted output even when its shape is wrong. Return one-based row numbers."""
    header, *rows = map(json.loads, result.splitlines())
    faults = []
    columns = {s.casefold(): i for i, s in enumerate(header)}
    if len(columns) != len(header):
        faults.append("输出列重名")
    required = checks.get("required", [])
    numeric = checks.get("numeric", [])
    missing = [k for k in required + numeric if k.casefold() not in columns]
    if missing:
        faults.append("缺输出列 " + ", ".join(missing))
    expected = checks.get("rows")
    if expected is not None and len(rows) != expected:
        faults.append(f"应有 {expected} 行，实得 {len(rows)}")
    nulls, bad = Counter(), []
    for n, row in enumerate(rows, 1):
        nulls.update(h for h, x in zip(header, row) if x is None)
        if all(x is None for x in row):
            bad.append(n)
        elif not missing:
            for name in set(required + numeric):
                x = row[columns[name.casefold()]]
                if x is None or (isinstance(x, str) and not x.strip()) or (name in numeric and
                                 (type(x) not in (int, float) or not math.isfinite(x))):
                    bad.append(n)
                    break
    if bad:
        faults.append(f"{len(bad)} 行缺关键值或数值无效，首批行号 {bad[:12]}")
    if nulls and not checks.get("nullable_reason"):
        faults.append("出现 NULL，请补验或明确允许为空的理由，关键列仍须完整")
    return dict(rows=len(rows), columns=header, nulls=dict(nulls), invalid_rows=bad,
                faults=faults, accepted=False)


def check_contract(checks):
    if not isinstance(checks, dict) or set(checks) - {"required", "numeric", "rows", "nullable_reason"}:
        raise ValueError("实验检查字段不符")
    for key in ["required", "numeric"]:
        v = checks.get(key, [])
        if not isinstance(v, list) or not all(isinstance(k, str) and k.strip() for k in v):
            raise ValueError("请列出关键列名")
    if "rows" in checks and (type(checks["rows"]) is not int or checks["rows"] < 1):
        raise ValueError("输出行数必须是正整数")
    if "nullable_reason" in checks and not (isinstance(checks["nullable_reason"], str)
                                           and checks["nullable_reason"].strip()):
        raise ValueError("需要明确说明可空原因")


def materialized_retry(sql, error):
    """Only hint nonrecursive top-level CTEs. Do not rewrite expressions, joins or predicates."""
    if error not in {"MemoryError", "query_timeout", "out of memory"}:
        return None
    # Skip strings, delimited names and comments as atomic tokens, preserving all original offsets.
    lex = re.compile(r"""--[^\n]*|/\*.*?\*/|'(?:''|[^'])*'|"(?:""|[^"])*"|"""
                     r"""\[[^\]]*\]|\x60(?:\x60\x60|[^\x60])*\x60|[A-Za-z_]\w*|\S""", re.S)
    tokens = [t for t in lex.finditer(sql) if not t[0].startswith(("--", "/*"))]
    words = [t[0].lower() for t in tokens]
    if not words or words[0] != "with" or "recursive" in words:
        return None
    if any(name in words for name in ("materialized", "datetime", "time", "date", "unixepoch",
                                       "strftime", "current_time", "current_date", "current_timestamp")):
        return None
    marks = []
    pos = 1
    while pos + 3 < len(words):
        if not re.fullmatch(r"[a-z_]\w*", words[pos]):
            return None
        if words[pos+1] == "(":
            end = pos+2
            while end < len(words) and words[end] != ")":
                if not re.fullmatch(r"[a-z_]\w*|,", words[end]):
                    return None
                end += 1
            pos = end
        if words[pos+1:pos+4] != ["as", "(", "select"]:
            return None
        marks.append(tokens[pos+1].end())
        pos += 3
        depth = 1
        while pos < len(words) and depth:
            depth += (words[pos] == "(") - (words[pos] == ")")
            pos += 1
        if depth or pos >= len(words):
            return None
        if words[pos] != ",":
            break
        pos += 1
    if len(marks) < 2 or pos >= len(words) or words[pos] != "select":
        return None
    for at in reversed(marks):
        sql = sql[:at] + " MATERIALIZED" + sql[at:]
    return sql
