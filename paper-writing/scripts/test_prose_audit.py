# -*- coding: utf-8 -*-
"""Unit tests (positive & negative cases, ZH + EN) for prose_audit.py."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prose_audit as pa


ZH_BAD_REVIEW = """# 2 国内外研究现状

2019年，张三等针对多资源调度问题提出了遗传算法，取得了较好效果[1]。2020年，李四等面向动态场景采用禁忌搜索进行了分析，实现了精度的提升[2]。2021年，王五等基于深度强化学习开展了任务分配研究，具有重要的理论意义[3]。2022年，赵六等提出了一种混合启发式方法，为后续研究提供了参考[4]。2023年，陈七等采用注意力模型对多节点排程进行了优化[5]。2024年，周八等利用大模型开展了辅助建模探讨，取得了良好进展，具有广阔前景[6]。

对于包含复杂多约束的长时间序列的密集请求分配任务而言，同时还需要考虑多节点之间的协调，此外还要兼顾链路带宽容量，另外还要处理临时插入的新需求，并且还要保证最终方案满足全部约束。因此，相关研究对实际工程具有重要意义。
"""

ZH_GOOD_REVIEW = """# 2 国内外研究现状

多节点资源调度已从静态单点取舍演进至动态采集—传输联合履约。早期研究在互斥与缓存容量约束下求解固定候选子集[1,2]，执行单元引入连续状态切换后，作业时刻与切换代价转为耦合决策变量[3,4]。然而，当任务要求结果完整送达终端时，孤立采集模型无法判定履约。近年工作为此采用混合整数线性规划与大邻域搜索联合优化采集、缓存与回传通道[5,6]，从而在离散模型上界定任务可达效益。

大规模密集请求下，精确求解面临在线耗时瓶颈，学习驱动的序贯策略因而受到关注[7,8]。尽管强化学习与注意力网络在固定分布内推理较快，其策略仍绑定预设状态空间与奖励定义。一旦任务调整交付期限或物理约束，离线模型无法自主修订数学约束，仍须人工重新建模。
"""

EN_BAD_REVIEW = """# 2 Related Work

In 2020, Smith et al. (2020) conducted an analysis of scheduling with genetic algorithms. In 2021, Jones et al. (2021) performed an evaluation of greedy heuristics. In 2022, Wang et al. (2022) achieved an improvement in runtime with neural networks. In 2023, Lee et al. (2023) proposed a reinforcement learning method. In 2024, Chen et al. (2024) built a multi-agent system. In 2025, Brown et al. (2025) studied prompt engineering. Furthermore, these works also play an important role in automation. Moreover, it is worth noting that additional factors are also considered.
"""

EN_GOOD_REVIEW = """# 2 Related Work

Existing scheduling approaches fall into optimization-based and learning-based families [1,2]. Exact solvers guarantee optimality on small instances [3,4], yet their computational cost escalates sharply with constellation size. Heuristic search improves scalability [5-7]; however, solution quality degrades under tight dynamic deadlines.

Learning-based policies accelerate online inference by encoding physical constraints into attention or reinforcement learning models [8,9]. Although these policies generalize within training distributions, they assume fixed objective and constraint formulations. When mission specifications change at runtime, static policies cannot revise the underlying mathematical model.
"""


class TestProseAudit(unittest.TestCase):
    def test_zh_bad_triggers_expected_rules(self):
        res = pa.audit_text(ZH_BAD_REVIEW, lang="zh", section="review")
        self.assertEqual(res["status"], "提示复核")
        rules = {f["项"] for f in res["findings"]}
        self.assertIn("编年/作者主语流水账偏高", rules)
        self.assertIn("单句综合引用率偏低", rules)
        self.assertIn("弱动词+名词化外壳偏多", rules)
        self.assertIn("段尾空泛总结帽偏多", rules)

    def test_zh_good_passes_cleanly(self):
        res = pa.audit_text(ZH_GOOD_REVIEW, lang="zh", section="review")
        self.assertEqual(res["status"], "通过", f"Unexpected findings: {res['findings']}")
        self.assertLess(res["metrics"]["author_lead_ratio"], 0.1)
        self.assertGreaterEqual(res["metrics"]["multi_cite_ratio"], 0.5)
        self.assertEqual(res["metrics"]["weak_verb_per_k"], 0.0)

    def test_en_bad_triggers_expected_rules(self):
        res = pa.audit_text(EN_BAD_REVIEW, lang="en", section="review")
        self.assertEqual(res["status"], "提示复核")
        rules = {f["项"] for f in res["findings"]}
        self.assertIn("编年/作者主语流水账偏高", rules)
        self.assertIn("单句综合引用率偏低", rules)
        self.assertIn("弱动词+名词化外壳偏多", rules)

    def test_en_good_passes_cleanly(self):
        res = pa.audit_text(EN_GOOD_REVIEW, lang="en", section="review")
        self.assertEqual(res["status"], "通过", f"Unexpected findings: {res['findings']}")
        self.assertEqual(res["metrics"]["author_lead_ratio"], 0.0)
        self.assertGreaterEqual(res["metrics"]["multi_cite_ratio"], 0.8)
        self.assertEqual(res["metrics"]["weak_verb_per_k"], 0.0)

    def test_references_section_excluded(self):
        doc = ZH_GOOD_REVIEW + "\n# 参考文献\n\n[1] 张三等. 2020年开展了分析[J]. 某刊, 2020.\n"
        res = pa.audit_text(doc, lang="zh")
        self.assertEqual(res["status"], "通过")

    def test_pseudo_synthesis_and_explicit_bei_passive_detected(self):
        bad_doc = """# 2 相关工作

