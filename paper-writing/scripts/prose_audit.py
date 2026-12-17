# -*- coding: utf-8 -*-
"""prose_audit.py — 正向起草期句段与综述结构诊断工具（对应 WC1—WC8）。

职责边界（三套工具按阶段单向串行，不叠加惩罚）：
- prose_audit.py（阶段 A，本工具）：起草与改稿期正向写作结构与学术句法诊断（WC1—WC8）——
  聚焦文献综述是否退化为编年作者流水账或句内多槽位伪综合、引言/段落的因果推进比、
  中文句际锚点连贯（TS）、主语前置负载、弱动词名词化、中文“的”字链、显性“被”字被动与段尾空帽。
- ai_tone_detect.py（阶段 B）：成稿冻结后的去 AI 味分级检测与语义候选抽取（对少数表层重叠项仅作遗漏兜底）。
- writing_lint.py（阶段 C）：终稿唯一交付闸门（节奏、内容守恒 parity、中文 PDF 排版 layout）。

特点：本地运行，不联网，不调用模型，不修改被检文件。
默认模式纯 Python（有 jieba 时自动启用分词增强）；环境已安装 spaCy（及可选
TextDescriptives）与对应语言模型（en_core_web_sm / zh_core_web_sm）时，可用
--deep 附加真实依存句法距离、邻接依存占比、主语偏移量与主谓距离。

用法（建议设置 PYTHONUTF8=1）：
  python scripts/prose_audit.py <稿件.md> [--lang auto|zh|en] [--section all|intro|review|method] [--json] [--deep]

退出码：0=无诊断提示；1=有改进提示（供作者/模型复核）；2=输入或路径错误。
"""
from __future__ import annotations

import argparse
import json
import math
import re
import statistics
import sys
from pathlib import Path

try:
    import jieba  # type: ignore
    _HAS_JIEBA = True
except Exception:
    _HAS_JIEBA = False

# ---- 经顶刊分层语料实证校准的诊断参考阈值（初版，随使用修正；仅作提示非硬门槛）----
ZH_AUTHOR_LEAD_WARN = 0.25      # 综述/全稿“年份+作者等”句首主语占比提示线（中文顶刊中位 ~0.10，AI 流水账 ~0.42）
EN_AUTHOR_LEAD_WARN = 0.20      # 英文顶刊中位 ~0.00
MULTI_CITE_MIN_WARN = 0.20      # 带引文句中综合引用≥2篇的比例下限提示（仅当带引文句≥6时触发）
CAUSAL_ADD_MIN_WARN = 0.80      # 因果/转折 vs 平推并列比下限提示（顶刊中位 1.1—3.7，AI 科普 ~0.50）
ZH_PRE_LEAD_WARN = 28           # 中文首分句前置负载提示长度（字）
EN_PRE_LEAD_WARN = 18           # 英文逗号前导提示长度（词）
WEAK_VERB_WARN = 1.5            # 弱动词+名词化壳每千字/千词提示线（英文顶刊 0.0）
DE_CHAIN_WARN = 0.12            # 中文连续“的…的”多层前置定语句占比提示线
TAIL_CLICHE_WARN = 0.15         # 段尾空泛总结帽占比提示线
PSEUDO_SYNTH_RATE_WARN = 0.15   # 句内 ≥3 单篇引文槽位伪综合（压缩版报菜名）占带引文句比例提示线
ZH_BEI_PASSIVE_WARN = 0.12      # 中文显性“被”字被动句占比提示线（中顶刊含受/得中位 ~9.5%，不搞零被动一刀切）
ZH_TS_MIN_WARN = 0.50           # 中文句际概念锚点接力（TS）下限提示（中顶刊全标点中位 ~0.88，仅中文启用）
ZH_SHORT_LEAD_MAX = 22          # 中文段首孤立无逗短贴签/空宣示句上限（字；真实中文论文实测 <=22 字占比 0%）
ZH_QUOTE_PER_K_WARN = 1.0       # 中文正文特指/强调引号每千字提示线（真实中文论文中位 0.00、均值 0.14）
EN_QUOTE_PER_K_WARN = 1.5       # 英文正文非引语特指引号每千词提示线（APA 7 / Nature 禁强调引号）
ZH_SV_DIST_WARN = 4.2           # --deep 中文主谓平均依存距离提示线（中顶刊中位 2.78–3.16）
EN_SV_DIST_WARN = 4.8           # --deep 英文主谓平均依存距离提示线（Nature/Science 中位 3.05）

_SPACY_CACHE: dict[str, object] = {}


def _load_spacy_deep(lang: str):
    """Lazily load spaCy (+ optional TextDescriptives) for --deep mode."""
    if lang in _SPACY_CACHE:
        return _SPACY_CACHE[lang]
    try:
        import spacy  # type: ignore
    except OSError:
        # Guard against unrelated broken host torch DLL when thinc probes torch
        sys.modules["torch"] = None  # type: ignore[assignment]
        for k in list(sys.modules):
            if k.startswith(("spacy", "thinc", "torch.")):
                sys.modules.pop(k, None)
        import spacy  # type: ignore

    mod = "zh_core_web_sm" if lang == "zh" else "en_core_web_sm"
    nlp = spacy.load(mod)
    try:
        import textdescriptives as _td  # type: ignore # noqa: F401
        if "textdescriptives/dependency_distance" not in nlp.pipe_names:
            nlp.add_pipe("textdescriptives/dependency_distance")
    except Exception:
        pass
    _SPACY_CACHE[lang] = nlp
    return nlp

ZH_STOP = set(
    "的 了 在 是 我 有 和 就 不 人 都 一 一个 上 也 很 到 说 要 去 你 会 着 没有 看 好 自己 这 那 为 与 及 或 等 其 之 中 对 从 以 将 把 被 由 可 能 所 而 且 但 并 则 于 若 如 当 时 下 后 前 内 外 各 该 此 这些 那些 可以 能够 需要 必须 进行 实现 开展 提供 具有".split()
)
EN_STOP = set(
    "the a an of to in and or for on with by at from as is are was were be been being that this these those it its we our they their which who whom whose can could may might will would should shall do does did have has had not no but if then than so such also into over under between through during before after above below more most less least very only just both each either neither all any some other another".split()
)

ZH_AUTHOR_LEAD_RE = re.compile(
    r"^(?:"
    r"(?:早在\s*)?(?:\d{4}\s*年[，,]?\s*)(?:[^\n，。]{0,12}[，,]?\s*)?(?:[A-Z][A-Za-z\-]+|[\u4e00-\u9fff]{2,4})"
    r"|(?:同年[，,]?\s*)(?:[A-Z][A-Za-z\-]+|[\u4e00-\u9fff]{2,4})"
    r"|(?:[A-Z][A-Za-z\-]+(?:\s*(?:和|与|及|and)\s*[A-Z][A-Za-z\-]+)?|[\u4e00-\u9fff]{2,3})等(?:在|于|针对|面向|提出|采用|利用|以|将|通过|基于|报告|比较|分析|发表|为此|则)"
    r"|(?:[A-Z][A-Za-z\-]+\s*(?:和|与|及|and)\s*[A-Z][A-Za-z\-]+)(?:在|于|用|针对|提出|采用|利用|以|将|通过|基于)"
    r")"
)
EN_AUTHOR_LEAD_RE = re.compile(
    r"^(?:In\s+\d{4},?\s+)?(?:[A-Z][a-zA-Z\-]+(?:\s+(?:and|&)\s+[A-Z][a-zA-Z\-]+|\s+et\s+al\.?))\s*(?:\(\d{4}\)|\[\d+\])?"
)

