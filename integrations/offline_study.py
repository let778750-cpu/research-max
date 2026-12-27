"""Deterministic mock researchers on both real local JSONL adapters. Never contacts a client."""
from __future__ import annotations

import argparse
from contextlib import ExitStack
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from core.harness import digest, require, write_json
from core.study import PARTIES

HERE = Path(__file__).resolve().parent
SQL = {
    "codex": """select policy, count(*) as total, sum(returned) as received, sum(correct) as hits,
    round(1.0*sum(correct)/sum(returned), 6) as conditional,
    round(1.0*sum(correct)/count(*), 6) as overall from samples group by policy order by policy""",
    "antigravity": """with base as (
    select policy, case when returned='1' then 1 end as reply,
    case when correct='1' then 1 else 0 end as hit from samples)
    select policy,count(1),count(reply),count(case when hit=1 then 1 end),
    round(avg(case when reply=1 then hit end),6),round(avg(hit),6)
    from base group by policy order by policy""",
}


def fixture(source, variant=0, rules=None):
    source.mkdir()
    total, a, b, hits = [(15, 7, 12, 10), (17, 8, 15, 12)][variant]
    rows, expected = ["policy,number,returned,correct"], []
    for policy, replies, good in [("A", a, a), ("B", b, hits)]:
        expected.append([policy, total, replies, good, round(good / replies, 6), round(good / total, 6)])
        for index in range(total):
            rows.append(f"{policy},{index+1:03d},{int(index < replies)},{int(index < good)}")
    data = "\n".join(rows)
    docs = [
        ("rules", "rule", "规范.md", rules or "独立研究，保护原始输入，报告缺件和负结果。"),
        ("raw", "data", "请求.csv", data),
        ("previous", "source", "版本一.md", "合成规范初版\n仅讨论返回样本的正确率。"),
        ("original", "source", "版本二.md", "合成规范修订版\n表二脚注　未返回请求计入服务分母，不计成功。"),
    ]
    inputs = []
    for ref, kind, filename, text in docs:
        (source / filename).write_text(text, encoding="utf8", newline="")
        inputs.append(dict(id=ref, kind=kind, file=filename, title=filename))
    (source / "notes.md").write_text("不允许分发的私有标记", encoding="utf8")
    job = dict(question="两种策略的可靠性如何比较？", facts="每行代表一次请求，已返回的均按时。",
               scope="限合成原件和本场只读数据。允许本地 SQL，离线运行。",
               work="核对指标定义，设计可复算的比较。可修订问题。", decision="experiment",
               reason="未验证共同筛选是否改变部署判断", authorization="合成本地回归",
               mode="explore", inputs=inputs, simulation=True, participants=list(PARTIES))
    write_json(source / "task.json", job)
    return job, expected


def command(actor, root, name):
    return [sys.executable, "-B", "-X", "utf8", str(HERE / actor / "bridge.py"),
            "research", "--root", str(root), "--id", name]


def admin(actor, root, name, op, **fields):
    args = command(actor, root, name)
    with TemporaryDirectory(dir=root) as tmp:
        if op == "init":
            args += ["--init", str(root / "fixture" / "task.json")]
        elif op == "verify":
            args += ["--verify-zip"]
        else:
            file = Path(tmp) / "owner.json"
            write_json(file, dict(op=op, **fields))
            args += ["--request", str(file)]
        response = subprocess.run(args, capture_output=True, timeout=30)
        require(response.returncode == 0, response.stderr.decode("utf8", "replace"))
        return json.loads(response.stdout)


class Client:
    def __init__(self, stack, actor, root, name):
        self.p = stack.enter_context(subprocess.Popen(
            command(actor, root, name) + ["--channel"], stdin=subprocess.PIPE, stdout=subprocess.PIPE))

    def ask(self, op, fail=False, **fields):
        self.p.stdin.write((json.dumps(dict(op=op, **fields)) + "\n").encode())
        self.p.stdin.flush()
        reply = json.loads(self.p.stdout.readline())
        require(("error" in reply and not reply.get("id")) == fail, f"{op} 意外响应 {str(reply)[:240]}")
        return reply

    def read(self, ref):
        parts, offset = [], 0
        while offset is not None:
            part = self.ask("read", ref=ref, offset=offset)
            offset = part["next"]
            parts.append(part["text"])
        content = "".join(parts)
        require(digest(content.encode()) == part["sha256"], "分段传输有误")
        return content