近年优化方法包括通过分支定界求解整数线性模型[1]、采用模拟退火近似搜索非凸约束空间[2]、借助遗传算法平衡多目标冲突[3]，以及用 tabu 搜索加速局部邻域修复[4]。类似地，学习策略包括用图神经网络提取节点嵌入[5]、通过注意力编码器生成可行序列[6]，以及利用分层强化学习动态调整分配阈值[7]。然而，这些启发式规则均被相继引入静态离线场景。其超参数往往被人工固定，目标权重也常被预设为常系数。
"""
        res = pa.audit_text(bad_doc, lang="zh", section="review")
        items = {f["项"] for f in res["findings"]}
        self.assertIn("句内多槽位伪综合（压缩版报菜名）", items)
        self.assertIn("显性‘被’字被动句偏多", items)

    def test_compact_multi_ref_concept_list_not_flagged_as_pseudo_synthesis(self):
        # Mirror Nature 2023 Co-Scientist style: compact multi-ref concept clusters must NOT trigger false positive
        en_ok = """# 1 Introduction

Foundation models have been applied across natural language[1-5], biological[6,7], and chemical research[8-10]. However, automated experimental verification remains constrained by physical lab latency[11,12].
"""
        res = pa.audit_text(en_ok, lang="en", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertNotIn("句内多槽位伪综合（压缩版报菜名）", items)

    def test_zh_disjoint_topic_jump_flagged(self):
        disjoint = """# 2 相关工作

风洞测压试验依赖高精度微差压传感器获取表面分布[1,2]。锂电池隔膜孔隙率决定低温电解液浸润速率[3,4]。城市轨道客流预测通常采集自动售检票刷卡记录[5,6]。深海声呐阵元校准须补偿盐度梯度引起的声速剖面折射[7,8]。农田蒸散发反演结合热红外遥感与地面涡度协方差通量塔[9,10]。钢铁连铸结晶器液位波动受塞棒磨损与拉速扰动影响[11,12]。蛋白质晶体衍射分辨率受限于辐射损伤与低温冷冻条件[13,14]。光刻机对准标记检测采用多波长衍射光栅相位解调技术[15,16]。
"""
        res = pa.audit_text(disjoint, lang="zh", section="review")
        items = {f["项"] for f in res["findings"]}
        self.assertIn("句际概念锚点接力偏弱（可能存在跳切）", items)

    def test_short_para_lead_and_consecutive_same_single_cite_detected(self):
        doc = """# 1 引言

复杂资源调度属于典型的多约束组合优化决策。规划系统以任务需求为输入，在动力学、容量与链路约束下求解可行分配方案[1]。在小规模运行阶段，集中式架构通常先计算可见窗口，再由人工配置约束并调用运筹求解器生成固定周期计划[1]。

上述瓶颈集中指向本课题的核心科学问题。多节点时空窗口交错且需求持续扰动，如何在满足硬约束的同时兼顾大规模动态求解时效，成为亟待回答的关键命题[2,3]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertIn("段首存在孤立短贴签/空宣示句", items)
        self.assertIn("同段相邻句重复标注同一单篇文献", items)
        self.assertEqual(res["metrics"]["short_para_lead_hits"], 2)
        self.assertEqual(res["metrics"]["consec_same_cite_hits"], 1)

    def test_intervening_cite_and_cross_paragraph_same_cite_allowed(self):
        doc = """# 1 引言

多节点资源调度须在容量与时序耦合约束下协同求解分配方案，早期集中式架构通常依赖离线预报与人工约束配置生成固定周期计划[1]。然而，随着节点规模与突发请求到达频率攀升，集中式重算耗时急剧拉长[2,3]。因此，面向异构平台的分布式协作架构仍须兼容既有的离线物理约束接口[1]。

进一步分析表明，固定周期集中式框架在静态小规模工况下仍具备较高求解精度[1]。不过，当外部扰动触发局部重排时，单点通信瓶颈会显著放大全网调度延迟[4,5]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertNotIn("段首存在孤立短贴签/空宣示句", items)
        self.assertNotIn("同段相邻句重复标注同一单篇文献", items)

    def test_prose_slash_detected_for_zh_and_en(self):
        zh_doc = """# 1 引言