ZH_CITE_RE = re.compile(r"(?:\$\^\{)?[\[［](\d+(?:\s*[-–—,，]\s*\d+)*)[\]］](?:\}\$)?")
EN_CITE_RE = re.compile(r"\[([^\]]*\d[^\]]*)\]|\([A-Z][a-zA-Z\-]+(?:\s+et\s+al\.?)?,?\s*\d{4}[^)]*\)|\((?:19|20)\d{2}[a-z]?(?:;\s*(?:19|20)\d{2}[a-z]?)*\)")

ZH_CAUSAL = re.compile(r"因此|因而|从而|致使|导致|使得|由于|因为|可见|由此|然而|但是|但|不过|反之|相比之下|相反|尽管|虽然|除非|否则")
ZH_ADDITIVE = re.compile(r"同时|此外|另外|并且|而且|还须|还要|还需|以及|亦|同样")
EN_CAUSAL = re.compile(r"\b(therefore|thus|hence|consequently|because|since|however|yet|although|though|whereas|while|instead|conversely|in contrast|by contrast|despite|unless)\b", re.I)
EN_ADDITIVE = re.compile(r"\b(furthermore|moreover|additionally|in addition|also|besides|likewise|similarly)\b", re.I)

ZH_WEAK_VERB_NOM = re.compile(
    r"对[^，。；]{2,18}(?:进行|开展|实施|作出)|(?:进行|开展)[^，。；]{1,10}(?:分析|研究|探讨|评估|优化|验证|对比)|"
    r"实现(?:了)?[^，。；]{1,14}(?:提升|提高|优化|改善|融合|协同)|具有(?:较强|重要|良好|一定)?的?[^，。；]{1,10}(?:能力|价值|意义|前景|作用)|"
    r"有助于(?:明确|辨明|提高|提升|改善|促进)|能够(?:有效|很好地)?(?:反映|说明|解释|揭示)|可以解释[^，。；]{2,16}为何|"
    r"为[^，。；]{2,16}提供(?:了)?(?:参考|依据|支撑|基础|保障|参照)"
)
EN_WEAK_VERB_NOM = re.compile(
    r"\b(?:perform|conduct|carry out|undertake)\s+(?:an?|the)\s+\w+(?:tion|ment|sis|ing)\b|"
    r"\b(?:achieve|obtain|attain)\s+(?:an?|the)\s+(?:improvement|enhancement|reduction|increase)\b|"
    r"\bplay\s+(?:an?\s+)?(?:important|key|crucial|vital)\s+role\b|"
    r"\bit\s+is\s+(?:worth\s+noting|important\s+to\s+note|widely\s+recognized)\s+that\b",
    re.I,
)
ZH_DE_CHAIN = re.compile(r"的[^，。；]{1,10}的")
ZH_TAIL_CLICHE = re.compile(r"(?:提供了?(?:参考|依据|支撑|基础|参照)|具有重要(?:理论)?意义|还取决于|仍取决于|值得(?:进一步)?研究|成为[^，。；]{2,12}的?(?:难点|关键))[。！]?$")
ZH_PREAMBLE_SHELL = re.compile(r"^(?:对于|对|就|在|当|若|如果|针对|面向|随着|关于|围绕|基于)[^，。；]{14,45}[，,]")
ZH_EXPLICIT_BEI = re.compile(r"被(?![动试测控积除告害迫])")
ZH_PROSE_SLASH_RE = re.compile(r"([\u4e00-\u9fff]{1,6})\s*[/／]\s*([\u4e00-\u9fff]{1,6})")
ZH_UNIT_DENOM = set("秒 分 时 日 天 月 年 次 句 段 页 帧 步 轮 词 字 米 厘米 毫米 千米 克 千克 吨 升 毫升 瓦 千瓦 焦 赫兹 字节 比特 人 户 台 套 件 个 项 篇 组 折".split())
ZH_UNIT_NUMER = set("次 帧 步 轮 词 字 米 厘米 毫米 千米 克 千克 吨 元 万元 升 毫升 瓦 千瓦 焦 赫兹 字节 比特 人 个 项 篇 组 千字 千词".split())
EN_PROSE_SLASH_RE = re.compile(r"\b(?:and/or|[A-Za-z]{3,16}/[A-Za-z]{3,16})\b", re.I)
EN_SLASH_ALLOW = {"tcp/ip", "http/https", "deg/sec", "rad/sec", "bit/sec", "pix/deg", "obs/day", "km/hr", "min/max"}
ZH_QUOTE_RE = re.compile(r"(?:“([^”\n]{1,36})”|「([^」\n]{1,36})」)")
EN_QUOTE_RE = re.compile(r'(?:“([^”\n]{1,40})”|"([^"\n]{1,40})")')
ZH_DIRECT_QUOTE_PREFIX = re.compile(r"(?:指出|认为|表示|写道|提出|强调|规定|定义为|原文为|说)[：:,，]?\s*$")
EN_DIRECT_QUOTE_PREFIX = re.compile(r"\b(?:stated|wrote|noted|argued|defined|said|remarked|observed)[,:]?\s*$", re.I)
ZH_PAREN_RE = re.compile(r"（([^（）\n]+)）")
EN_PAREN_RE = re.compile(r"\(([^()\n]+)\)")
NESTED_PAREN_RE = re.compile(r"（[^）\n]*[（(]|\([^)\n]*[（(]")
ZH_PAREN_ALLOW_RE = re.compile(
    r"^(?:[A-Za-z][A-Za-z0-9\s\-–,/&.+]{1,60}"
    r"|(?:见|如)?(?:图|表|式|节|章|附录|文献|算法)\s*[\dA-Za-z.\-–]+"
    r"|(?:MATH|[npPNrRFtχ]\s*[=<>≤≥±]|CI|SD|IQR|RMSE|MAE)[^）]{0,30})$"
)
EN_PAREN_ALLOW_RE = re.compile(
    r"(?:\b(?:19|20)\d{2}[a-z]?\b|\bet\s+al\.|\b(?:Fig|Figs|Table|Tab|Eq|Eqs|Sec|Section|Appendix|Alg)\b"
    r"|\b[npPNrRFt]\s*[=<>≤≥]|CI\b|SD\b|MATH)",
    re.I,
)
ZH_CJK_SPACE_RE = re.compile(r"(?:[\u4e00-\u9fff][ \t]+(?=[A-Za-z0-9])|(?<=[A-Za-z0-9])[ \t]+[\u4e00-\u9fff])")
ZH_NUM_UNIT_OR_REF_ALLOW = re.compile(
    r"(?:(?:图|表|式|第|节|章|附录|算法|模型|步骤|场景|阶段|任务|路线|方案|样例|节点)\s+\d+"
    r"|\d+(?:\.\d+)?\s+(?:km/s|m/s|mm/s|cm/s|m/s2|km|mm|cm|nm|μm|um|ms|ns|μs|us|min|hr|Hz|kHz|MHz|GHz|kg|mg|kW|MW|mW|kWh|Wh|dB|dBm|bps|kbps|Mbps|Gbps|KB|MB|GB|TB|K|℃|°C|Pa|kPa|MPa|GPa|rad|deg|sr|lm|lx|mol|V|mV|kV|A|mA|Ω|N|kN|J|kJ|W|s|h|m|g|L|mL)\b)",
    re.I,
)
ZH_ENG_REPORT_JARGON_RE = re.compile(
    r"(?:校验底座|技术底座|能力底座|物理插槽|白盒机制|白盒协同|白盒架构|补丁级别|四级补丁|"
    r"履约账本|资源账本|异步反馈对账|独立校验核定|守门|门禁|盲测|落盘|覆写|回写|"
    r"停服|脱管|兜底|硬编码|静态写死|写死|锁死|冻结锁定|未复核|待补|本地文件|本机文件|"
    r"一刀切|分水岭)"
)
ZH_BARE_PROC_SENT_RE = re.compile(
    r"^(?:(?:首先|其次|再次|随后|接着|继而|然后|最后|在此基础上)[，,]?\s*)?"
    r"(?:提取|读取|拉取|加载|扫描|遍历|核减|扣减|锁定|冻结|解锁|剔除|筛除|过滤|"
    r"校验|判别|触发|调用|拼装|封装|写入|覆写|输出|返回|提交|回退|切换|重算)"
    r"(?!.{0,4}(?:阶段|过程|机制|方法|模型|规则|策略|算法|问题|能力|模块|条件|准则|指标|约束|层|率|度|性))"
    r"[^。！？；\n]{3,}"
)
ZH_BARE_PROC_CLAUSE_RE = re.compile(
    r"[，,；;]\s*(?:再|随后|接着|继而|然后|并|最后)?\s*"
    r"(?:提取|读取|拉取|加载|扫描|遍历|核减|扣减|锁定|冻结|解锁|剔除|筛除|过滤|"
    r"校验|判别|触发|调用|拼装|封装|写入|覆写|输出|返回|提交|回退|切换|重算|落盘|入库)"
)
ZH_EQ_CRUTCH_RE = re.compile(
    r"(?:(?:按|由|据|依|根据|结合|代入|联立|引入|利用|采用|通过)\s*式\s*[（(]?\s*\d+\s*[-–.]\s*\d+\s*[)）]?"
    r"|[\u4e00-\u9fff]{2,10}[（(]\s*式\s*[（(]?\s*\d+\s*[-–.]\s*\d+\s*[)）]?\s*[)）])"
)
ZH_SEC_STITCH_RE = re.compile(
    r"(?:(?:具体|详细|详情)?(?:内容|推导|定义|过程|设计)?(?:请)?(?:参见|详见|具体见)\s*第\s*\d+(?:\.\d+)*\s*[章节]"
    r"|如第\s*\d+(?:\.\d+)*\s*[章节]所述"
    r"|与前(?:文|述|面)\s*(?:第\s*)?\d+\.\d+\s*(?:节)?相?(?:联系|呼应|对应))"
)
ZH_INLINE_BOLD_RE = re.compile(r"\*\*([^*]*[\u4e00-\u9fff][^*]*)\*\*")
ZH_FIRST_SINGULAR_RE = re.compile(r"(?<![自忘大真小你他她它])我(?![们国校所院系部党军省市方])")


