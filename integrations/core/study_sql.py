"""Run one participant's read-only query against one uploaded CSV. No project paths."""
import csv
import io
import json
import math
import sqlite3
import sys

FUNCTIONS = frozenset("""
    abs avg cast ceil ceiling char coalesce count date datetime dense_rank exp first_value
    floor glob group_concat ifnull iif instr julianday lag last_value lead length like ln
    log log10 lower ltrim max min nullif pow power printf rank replace round row_number
    rtrim sign sqrt strftime substr substring sum time total trim typeof unixepoch upper
""".split())


def runtime(db):
    """Select tested native functions, filling only unavailable ones from stdlib."""
    functions = {"sqrt": math.sqrt, "ln": math.log, "exp": math.exp, "log": math.log10,
                 "log10": math.log10, "pow": math.pow, "power": math.pow, "ceil": math.ceil,
                 "floor": math.floor, "ceiling": math.ceil}
    fallback = []

    def wrap(fn):
        def checked(*values):
            try:
                return fn(*(float(x) for x in values))
            except (ValueError, TypeError, OverflowError):
                return None
        return checked

    for name, fn in functions.items():
        count = 2 if name in ("pow", "power") else 1
        try:
            db.execute(f"select {name}(" + ",".join(["2"] * count) + ")").fetchone()
        except sqlite3.OperationalError:
            db.create_function(name, count, wrap(fn), deterministic=True)
            fallback.append(name)
    a, b, c, d, e = db.execute("select sqrt(9), pow(2,3), ln(exp(1)), log(100), row_number() over()").fetchone()
    if not all(math.isclose(v, expected) for v, expected in zip((a,b,c,d,e), (3,8,1,2,1))):
        raise ValueError("数学函数或窗口函数自检失败")
    return dict(python=sys.version.split()[0], sqlite=sqlite3.sqlite_version, stdlib=fallback)


def authorize(action, arg1, arg2, database, trigger):
    # Recursive CTEs remain read-only, subject to the same hard heap, time and result limits.
    allowed = (action in (sqlite3.SQLITE_SELECT, sqlite3.SQLITE_RECURSIVE)
               or (action == sqlite3.SQLITE_READ and arg1 == "samples")
               # A row-count dependency on a derived CTE has no database or column.
               or (action == sqlite3.SQLITE_READ and database is None and arg2 == ""
                   and arg1 and not arg1.lower().startswith("sqlite_"))
               or (action == sqlite3.SQLITE_FUNCTION and arg2 in FUNCTIONS))
    return sqlite3.SQLITE_OK if allowed else sqlite3.SQLITE_DENY


def calculate(data, sql, metadata=None):
    records = csv.reader(io.StringIO(data, newline=""), strict=True)
    headers = next(records, [])
    if not 0 < len(headers) <= 128 or any(not h.strip() for h in headers):
        raise ValueError("CSV 缺少有效表头或超过 128 列")
    columns = ", ".join('"' + h.replace('"', '""') + '" text' for h in headers)
    db = sqlite3.connect(":memory:")
    try:
        profile = runtime(db)
        if metadata is not None:
            metadata.update(profile)
        db.execute("pragma hard_heap_limit=134217728")
        db.execute("pragma temp_store=memory")
        db.execute("create table samples (" + columns + ")")
        db.executemany("insert into samples values (" + ",".join("?" * len(headers)) + ")", records)
        db.execute("pragma query_only=on")
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH, 2_000_000)
        db.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH, 200_000)
        db.setlimit(sqlite3.SQLITE_LIMIT_ATTACHED, 0)
        touched = set()

        def audit(action, arg1, arg2, database, trigger):
            if action == sqlite3.SQLITE_READ and arg1 == "samples":
                touched.add(arg2)
            return authorize(action, arg1, arg2, database, trigger)

        db.set_authorizer(audit)
        result = db.execute(sql)
        if not touched:
            raise ValueError("查询未引用本场输入")
        if not result.description:
            raise ValueError("需要返回逐例或汇总结果的查询")
        lines = ["[" + ",".join(json.dumps(x[0], ensure_ascii=False) for x in result.description) + "]"]
        size = len(lines[0])
        for row in result:
            line = json.dumps(row, ensure_ascii=False, allow_nan=False)
            size += len(line) + 1
            if size > 4_000_000:
                raise ValueError("本次结果过大，请分批查询。未交付截断表")
            lines.append(line)
        if len(lines) < 2:
            raise ValueError("没有匹配记录，请核查样本范围")
        return "\n".join(lines) + "\n"
    finally:
        db.close()


if __name__ == "__main__":
    try:
        meta = {}
        result = calculate(**json.load(sys.stdin), metadata=meta)
        print(json.dumps({"result": result, "runtime": meta}, ensure_ascii=False))
    except (ValueError, TypeError, csv.Error, sqlite3.Error, MemoryError, OverflowError) as exc:
        print(json.dumps({"error": str(exc) or type(exc).__name__}, ensure_ascii=False))