现有系统在局部/全局协同与建模/求解接口之间缺乏统一抽象，导致复杂约束下的规划稳定性下降[1,2]。
"""
        res_zh = pa.audit_text(zh_doc, lang="zh", section="intro")
        items_zh = {f["项"] for f in res_zh["findings"]}
        self.assertIn("正文叙事使用斜线‘/’拼接短语（笔记/AI 简写腔）", items_zh)
        self.assertEqual(res_zh["metrics"]["prose_slash_hits"], 2)

        en_doc = """# 1 Introduction

Existing planners rely on static/dynamic heuristics and/or manual rules to enforce hard constraints [1,2].
"""
        res_en = pa.audit_text(en_doc, lang="en", section="intro")
        items_en = {f["项"] for f in res_en["findings"]}
        self.assertIn("正文叙事使用斜线‘/’拼接短语（笔记/AI 简写腔）", items_en)

    def test_legitimate_technical_slashes_whitelisted(self):
        doc = """# 1 引言

实验装置的传输速率可达 2.8 km/s 或 120 次/秒，样本按 1/4 比例留出，并依托 I/O 与 TCP/IP 接口采集 2D/3D 传感器流（数据公开于 https://example.org/data/v1，相关模型记为 $a/b$）[1,2]。

| 指标/维度 | 数值 |
|---|---|
| 精度/召回 | 0.92 |
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertNotIn("正文叙事使用斜线‘/’拼接短语（笔记/AI 简写腔）", items)
        self.assertEqual(res["metrics"]["prose_slash_hits"], 0)

    def test_scare_quote_overuse_and_repeated_quoting_detected(self):
        doc = """# 1 引言

现有架构普遍陷入“一类场景一套封闭系统”的困境，亟须转向“基础平台加领域插件”的模块化设计，并通过“双阶段闭环校核”守住约束边界[1,2]。实践中，该“基础平台加领域插件”模式能降低跨任务适配成本[3,4]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertIn("正文特指/强调引号（“”）偏密或重复加引号", items)
        self.assertGreaterEqual(res["metrics"]["scare_quote_hits"], 4)

    def test_direct_quote_and_single_first_mention_allowed(self):
        doc = """# 1 引言

早期文献指出：“在强耦合资源约束下，孤立排程无法保证整项任务的端到端交付。”[1] 后续研究将这类跨阶段依赖形象称为“链式履约”，并在多节点基准上检验了链式履约对吞吐率的影响[2,3]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertNotIn("正文特指/强调引号（“”）偏密或重复加引号", items)
        self.assertEqual(res["metrics"]["scare_quote_hits"], 1)

    def test_explanatory_parentheses_and_nested_parentheses_detected(self):
        doc = """# 1 引言

分布式协同框架在动态场景下可加速收敛（可将大规模实例的求解延迟从数十分钟压缩至数十秒，且在通信丢包时维持可行性），但仍受限于局部状态同步（包括节点缓存余量与链路带宽约束（如共享上行通道互斥））[1,2]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertIn("正文解释性括号夹注（（））偏多或嵌套", items)
        self.assertGreaterEqual(res["metrics"]["nested_paren_hits"], 1)

    def test_acronym_stat_and_fig_parentheses_allowed(self):
        doc = """# 1 引言

多智能体系统（Multi-Agent System, MAS）与大语言模型（Large Language Model, LLM）在基准测试上显著缩短了规划耗时（图 1，n = 30，p < 0.01）[1,2]。
"""
        res = pa.audit_text(doc, lang="zh", section="intro")
        items = {f["项"] for f in res["findings"]}
        self.assertNotIn("正文解释性括号夹注（（））偏多或嵌套", items)
        self.assertEqual(res["metrics"]["paren_aside_hits"], 0)

    def test_zh_cjk_latin_extra_spaces_detected_and_units_allowed(self):
        bad = """# 1 引言

本文在 2025 年基于 Transformer 模型与 MILP 求解器验证了 30 组测试实例，在 100 节点规模下提升明显[1,2]。
"""
        res_bad = pa.audit_text(bad, lang="zh", section="intro")
        items_bad = {f["项"] for f in res_bad["findings"]}
        self.assertIn("中文正文汉字与字母/数字间存在多余空格", items_bad)

        good = """# 1 引言