def detect_lang(text: str) -> str:
    zh = len(re.findall(r"[\u4e00-\u9fff]", text))
    en = len(re.findall(r"[A-Za-z]", text))
    return "zh" if zh >= en * 0.25 else "en"


def extract_body_paragraphs(text: str, section_filter: str = "all") -> list[tuple[int, str]]:
    """Return list of (start_line_1based, cleaned_paragraph) excluding code/math/tables/refs."""
    lines = text.splitlines()
    out: list[tuple[int, str]] = []
    in_code = False
    in_math = False
    in_refs = False
    cur_sec_match = section_filter == "all"
    buf: list[str] = []
    buf_start = 1

    def flush():
        nonlocal buf
        if buf and cur_sec_match and not in_refs:
            joined = re.sub(r"\s+", " ", " ".join(buf)).strip()
            # Strip inline math for syntax counting
            cleaned = re.sub(r"\$[^$\n]+\$", " MATH ", joined)
            if len(cleaned) >= 20:
                out.append((buf_start, cleaned))
        buf = []

    for idx, raw in enumerate(lines, 1):
        s = raw.strip()
        if s.startswith("```"):
            flush()
            in_code = not in_code
            continue
        if in_code:
            continue
        if s.startswith("$$"):
            flush()
            in_math = not in_math
            continue
        if in_math:
            continue
        if s.startswith("#"):
            flush()
            hl = s.lower()
            if any(k in hl for k in ("参考文献", "references", "bibliography")):
                in_refs = True
                continue
            in_refs = False
            if section_filter == "all":
                cur_sec_match = True
            elif section_filter == "intro":
                cur_sec_match = any(k in hl for k in ("引言", "绪论", "选题背景", "选题意义", "introduction"))
            elif section_filter == "review":
                cur_sec_match = any(k in hl for k in ("研究现状", "文献综述", "相关工作", "related work", "literature"))
            elif section_filter == "method":
                cur_sec_match = any(
                    k in hl
                    for k in ("研究方案", "技术路线", "方法", "原理", "架构", "建模", "评价", "method", "approach", "framework", "formulation", "design")
                )
            continue
        if not s or s.startswith(("|", "![", ">", "<!--", "---")) or re.match(r"^\*\*[^*]+\*\*$|^表\s*\d|^图\s*\d", s):
            flush()
            continue
        if not buf:
            buf_start = idx
        buf.append(s)
    flush()
    return out


def split_sentences(para: str, lang: str) -> list[str]:
    if lang == "zh":
        raw = re.split(r"(?<=[。！？；])\s*", para)
    else:
        safe = re.sub(r"\b(et al|Fig|Figs|Eq|Eqs|Tab|Sec|Ref|Refs|e\.g|i\.e|vs|Dr|Prof|No)\.", r"\1<DOT>", para)
        safe = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", safe)
        raw = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\[])", safe)
        raw = [s.replace("<DOT>", ".") for s in raw]
    return [s.strip() for s in raw if len(s.strip()) >= (8 if lang == "zh" else 20)]


def content_tokens(sent: str, lang: str) -> list[str]:
    if lang == "zh":
        if _HAS_JIEBA:
            toks = [w.strip() for w in jieba.lcut(sent) if re.fullmatch(r"[\u4e00-\u9fff]{2,}|[A-Za-z][A-Za-z0-9\-]{1,}", w.strip())]
        else:
            # Pure-Python 2-gram fallback when jieba is absent
            toks = re.findall(r"[\u4e00-\u9fff]{2}|[A-Za-z][A-Za-z0-9\-]{1,}", sent)
        return [t.lower() for t in toks if t not in ZH_STOP]
    toks = re.findall(r"[A-Za-z][A-Za-z\-]{2,}", sent.lower())
    return [t for t in toks if t not in EN_STOP]


def count_citations(sent: str, lang: str) -> int:
    if lang == "zh":
        n = 0
        for m in ZH_CITE_RE.finditer(sent):
            for p in re.split(r"[,，]", m.group(1)):
                p = p.strip()
                if re.search(r"[-–—]", p):
                    ab = re.split(r"[-–—]", p)
                    n += max(1, int(ab[1]) - int(ab[0]) + 1) if len(ab) == 2 and ab[0].isdigit() and ab[1].isdigit() else 2
                elif p.isdigit():
                    n += 1
        return n
    n = 0
    for m in EN_CITE_RE.finditer(sent):
        raw = m.group(0)
        if raw.startswith("["):
            for p in re.split(r"[,;]", raw[1:-1]):
                p = p.strip()
                if re.fullmatch(r"\d+\s*[-–]\s*\d+", p):
                    a, b = [int(x) for x in re.split(r"[-–]", p)]
                    n += max(1, b - a + 1)
                elif re.search(r"\d+", p):
                    n += 1
        else:
            n += len(re.findall(r"\b(?:19|20)\d{2}\b", raw)) or 1
    return n