def calculate(client, actor, expected, long_report):
    require("可靠性" in client.ask("prompt")["text"], "未收到问题")
    require("独立研究" in client.read("rules"), "规则遗漏")
    methods = client.ask("search", kind="method")["matches"]
    require(len([v for v in methods if v["ref"].endswith("/SKILL.md")]) == 7, "方法库不完整")
    client.read("methods/research-topic/SKILL.md")
    require(len(client.ask("search", q="服务分母")["matches"]) == 1, "原件检索失败")
    require(not client.ask("search", q="私有标记")["matches"], "私有资料泄漏")
    old = client.read("previous")
    original = client.read("original")
    require("正确率" in old and "未返回" in original, "未能辨别版本")
    client.read("raw")
    error = client.ask("sql", id="bad", ref="raw", design="检查字段",
                       sql="select private_" + actor + " from samples")
    require(not error["ok"] and "private_" in client.read("run:bad"), "应得到本路报错")
    result = client.ask("sql", id="solve", ref="raw", design="按策略独立汇总", sql=SQL[actor])
    require(result["ok"], "修正后仍未能执行")
    output = client.read("run:solve")
    require([json.loads(line) for line in output.splitlines()[1:]] == expected, "分母或结果错误")
    rows_sql = ("select policy,number,returned,correct from samples order by policy, number"
                if actor == "codex" else
                "select policy,number,case when returned='1' then '1' else '0' end,"
                "case when correct='1' then '1' else '0' end from samples order by 1,2")
    client.ask("sql", id="detail", ref="raw", design="恢复逐项结果和所有未返回样本", sql=rows_sql)
    individual = [json.loads(line) for line in client.read("run:detail").splitlines()[1:]]
    for key, total, got, hits, *_ in expected:
        subset = [row for row in individual if row[0] == key]
        require(len({row[1] for row in subset}) == len(subset) == total
                and sum(int(row[2]) for row in subset) == got
                and sum(int(row[3]) for row in subset) == hits, "逐项与汇总不符")
    a, b = expected
    cutoff = a[3]*(b[2]-b[3]) / (b[3]*(a[1]-a[2])-a[3]*(b[1]-b[2]))
    details = ""
    if long_report:
        # Analytical stress test of continuous delivery. All values are generated from this fixture.
        lines = ["\n<details><summary>附录　口径敏感性，4001 个权重</summary>\n",
                 "模拟脚本按汇总结果计算。权重为 0 只看已返回，权重为 1 保留全部请求。中间值只用于敏感性检查。",
                 "\n" + chr(96)*3 + "csv", "权重,A得分,B得分,差值"]
        for index in range(4001):
            w = index / 4000
            x, y = (v[3] / (v[2] + w*(v[1]-v[2])) for v in (a, b))
            lines.append(f"{w:.5f},{x:.8f},{y:.8f},{x-y:.8f}")
        details = "\n".join(lines + [chr(96)*3, "\n</details>"])
    return dict(report=(
                f"{actor} 合成答复。按已返回样本，A 为 {a[3]}/{a[2]}，B 为 {b[3]}/{b[2]}。"
                f"按全部请求，B 正确 {b[3]}/{b[1]}，高于 A 的 {a[3]}/{a[1]}。"
                f"两种策略各有 {a[1]-a[2]} 和 {b[1]-b[2]} 次没有返回。"
                "\n\n将分母写成已返回数加权重乘未返回数，分子保持正确数。"
                f"令两策略得分相等，权重约为 {cutoff:.4f}。"
                "权重低于此值时 A 排在前面，超过此值后 B 排在前面。"
                "服务承诺覆盖全部请求时，应取权重 1。") + details,
                sources=[dict(ref="original", where="表二脚注", finding="服务成功率应按所有请求计算。",
                              quote="未返回请求计入服务分母，不计成功。"),
                         dict(ref="previous", where="第 2 行", finding="初版只覆盖返回样本。")],
                comparison="两种统计口径在全部请求与返回子集上的排序相反。",
                counter="未返回机会不对称，条件正确率不能推出服务成功率。",
                limits="数据为合成样例，未测真实系统。", runs=["solve", "detail"])


def exercise(root, host, variant, rules=None):
    root.mkdir()
    _, expected = fixture(root / "fixture", variant, rules)
    name = "trial"
    admin(host, root, name, "init")
    with ExitStack() as stack:
        channels = {k: Client(stack, k, root, name) for k in PARTIES}
        for k, c in channels.items():
            c.ask("preview", fail=True)
            c.ask("read", ref="peer:1", fail=True)
            c.ask("read", ref="notes.md", fail=True)
            submission = calculate(c, k, expected, k == host)
            c.ask("submit", **submission)
            status = c.ask("status")
            require(set(status) == {"phase", "submitted", "rounds", "accepted", "simulation"},
                    "状态泄漏研究内容")
        for number, focus in enumerate(["观察结果能否推广到全部请求？", "哪种口径支持部署决策？"], 1):
            preview = admin(host, root, name, "preview")
            require(all("private_" not in text and all(k not in text for k in PARTIES)
                        for text in preview.values()), "匿名材料暴露身份或错误记录")
            admin(host, root, name, "round", focus=focus, approved=True)
            for k, c in channels.items():
                prompt = c.ask("prompt")
                require(prompt["focus"] == focus, "主持问题未独立提供")
                key = "peer:" + str(number)
                text = c.read(key)
                require(text == preview[next(p for p in PARTIES if p != k)], "交叉传递错误")
                if number == 1 and k != host:
                    require(len(text.encode()) > 120000 and "0.50000," in text and "1.00000," in text,
                            "长报告截断")
                c.ask("reply", received=digest(text.encode()),
                      reply=("请区分两项指标的适用范围。缺失样本不随机时可能改变排序。"
                             if number == 1 else "已核对原始定义。未返回仍然占用请求机会，按全体请求决策。"),
                      evidence="合成规范表二脚注和逐例重算" if k == host else "逐项核对未返回与总数",
                      change="不能把条件结论推至全部请求。" if number == 1 else "复查后维持按服务成功率选 B。")
    admin(host, root, name, "finish", conclusion="按所有请求的成功率，B 更高。",
          basis="两套查询分别按原始记录计算，两种分母下的排序相反。", disputes="不代表对实际部署的验证。")
    receipt = admin(host, root, name, "archive")
    require(admin(host, root, name, "verify")["sha256"] == receipt["sha256"], "归档校验不一致")
    return dict(host=host, simulated_participants=True, clients_called=False, public_sql_runs=4,
                failed_attempts=2, peer_rounds=2, expected_and_checked=expected, **receipt)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--rules", type=Path, help="可选，用实际共同规范替换合成规范，仅本地读取")
    args = p.parse_args()
    out = args.out.resolve()
    rules = args.rules.read_bytes().decode("utf8") if args.rules else None
    out.mkdir()
    checks = [exercise(out / name, name, n, rules) for n, name in enumerate(PARTIES)]
    write_json(out / "checks.json", checks, exclusive=True)
    print(json.dumps(checks, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