本文在2025年基于Transformer模型与MILP求解器验证了30组测试实例，交会相对速度约为 2.8 km/s，采样周期为 450 s，结果见图 1与表 2（见 Large Language Model 基准）[1,2]。
"""
        res_good = pa.audit_text(good, lang="zh", section="intro")
        items_good = {f["项"] for f in res_good["findings"]}
        self.assertNotIn("中文正文汉字与字母/数字间存在多余空格", items_good)

    def test_deep_mode_spacy_and_textdescriptives(self):
        res_en = pa.audit_text(EN_GOOD_REVIEW, lang="en", section="review", deep=True)
        if res_en["metrics"].get("deep_mode_note"):
            self.skipTest(f"spaCy EN model unavailable: {res_en['metrics']['deep_mode_note']}")
        for key in ("spacy_dep_dist_mean", "td_dep_dist_mean", "td_prop_adj_dep", "spacy_subj_offset_mean", "spacy_subj_verb_dist_mean", "spacy_max_dep_sent_mean"):
            self.assertIsNotNone(res_en["metrics"].get(key), f"Missing deep EN metric: {key}")
            self.assertGreater(res_en["metrics"][key], 0)
        self.assertEqual(res_en["status"], "通过", f"Unexpected EN deep findings: {res_en['findings']}")

        res_zh = pa.audit_text(ZH_GOOD_REVIEW, lang="zh", section="review", deep=True)
        if res_zh["metrics"].get("deep_mode_note"):
            self.skipTest(f"spaCy ZH model unavailable: {res_zh['metrics']['deep_mode_note']}")
        for key in ("spacy_dep_dist_mean", "td_dep_dist_mean", "td_prop_adj_dep", "spacy_subj_offset_mean", "spacy_subj_verb_dist_mean", "spacy_max_dep_sent_mean"):
            self.assertIsNotNone(res_zh["metrics"].get(key), f"Missing deep ZH metric: {key}")
            self.assertGreater(res_zh["metrics"][key], 0)
        self.assertEqual(res_zh["status"], "通过", f"Unexpected ZH deep findings: {res_zh['findings']}")

    def test_method_section_procedural_jargon_eq_crutch_and_bold_detected(self):
        bad_method = """# 4 研究方案及技术路线

本研究与本文围绕**全周期资源账本校验底座**与物理插槽构建白盒协同架构（具体内容详见第3章），在未复核条件下我认为能够提升性能。首先提取候选可见窗口，随后冻结锁定保护期内动作，接着核减剩余余额，最后触发四级补丁回退并落盘。求解阶段按式（4-4）更新增量集合，再结合式（4-7）筛查局部子集并代入式（4-28）输出最终排程。
"""
        res_bad = pa.audit_text(bad_method, lang="zh", section="method")
        self.assertEqual(res_bad["status"], "提示复核")
        items = {f["项"] for f in res_bad["findings"]}
        self.assertIn("软件工程过程化/运维账务黑话与审计残留", items)
        self.assertIn("漏主语的电报式操作短句链", items)
        self.assertIn("跨节裸公式编号回引拐杖或括号代指公式", items)
        self.assertIn("章节间机械过程缝合语", items)
        self.assertIn("中文正文段落内使用加粗（**...**）作强调", items)
        self.assertIn("全文自称主语混用或出现主观单数‘我’", items)

    def test_declarative_method_section_passes_cleanly(self):
        good_method = """# 4 研究方案及技术路线

本研究面向多窗口动态资源受限调度问题，建立融合先验领域知识与连续物理约束检验的协同规划架构。面对突发规则变化，约束建模模块在保持常驻基础物理约束集合不变的前提下，将新增动态管控要求映射为结构化增量约束集合。

在候选算法选配阶段，求解策略模块综合响应时效要求、资源耦合规模与历史案例经验优选适配算法，并通过关键超参数调优在规定时限内求取高质量近似最优可行解。我国公开基准算例上的对比评价曲线用于进一步检验不同扰动强度下的原计划稳定性。
"""
        res_good = pa.audit_text(good_method, lang="zh", section="method")
        self.assertEqual(res_good["status"], "通过", f"Unexpected method findings: {res_good['findings']}")

    def test_writing_lint_and_ai_tone_smoke(self):
        import ai_tone_detect as atd
        import writing_lint as wl

        names = {name for _, name, _, _, _ in atd.REGEX_HITS}
        self.assertIn("黑话词", names)
        hit_re = next(pat for _, name, pat, _, _ in atd.REGEX_HITS if name == "黑话词")
        self.assertIsNotNone(pa.re.search(hit_re, "依托校验底座实现自动落盘与兜底"))
        self.assertTrue(hasattr(wl, "cmd_rhythm") and hasattr(wl, "cmd_parity") and hasattr(wl, "cmd_layout"))


if __name__ == "__main__":
    unittest.main()