def analyze_cite_slots(sent: str, lang: str) -> tuple[int, bool]:
    """Return (n_slots, is_pseudo_synthesis) for a sentence.

    A slot is a distinct citation location (adjacent brackets like [1][2] merge into 1 slot).
    Pseudo-synthesis flags sentences jamming >=3 single-reference method clauses into one sentence
    (distinguished from compact multi-ref concept lists like Nature's 'bio[1-3], chem[4-6]').
    """
    cite_re = ZH_CITE_RE if lang == "zh" else EN_CITE_RE
    matches = list(cite_re.finditer(sent))
    if not matches:
        return 0, False
    slots: list[tuple[int, int, str]] = []
    for m in matches:
        if slots and m.start() - slots[-1][1] <= 3:
            slots[-1] = (slots[-1][0], m.end(), sent[slots[-1][0] : m.end()])
        else:
            slots.append((m.start(), m.end(), m.group(0)))
    n_slots = len(slots)
    if n_slots < 3:
        return n_slots, False
    single_ref_slots = sum(1 for _, _, txt in slots if count_citations(txt, lang) == 1)
    gaps = []
    for i in range(n_slots - 1):
        between = sent[slots[i][1] : slots[i + 1][0]]
        gap_len = len(re.sub(r"[\s，,、；;]", "", between)) if lang == "zh" else len(re.findall(r"\b\w+\b", between))
        gaps.append(gap_len)
    avg_gap = statistics.mean(gaps) if gaps else 0.0
    is_pseudo = single_ref_slots >= 3 and avg_gap >= (9 if lang == "zh" else 4)
    return n_slots, is_pseudo


def extract_single_cite_key(sent: str, lang: str) -> str | None:
    """If sentence has exactly 1 citation slot referencing a single work, return its normalized key."""
    cite_re = ZH_CITE_RE if lang == "zh" else EN_CITE_RE
    matches = list(cite_re.finditer(sent))
    if not matches:
        return None
    slots: list[tuple[int, int, str]] = []
    for m in matches:
        if slots and m.start() - slots[-1][1] <= 3:
            slots[-1] = (slots[-1][0], m.end(), sent[slots[-1][0] : m.end()])
        else:
            slots.append((m.start(), m.end(), m.group(0)))
    if len(slots) != 1:
        return None
    raw = slots[0][2]
    if count_citations(raw, lang) != 1:
        return None
    # Exclude explicit sub-locators like [1, Eq. 3] or [1, pp. 5-8]
    if re.search(r"(?:eq\.|fig\.|tab\.|sec\.|th\.|p\.|pp\.|定理|式|页|节)", raw, re.I):
        return None
    return re.sub(r"[\s$\^\{\}\[\]［］()]", "", raw).lower()


def compute_mtld(tokens: list[str], threshold: float = 0.72) -> float:
    if len(tokens) < 30:
        return 0.0

    def _pass(seq: list[str]) -> float:
        factors, types, cnt = 0.0, set(), 0
        for t in seq:
            types.add(t)
            cnt += 1
            if len(types) / cnt <= threshold:
                factors += 1.0
                types.clear()
                cnt = 0
        if cnt > 0:
            factors += (1.0 - len(types) / cnt) / (1.0 - threshold)
        return len(seq) / factors if factors > 0 else float(len(seq))

    return round((_pass(tokens) + _pass(list(reversed(tokens)))) / 2.0, 1)


def audit_text(text: str, lang: str = "auto", section: str = "all", deep: bool = False) -> dict:
    if lang == "auto":
        lang = detect_lang(text)
    para_items = extract_body_paragraphs(text, section_filter=section)
    if not para_items:
        return {"lang": lang, "section": section, "paras": 0, "sents": 0, "findings": [], "status": "空正文"}

    sent_records: list[tuple[int, str]] = []
    para_sent_lists: list[list[str]] = []
    para_sent_records: list[tuple[int, list[str]]] = []
    for ln, p in para_items:
        ss = split_sentences(p, lang)
        if ss:
            para_sent_lists.append(ss)
            para_sent_records.append((ln, ss))
            for s in ss:
                sent_records.append((ln, s))

    full_body = "\n".join(p for _, p in para_items)
    units = len(re.sub(r"\s+", "", full_body)) if lang == "zh" else len(re.findall(r"\b\w+\b", full_body))
    scale = max(units / 1000.0, 0.1)

    auth_re = ZH_AUTHOR_LEAD_RE if lang == "zh" else EN_AUTHOR_LEAD_RE
    weak_re = ZH_WEAK_VERB_NOM if lang == "zh" else EN_WEAK_VERB_NOM
    causal_re = ZH_CAUSAL if lang == "zh" else EN_CAUSAL
    add_re = ZH_ADDITIVE if lang == "zh" else EN_ADDITIVE

    auth_hits = [(ln, s[:65]) for ln, s in sent_records if auth_re.match(s)]
    cite_counts = [count_citations(s, lang) for _, s in sent_records]
    cited_sents = [c for c in cite_counts if c > 0]
    multi_cites = [c for c in cited_sents if c >= 2]
    slot_info = [(ln, s, *analyze_cite_slots(s, lang)) for ln, s in sent_records]
    ge3_slot_sents = [ln for ln, _, ns, _ in slot_info if ns >= 3]
    pseudo_synth_hits = [(ln, ns, s[:75]) for ln, s, ns, ps in slot_info if ps]
    bei_hits = [(ln, s[:70]) for ln, s in sent_records if lang == "zh" and ZH_EXPLICIT_BEI.search(s)]

    weak_hits = []
    for ln, s in sent_records:
        for m in weak_re.finditer(s):
            weak_hits.append((ln, m.group(0), s[:70]))

    heavy_pre_hits = []
    pre_loads = []
    for ln, s in sent_records:
        has_comma = ("，" in s or "," in s) if lang == "zh" else ("," in s or ";" in s)
        lead = re.split(r"[，,]" if lang == "zh" else r"[,;]", s)[0]
        llen = len(re.sub(r"\s+", "", lead)) if lang == "zh" else len(re.findall(r"\b\w+\b", lead))
        if has_comma:
            pre_loads.append(llen)
            if lang == "zh" and (llen > ZH_PRE_LEAD_WARN or ZH_PREAMBLE_SHELL.match(s)):
                heavy_pre_hits.append((ln, llen, lead[:45]))
            elif lang == "en" and llen > EN_PRE_LEAD_WARN:
                heavy_pre_hits.append((ln, llen, lead[:65]))

    de_hits = [(ln, s[:70]) for ln, s in sent_records if lang == "zh" and ZH_DE_CHAIN.search(s)]
    tail_hits = [(ln, p[-45:]) for ln, p in para_items if lang == "zh" and ZH_TAIL_CLICHE.search(p.strip())]

    # Strip inline code, URLs, and bibliographic doc-type tags before slash scan
    def _strip_non_prose_slashes(s: str) -> str:
        s = re.sub(r"`[^`]+`", " ", s)
        s = re.sub(r"https?://\S+|www\.\S+|doi:\s*\S+", " ", s, flags=re.I)
        s = re.sub(r"\[[A-Z]{1,3}/[A-Z]{2,3}\]", " ", s)
        return s

    prose_slash_hits: list[tuple[int, str, str]] = []
    for ln, s in sent_records:
        sc = _strip_non_prose_slashes(s)
        if lang == "zh":
            for m in ZH_PROSE_SLASH_RE.finditer(sc):
                left, right = m.group(1), m.group(2)
                if right in ZH_UNIT_DENOM or (len(left) <= 2 and left in ZH_UNIT_NUMER and right in ZH_UNIT_DENOM):
                    continue
                if left[-1] in ZH_UNIT_NUMER and right[0] in ZH_UNIT_DENOM and len(right) <= 2:
                    continue
                prose_slash_hits.append((ln, m.group(0), s[:70]))
        else:
            for m in EN_PROSE_SLASH_RE.finditer(sc):
                tok = m.group(0)
                if tok.lower() in EN_SLASH_ALLOW:
                    continue
                prose_slash_hits.append((ln, tok, s[:70]))

    # Scare / emphasis quotes in body prose (excluding direct quotes & inline code)
    scare_quote_hits: list[tuple[int, str, str]] = []
    quote_term_counts: dict[str, int] = {}
    q_re = ZH_QUOTE_RE if lang == "zh" else EN_QUOTE_RE
    dq_re = ZH_DIRECT_QUOTE_PREFIX if lang == "zh" else EN_DIRECT_QUOTE_PREFIX
    for ln, s in sent_records:
        sc = re.sub(r"`[^`]+`", " ", s)
        for m in q_re.finditer(sc):
            inner = (m.group(1) or m.group(2) or "").strip()
            if not inner:
                continue
            prefix = sc[max(0, m.start() - 18) : m.start()]
            # Skip genuine direct quotations or long verbatim sentences ending with sentence punctuation
            if dq_re.search(prefix) or (len(inner) >= 20 and inner[-1] in "。！？.!?"):
                continue
            scare_quote_hits.append((ln, inner, s[:70]))
            norm_q = re.sub(r"\s+", "", inner).lower()
            quote_term_counts[norm_q] = quote_term_counts.get(norm_q, 0) + 1
    repeated_quoted_terms = [k for k, v in quote_term_counts.items() if v >= 2]
    quote_per_k = round(len(scare_quote_hits) / scale, 2)

    # Explanatory parenthetical asides & nested parentheses (excluding acronym defs, citations, stats, fig/eq refs)
    paren_aside_hits: list[tuple[int, str, str]] = []
    nested_paren_hits: list[tuple[int, str]] = []
    for ln, s in sent_records:
        sc = re.sub(r"`[^`]+`", " ", s)
        if NESTED_PAREN_RE.search(sc):
            nested_paren_hits.append((ln, s[:75]))
        if lang == "zh":
            for m in ZH_PAREN_RE.finditer(sc):
                inner = m.group(1).strip()
                if not inner or ZH_PAREN_ALLOW_RE.match(inner):
                    continue
                # Long explanatory aside (>=10 CJK chars or contains clause punctuation)
                zh_in = len(re.findall(r"[\u4e00-\u9fff]", inner))
                if zh_in >= 10 or (zh_in >= 6 and re.search(r"[，,；;：:]", inner)):
                    paren_aside_hits.append((ln, inner[:32], s[:70]))
        else:
            for m in EN_PAREN_RE.finditer(sc):
                inner = m.group(1).strip()
                if not inner or EN_PAREN_ALLOW_RE.search(inner):
                    continue
                w_in = len(re.findall(r"\b\w+\b", inner))
                if w_in >= 8:
                    paren_aside_hits.append((ln, inner[:40], s[:70]))

    # Extra spaces between CJK characters and Latin letters/digits (ZH formal prose)
    zh_cjk_space_hits: list[tuple[int, str]] = []
    if lang == "zh":
        for ln, s in sent_records:
            # Strip inline code, URLs, MATH placeholders, and legal num+unit / Fig+num patterns
            sc = re.sub(r"`[^`]+`|https?://\S+|MATH", "", s)
            sc = ZH_NUM_UNIT_OR_REF_ALLOW.sub("", sc)
            # Also exclude spaces around citation brackets like [1]
            sc = re.sub(r"\s*\[[^\]]+\]\s*", "", sc)
            for m in ZH_CJK_SPACE_RE.finditer(sc):
                ctx = sc[max(0, m.start() - 6) : min(len(sc), m.end() + 8)].strip()
                zh_cjk_space_hits.append((ln, ctx))

    # Paragraph-opening isolated short stub / empty announcement sentence (ZH)
    short_lead_hits: list[tuple[int, int, str]] = []
    eng_jargon_hits: list[tuple[int, str, str]] = []
    bare_proc_hits: list[tuple[int, str]] = []
    eq_crutch_hits: list[tuple[int, str, str]] = []
    sec_stitch_hits: list[tuple[int, str, str]] = []
    inline_bold_hits: list[tuple[int, str]] = []
    self_pronoun_counts: dict[str, int] = {}
    first_singular_hits: list[tuple[int, str]] = []
    if lang == "zh":
        for ln, ss in para_sent_records:
            if len(ss) >= 2:
                s0 = ss[0].strip()
                s0_clean = re.sub(r"\s+", "", s0)
                if len(s0_clean) <= ZH_SHORT_LEAD_MAX and not re.search(r"[，,；;：:]", s0_clean):
                    short_lead_hits.append((ln, len(s0_clean), s0))
        for ln, s in sent_records:
            s_nocode = re.sub(r"`[^`]+`|https?://\S+", "", s)
            s_noquote = ZH_QUOTE_RE.sub("", s_nocode)
            for m in ZH_ENG_REPORT_JARGON_RE.finditer(s_noquote):
                eng_jargon_hits.append((ln, m.group(0), s[:68]))
            s_trim = re.sub(r"^(?:[-*+]|\d+[.、）)]|[（(]\d+[）)])\s*", "", s_nocode.strip())
            if "：" not in s_trim[:18] and ZH_BARE_PROC_SENT_RE.match(s_trim) and ZH_BARE_PROC_CLAUSE_RE.search(s_trim):
                bare_proc_hits.append((ln, s_trim[:68]))
            for m in ZH_EQ_CRUTCH_RE.finditer(s_nocode):
                eq_crutch_hits.append((ln, m.group(0), s[:68]))
            for m in ZH_SEC_STITCH_RE.finditer(s_noquote):
                sec_stitch_hits.append((ln, m.group(0), s[:68]))
            s_noboldlead = re.sub(r"^(?:[-*+]|\d+[.、）)]|[（(]\d+[）)])\s*\*\*[^*]{1,20}\*\*[：:]?", "", s_nocode.strip())
            for m in ZH_INLINE_BOLD_RE.finditer(s_noboldlead):
                inline_bold_hits.append((ln, m.group(1)[:24]))
            for pron in ("本文", "本研究", "本课题"):
                c = s_noquote.count(pron)
                if c:
                    self_pronoun_counts[pron] = self_pronoun_counts.get(pron, 0) + c
            for m in ZH_FIRST_SINGULAR_RE.finditer(s_noquote):
                ctx = s_noquote[max(0, m.start() - 6) : min(len(s_noquote), m.end() + 8)]
                first_singular_hits.append((ln, ctx))

    # Consecutive sentences in the same paragraph repeating the exact same single citation
    consec_cite_hits: list[tuple[int, str, str]] = []
    for ln, ss in para_sent_records:
        keys = [extract_single_cite_key(s, lang) for s in ss]
        for i in range(len(ss) - 1):
            if keys[i] and keys[i] == keys[i + 1]:
                consec_cite_hits.append((ln, keys[i], f"{ss[i][:32]}… → {ss[i + 1][:32]}…"))

    # Topic-Stress continuity
    ts_hits, ts_pairs = 0, 0
    for ss in para_sent_lists:
        tlists = [content_tokens(s, lang) for s in ss]
        for i in range(len(ss) - 1):
            t1, t2 = tlists[i], tlists[i + 1]
            if t1 and t2:
                ts_pairs += 1
                if set(t1) & set(t2[: max(2, math.ceil(len(t2) * 0.45))]):
                    ts_hits += 1

    n_causal = len(causal_re.findall(full_body))
    n_add = len(add_re.findall(full_body))
    c_to_a = round(n_causal / max(n_add, 1), 2)
    auth_ratio = round(len(auth_hits) / len(sent_records), 3)
    multi_ratio = round(len(multi_cites) / max(len(cited_sents), 1), 3) if cited_sents else None
    weak_per_k = round(len(weak_hits) / scale, 2)
    de_ratio = round(len(de_hits) / len(sent_records), 3) if lang == "zh" else 0.0
    tail_ratio = round(len(tail_hits) / len(para_items), 3) if lang == "zh" else 0.0
    ge3_slot_rate = round(len(ge3_slot_sents) / max(len(cited_sents), 1), 3) if cited_sents else 0.0
    pseudo_synth_rate = round(len(pseudo_synth_hits) / max(len(cited_sents), 1), 3) if cited_sents else 0.0
    bei_ratio = round(len(bei_hits) / len(sent_records), 3) if lang == "zh" else 0.0
    ts_rate = round(ts_hits / max(ts_pairs, 1), 3) if ts_pairs else 1.0
    p90_pre = sorted(pre_loads)[int(0.9 * (len(pre_loads) - 1))] if pre_loads else 0
    all_content = [t for _, s in sent_records for t in content_tokens(s, lang)]
    mtld = compute_mtld(all_content)

    metrics = {
        "units": units,
        "paras": len(para_items),
        "sents": len(sent_records),
        "author_lead_ratio": auth_ratio,
        "cited_sents": len(cited_sents),
        "multi_cite_ratio": multi_ratio,
        "ge3_slot_rate": ge3_slot_rate,
        "pseudo_synth_hits": len(pseudo_synth_hits),
        "consec_same_cite_hits": len(consec_cite_hits),
        "short_para_lead_hits": len(short_lead_hits),
        "causal_to_additive": c_to_a,
        "pre_lead_p90": p90_pre,
        "weak_verb_per_k": weak_per_k,
        "de_chain_rate": de_ratio,
        "zh_bei_passive_rate": bei_ratio,
        "prose_slash_hits": len(prose_slash_hits),
        "scare_quote_hits": len(scare_quote_hits),
        "scare_quote_per_k": quote_per_k,
        "paren_aside_hits": len(paren_aside_hits),
        "nested_paren_hits": len(nested_paren_hits),
        "zh_cjk_space_hits": len(zh_cjk_space_hits),
        "eng_report_jargon_hits": len(eng_jargon_hits),
        "bare_proc_sent_hits": len(bare_proc_hits),
        "eq_crutch_hits": len(eq_crutch_hits),
        "sec_stitch_hits": len(sec_stitch_hits),
        "inline_bold_hits": len(inline_bold_hits),
        "self_pronouns": self_pronoun_counts,
        "tail_cliche_rate": tail_ratio,
        "topic_stress_rate": ts_rate,
        "mtld_content": mtld,
    }

    if deep:
        try:
            nlp = _load_spacy_deep(lang)
            doc = nlp("\n".join(p for _, p in para_items[:25]))
            dists = [abs(tok.i - tok.head.i) for tok in doc if tok.dep_ != "ROOT" and not tok.is_punct]
            subj_offsets: list[int] = []
            subj_verb_dists: list[int] = []
            max_deps_per_sent: list[int] = []
            total_spacy_sents = 0
            no_subj_sents = 0
            for sent in doc.sents:
                if len([t for t in sent if not t.is_punct and not t.is_space]) < 4:
                    continue
                total_spacy_sents += 1
                s_deps = [abs(t.i - t.head.i) for t in sent if t.dep_ != "ROOT" and not t.is_punct]
                if s_deps:
                    max_deps_per_sent.append(max(s_deps))
                found_subj = False
                for tok in sent:
                    if tok.dep_ in ("nsubj", "nsubjpass"):
                        if not found_subj:
                            subj_offsets.append(tok.i - sent.start)
                            found_subj = True
                        subj_verb_dists.append(abs(tok.i - tok.head.i))
                if not found_subj:
                    no_subj_sents += 1
            metrics["spacy_dep_dist_mean"] = round(statistics.mean(dists), 2) if dists else None
            metrics["spacy_subj_offset_mean"] = round(statistics.mean(subj_offsets), 2) if subj_offsets else None
            metrics["spacy_subj_verb_dist_mean"] = round(statistics.mean(subj_verb_dists), 2) if subj_verb_dists else None
            metrics["spacy_max_dep_sent_mean"] = round(statistics.mean(max_deps_per_sent), 2) if max_deps_per_sent else None
            metrics["spacy_no_nsubj_rate"] = round(no_subj_sents / max(total_spacy_sents, 1), 3) if total_spacy_sents else 0.0
            if hasattr(doc._, "dependency_distance"):
                dd = doc._.dependency_distance
                td_mean = dd.get("dependency_distance_mean")
                td_adj = dd.get("prop_adjacent_dependency_relation_mean")
                if td_mean is not None and not math.isnan(float(td_mean)):
                    metrics["td_dep_dist_mean"] = round(float(td_mean), 2)
                if td_adj is not None and not math.isnan(float(td_adj)):
                    metrics["td_prop_adj_dep"] = round(float(td_adj), 3)
        except Exception as e:
            metrics["deep_mode_note"] = f"skipped ({e})"

    findings: list[dict] = []
    auth_lim = ZH_AUTHOR_LEAD_WARN if lang == "zh" else EN_AUTHOR_LEAD_WARN
    if len(sent_records) >= 5 and auth_ratio > auth_lim:
        findings.append({
            "规则": "WC3",
            "项": "编年/作者主语流水账偏高",
            "值": f"{auth_ratio:.1%}（{len(auth_hits)}/{len(sent_records)}句）",
            "建议": "改按机制/假设/瓶颈路线聚类，以概念或问题作主语，单句聚合同类文献",
            "样例": [{"行": ln, "句首": ex} for ln, ex in auth_hits[:5]],
        })
    if len(cited_sents) >= 6 and multi_ratio is not None and multi_ratio < MULTI_CITE_MIN_WARN:
        findings.append({
            "规则": "WC3",
            "项": "单句综合引用率偏低",
            "值": f"{multi_ratio:.1%}（≥2篇引文句 {len(multi_cites)}/{len(cited_sents)}）",
            "建议": "若体例不强制一句一篇，按同类路线聚合引用，避免逐篇罗列摘要",
        })
    if pseudo_synth_hits and (len(pseudo_synth_hits) >= 2 or (len(cited_sents) >= 5 and pseudo_synth_rate > PSEUDO_SYNTH_RATE_WARN)):
        findings.append({
            "规则": "WC3",
            "项": "句内多槽位伪综合（压缩版报菜名）",
            "值": f"{len(pseudo_synth_hits)} 句含 ≥3 个单篇子句引文槽（≥3槽占比 {ge3_slot_rate:.1%}）",
            "建议": "抽离共同机制改为 1 句 1 槽合并引用[a-d]，仅在异质对比精准归因时用 1 句 2 槽，勿用顿号将多篇算法微摘要硬塞进同一长句",
            "样例": [{"行": ln, "槽数": ns, "句": ex} for ln, ns, ex in pseudo_synth_hits[:4]],
        })
    if consec_cite_hits:
        findings.append({
            "规则": "WC3",
            "项": "同段相邻句重复标注同一单篇文献",
            "值": f"{len(consec_cite_hits)} 处（连续单引同一编号）",
            "建议": "将同一文献支撑的相邻两句合并为单句并标一次，或仅在首句/逻辑收束处标一次并以回指承接（中间插入他文后须重标）",
            "样例": [{"行": ln, "引文": k, "片段": ex} for ln, k, ex in consec_cite_hits[:4]],
        })
    if short_lead_hits:
        findings.append({
            "规则": "WC4",
            "项": "段首存在孤立短贴签/空宣示句",
            "值": f"{len(short_lead_hits)} 段首句为 ≤{ZH_SHORT_LEAD_MAX} 字无逗单句",
            "建议": "中文学术段落避免用‘X属于典型的Y。’或‘上述瓶颈指向核心问题。’类短句起段：与后句融合为一步展开的实质主题句，或直接删去空宣示外壳",
            "样例": [{"行": ln, "字数": n, "首句": ex} for ln, n, ex in short_lead_hits[:4]],
        })
    if (n_causal + n_add) >= 4 and c_to_a < CAUSAL_ADD_MIN_WARN:
        findings.append({
            "规则": "WC4",
            "项": "平推并列偏多、因果推演偏弱",
            "值": f"因果/平推={c_to_a}（因果转折 {n_causal} vs 平推并列 {n_add}）",
            "建议": "检查是否以‘同时/此外/还须’平铺背景，补强‘然而/由于/从而/因此’逻辑链",
        })
    if lang == "zh" and len(sent_records) >= 8 and ts_pairs >= 5 and ts_rate < ZH_TS_MIN_WARN:
        findings.append({
            "规则": "WC4",
            "项": "句际概念锚点接力偏弱（可能存在跳切）",
            "值": f"TS={ts_rate:.2f}（相邻句实词接力 {ts_hits}/{ts_pairs}，中文顶刊中位 ~0.88）",
            "建议": "检查相邻句与段落衔接：让上句句尾焦点成为下句句首已知锚点，上段尾抛出的矛盾由下段首正面承接",
        })
    if weak_per_k > WEAK_VERB_WARN:
        findings.append({
            "规则": "WC5",
            "项": "弱动词+名词化外壳偏多",
            "值": f"{weak_per_k}/千{'字' if lang=='zh' else '词'}（{len(weak_hits)}处）",
            "建议": "拆解‘对…进行分析/实现了…提升/有助于明确/提供了参考’，改用精确实义动词",
            "样例": [{"行": ln, "命中": m, "语境": ctx} for ln, m, ctx in weak_hits[:5]],
        })
    if heavy_pre_hits and len(heavy_pre_hits) / len(sent_records) > 0.15:
        findings.append({
            "规则": "WC5",
            "项": "主语前置负载偏重",
            "值": f"P90={p90_pre}{'字' if lang=='zh' else '词'}，重负载句 {len(heavy_pre_hits)} 处",
            "建议": "压缩主语前的长条件/长介词壳，拆成先条件短句、后短主语直入的主句",
            "样例": [{"行": ln, "长度": l, "前导": ex} for ln, l, ex in heavy_pre_hits[:5]],
        })
    if lang == "zh" and len(sent_records) >= 5 and de_ratio > DE_CHAIN_WARN:
        findings.append({
            "规则": "WC5",
            "项": "多层‘的’字前置定语链偏多",
            "值": f"{de_ratio:.1%}（{len(de_hits)}句）",
            "建议": "拆解英式多层前置定语，改用动宾结构或短分句流水推进",
            "样例": [{"行": ln, "句": ex} for ln, ex in de_hits[:4]],
        })
    if lang == "zh" and len(bei_hits) >= 2 and bei_ratio > ZH_BEI_PASSIVE_WARN:
        findings.append({
            "规则": "WC5",
            "项": "显性‘被’字被动句偏多",
            "值": f"{bei_ratio:.1%}（{len(bei_hits)}/{len(sent_records)}句）",
            "建议": "机理与路线对比优先改用主动实义动词；为保句际连贯须保留受事主语时，中文优先改无标记受事主语句（不搞零被动一刀切）",
            "样例": [{"行": ln, "句": ex} for ln, ex in bei_hits[:4]],
        })
    if prose_slash_hits and (lang == "zh" or len(prose_slash_hits) >= 2 or any(tok.lower() == "and/or" for _, tok, _ in prose_slash_hits)):
        findings.append({
            "规则": "WC5",
            "项": "正文叙事使用斜线‘/’拼接短语（笔记/AI 简写腔）",
            "值": f"{len(prose_slash_hits)} 处（如 {', '.join(tok for _, tok, _ in prose_slash_hits[:3])}）",
            "建议": "正文叙事明确写出‘与/和/或/及/乃至’（英文用 and/or 择一或连字符复合词），仅在单位、分数、代码/URL、固定缩写与受限表头使用‘/’",
            "样例": [{"行": ln, "命中": tok, "语境": ctx} for ln, tok, ctx in prose_slash_hits[:4]],
        })
    q_lim = ZH_QUOTE_PER_K_WARN if lang == "zh" else EN_QUOTE_PER_K_WARN
    if repeated_quoted_terms or (len(scare_quote_hits) >= 3 and quote_per_k > q_lim):
        detail = f"{len(scare_quote_hits)} 处（{quote_per_k}/千{'字' if lang=='zh' else '词'}）"
        if repeated_quoted_terms:
            detail += f"，含重复加引号词 {repeated_quoted_terms[:3]}"
        findings.append({
            "规则": "WC5",
            "项": "正文特指/强调引号（“”）偏密或重复加引号",
            "值": detail,
            "建议": "严禁拿引号作强调或包装自造口号；仅直接引语与新造/比喻词首现可用引号（后续复现去引号），其余去壳直写或改规范学术名词短语",
            "样例": [{"行": ln, "引号内": inner, "语境": ctx} for ln, inner, ctx in scare_quote_hits[:4]],
        })
    if nested_paren_hits or len(paren_aside_hits) >= 2:
        p_val = f"长解释夹注 {len(paren_aside_hits)} 处"
        if nested_paren_hits:
            p_val += f"，嵌套括号 {len(nested_paren_hits)} 处"
        findings.append({
            "规则": "WC5",
            "项": "正文解释性括号夹注（（））偏多或嵌套",
            "值": p_val,
            "建议": "避免句中频繁塞入长括号说明或嵌套括号：重要解释融入主句或拆为独立后句，次要细节删去或入附录（缩写首现、引文与统计量除外）",
            "样例": ([{"行": ln, "嵌套": ex} for ln, ex in nested_paren_hits[:2]] + [{"行": ln, "夹注": inner, "语境": ctx} for ln, inner, ctx in paren_aside_hits[:3]]),
        })
    if lang == "zh" and len(zh_cjk_space_hits) >= 3:
        findings.append({
            "规则": "WC5",
            "项": "中文正文汉字与字母/数字间存在多余空格",
            "值": f"{len(zh_cjk_space_hits)} 处（如 {', '.join(ex for _, ex in zh_cjk_space_hits[:4])}）",
            "建议": "中文正式论文中汉字与紧邻字母/数字默认不加空格（由 Word/LaTeX 自动微调间距），但须严格保留数值与物理单位间空格及英文词间空格",
            "样例": [{"行": ln, "片段": ex} for ln, ex in zh_cjk_space_hits[:5]],
        })
    if lang == "zh" and len(para_items) >= 2 and tail_ratio > TAIL_CLICHE_WARN:
        findings.append({
            "规则": "WC6",
            "项": "段尾空泛总结帽偏多",
            "值": f"{tail_ratio:.1%}（{len(tail_hits)}/{len(para_items)}段）",
            "建议": "删去‘提供了参考/具有重要意义/还取决于’类段尾空帽，直落具体机制边界",
            "样例": [{"行": ln, "段尾": ex} for ln, ex in tail_hits[:4]],
        })
    if eng_jargon_hits:
        findings.append({
            "规则": "WC6",
            "项": "软件工程过程化/运维账务黑话与审计残留",
            "值": f"{len(eng_jargon_hits)} 处（如 {', '.join(dict.fromkeys(w for _, w, _ in eng_jargon_hits))}）",
            "建议": "写科学论文而非软件工程说明书：将底座/插槽/白盒机制/账本/门禁/落盘/覆写/冻结锁定/未复核/本地文件等转译为规范学科术语",
            "样例": [{"行": ln, "命中": w, "语境": ctx} for ln, w, ctx in eng_jargon_hits[:5]],
        })
    if bare_proc_hits:
        findings.append({
            "规则": "WC5",
            "项": "漏主语的电报式操作短句链",
            "值": f"{len(bare_proc_hits)} 句以裸操作动词连贯起句而缺施事/受事主语",
            "建议": "原理、建模与方案陈述须补足明确名词主语（区分具受事名词的无标记受事句与漏主语操作短句链），改按‘瓶颈→数学映射→性质’声明式叙述",
            "样例": [{"行": ln, "句": ex} for ln, ex in bare_proc_hits[:4]],
        })
    if len(eq_crutch_hits) >= 2:
        findings.append({
            "规则": "M2",
            "项": "跨节裸公式编号回引拐杖或括号代指公式",
            "值": f"{len(eq_crutch_hits)} 处（如 {', '.join(w for _, w, _ in eq_crutch_hits[:4])}）",
            "建议": "后续求解与应用小节改用自足的物理概念与机制名称阐述，勿靠密集‘按式(x-y)代入式(x-z)’或名词后挂‘（式x-y）’充当行文拐杖",
            "样例": [{"行": ln, "命中": w, "语境": ctx} for ln, w, ctx in eq_crutch_hits[:4]],
        })
    if sec_stitch_hits:
        findings.append({
            "规则": "W1",
            "项": "章节间机械过程缝合语",
            "值": f"{len(sec_stitch_hits)} 处（如 {', '.join(w for _, w, _ in sec_stitch_hits[:3])}）",
            "建议": "删去‘详见第X章/如第X章所述/与前文X.X相联系’等人工缝合壳，直接依靠概念咬尾自然衔接",
            "样例": [{"行": ln, "命中": w, "语境": ctx} for ln, w, ctx in sec_stitch_hits[:3]],
        })
    if inline_bold_hits:
        findings.append({
            "规则": "WC5",
            "项": "中文正文段落内使用加粗（**...**）作强调",
            "值": f"{len(inline_bold_hits)} 处（如 {', '.join(w for _, w in inline_bold_hits[:4])}）",
            "建议": "中文正式学术正文不用局部加黑粗体作特指强调（仅标题与模板规定栏目标签保留粗体），去掉 ** 符号靠语序落点突出重点",
            "样例": [{"行": ln, "加粗词": w} for ln, w in inline_bold_hits[:4]],
        })
    if len(self_pronoun_counts) >= 2 or first_singular_hits:
        p_desc = "、".join(f"{k}({v})" for k, v in self_pronoun_counts.items())
        if first_singular_hits:
            p_desc = (p_desc + "；含主观单数‘我’") if p_desc else f"含主观单数‘我’ {len(first_singular_hits)} 处"
        findings.append({
            "规则": "WC4",
            "项": "全文自称主语混用或出现主观单数‘我’",
            "值": p_desc,
            "建议": "全稿统一锁定唯一自称（期刊论文常用‘本文’，学位论文/开题常用‘本研究’），严禁同篇混用‘本文/本研究/本课题’或出现单数‘我’",
        })
    if deep and len(sent_records) >= 5 and metrics.get("spacy_subj_verb_dist_mean") is not None:
        sv_lim = ZH_SV_DIST_WARN if lang == "zh" else EN_SV_DIST_WARN
        sv_val = metrics["spacy_subj_verb_dist_mean"]
        if sv_val > sv_lim:
            findings.append({
                "规则": "WC5",
                "项": "主谓依存距离偏长（--deep）",
                "值": f"主谓均距={sv_val} 词（参考阈值 ≤{sv_lim}）",
                "建议": "缩短主语与核心谓语动词之间插入的冗长定语、状语或括号说明，保持 Actor-Action 紧致对齐",
            })

    return {
        "lang": lang,
        "section": section,
        "metrics": metrics,
        "findings": findings,
        "status": "提示复核" if findings else "通过",
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="正向起草期句段与综述结构诊断（WC1—WC8）")
    ap.add_argument("file", type=Path, help="待检 Markdown 文件")
    ap.add_argument("--lang", default="auto", choices=["auto", "zh", "en"])
    ap.add_argument("--section", default="all", choices=["all", "intro", "review", "method"])
    ap.add_argument("--json", action="store_true", dest="as_json")
    ap.add_argument("--deep", action="store_true", help="启用 spaCy 精确依存距离（需本机已装模型）")
    args = ap.parse_args()

    if not args.file.is_file():
        print(json.dumps({"error": f"文件不存在: {args.file}"}, ensure_ascii=False))
        return 2
    text = args.file.read_text(encoding="utf-8-sig")
    res = audit_text(text, lang=args.lang, section=args.section, deep=args.deep)
    res["file"] = str(args.file)

    if args.as_json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        m = res["metrics"]
        print(f"prose_audit [{res['lang']} | {res['section']}] {args.file.name} -> {res['status']}")
        mc_str = f"{m['multi_cite_ratio']:.1%}" if m["multi_cite_ratio"] is not None else "N/A"
        print(
            f"  规模: {m['paras']}段 / {m['sents']}句 / {m['units']}{'字' if res['lang']=='zh' else '词'} | "
            f"作者主语={m['author_lead_ratio']:.1%} | 综合引用={mc_str} | "
            f"因果/平推={m['causal_to_additive']} | 前导P90={m['pre_lead_p90']} | 弱动词={m['weak_verb_per_k']}/k | TS={m['topic_stress_rate']:.2f} | MTLD={m['mtld_content']}"
        )
        if args.deep:
            if m.get("deep_mode_note"):
                print(f"  依存句法[--deep]: {m['deep_mode_note']}")
            else:
                print(
                    f"  依存句法[--deep]: dep={m.get('spacy_dep_dist_mean')} | tdDep={m.get('td_dep_dist_mean')} | "
                    f"邻接依存={m.get('td_prop_adj_dep')} | 主语偏移={m.get('spacy_subj_offset_mean')} | "
                    f"主谓距离={m.get('spacy_subj_verb_dist_mean')} | 句均最大跨度={m.get('spacy_max_dep_sent_mean')}"
                )
        for f in res["findings"]:
            print(f"  [{f['规则']}] {f['项']}：{f['值']}")
            print(f"       建议：{f['建议']}")
            for ex in f.get("样例", [])[:3]:
                print(f"       · {ex}")
    return 1 if res["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
