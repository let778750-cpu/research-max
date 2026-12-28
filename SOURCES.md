# SOURCES：各技能规则的来源、适用边界与反例

规则正文以各技能 `references/` 为唯一权威；本文件只记“每类规则从哪里来、采纳了什么、适用到哪里、反例是什么”，修改规则前先核对。过程史（迁移、实施验证、测试计数、哈希快照）不在本文件，见 [CHANGELOG.md](CHANGELOG.md)。

## 修改规则时

先在本文件找到该规则的来源与边界；适用条件变化时同步更新对应条目，不默默放宽。新增经验先给适用范围、反例和验证依据，再进入技能正文。

## 按问题选择工作量

依据研究者对自主探索、证据严谨性和减少无益调用的要求，区分要解决的问题与记录问题的格式。普通查证可共用检索和阅读记录，系统综述仍需完整可复查的检索过程。零散联想可以先展开，足以改变研究判断的新想法仍须当轮查证。已有初判可供相同问题复用，出现不同机制、关键新证据或实质变更时要重审。

正式主张、独立复核、缺文暂停、既定实验协议和投稿要求按原边界执行。写作可沿用等价提纲，保留多问题、复现与负结果的表达空间。现有方法是否失效、工具是否构成研究对象须由证据判断。单条评议可先独立分析，正式修回依旧逐条留痕和核查覆盖。

## 独立意见、任务交接和图件选择

- **本场参与者**　研究者希望在主用窗口按问题和可用额度自由组合客户端。型号、档位与参与路数随当轮对话变化。固定搭档会使未选账户的配额阻断任务，三路场次只转发一位同伴会漏掉其他作者的依据。同模型开新会话仍需单独判断独立性。Kimi Code 的[订阅模型](https://www.kimi.com/en/help/kimi-code/models)与[命令行接口](https://www.kimi.com/code/docs/en/kimi-code-cli/reference/kimi-command.html)用于识别可选型号与投递方式，实际能力依本机配置和回执核对。

- **研究深度与互审**　按研究者的工作约定，主持模型依据议题和证据缺口拟题，完整方法库与获准原始材料共同开放。先独立取证，关键问题各自验证，再交换完整匿名报告。反例包括放宽篇幅后仍只复述主持者梗概、两方照抄同一筛选表、通过命令或错误提前透露方法。限定审表仍遵守原范围。D8、执行权限和独立复核边界继续适用。下列来源支持分项做法，不能替代本地效果核验。

- **选择吸收**　对照 [CCFA-Skills 的固定版本](https://github.com/mikubaka88/CCFA-Skills/tree/d5b507e7c1521c5da477df094fc5e57a6c7a37bb)。选题借鉴 [literature-grounded-evolution](https://github.com/mikubaka88/CCFA-Skills/blob/d5b507e7c1521c5da477df094fc5e57a6c7a37bb/ccf-idea-optimizer/references/literature-grounded-evolution.md) 的近邻反查，把替换后的主张拉回原文重验。实验采用 [evidence-design](https://github.com/mikubaka88/CCFA-Skills/blob/d5b507e7c1521c5da477df094fc5e57a6c7a37bb/ccf-experiment-designer/references/evidence-design.md) 的问题导向，问缺这项检查会失去哪句主张。审稿参考 [plain-expert-review](https://github.com/mikubaka88/CCFA-Skills/blob/d5b507e7c1521c5da477df094fc5e57a6c7a37bb/ccf-paper-reviewer/references/plain-expert-review.md)，用正文反查重批评，改稿比对问题有没有解决。已有 D8、原文阅读、图源和验收入口继续复用。计算机会议经验不能决定别的领域如何论证，不移植整套技能、统一打分或强制重画。
- **分别作答**　[LLM Council](https://github.com/karpathy/llm-council) 的匿名互评有助于分开主张和署名。评审共享错误材料时，多数或一致也可能错。重要结论靠独立原始依据或判别检查。普通修改和已定协议下的重复运行通常不会因再问一个模型而增加证据。用同一问题比较单答、独立补充、互审及跨模型的新增有效信息，并记录错误、成本和未解决处。不能从一个成功样例断言创造力普遍提高。
- **委托正文**　参考 [Anthropic 的研究系统](https://www.anthropic.com/research/multi-agent-research-system)、[Antigravity 的提示建议](https://antigravity.google/docs/learn/prompting/) 和 [Open Deep Research 的任务提示](https://github.com/langchain-ai/open_deep_research/blob/main/src/open_deep_research/prompts.py)。给足上下文、可用材料、任务范围和验收依据，把技术回执与给人读的内容分开。用收件人能否复述目标、识别缺口、交回可查产物验收。长历史、角色口号和固定轮数不能解决缺证。独立首答不要预置主持者判断，反查阶段才提供具体异议。
- **自动接续与证据核查**　来自双端实际长材料试验中出现的尾部丢失、客户端超时和查询产生无效行。以逐段回执、原文核对、任务版本和实算记录判断可否推进。查询有输出仍可能缺失关键列或丢失分母。不可估计属于可以保留的研究发现，须说明条件并另核分母。材料送达、可见检索事件、论文阅读、同输入复算和独立验证分开认定。反例包括仅凭成功退出声称读完、把缺失斜率置零或把同一数据上的一致性当作外部验证。
- **证据归属与工具**　借鉴 [Process Run Crate](https://www.researchobject.org/workflow-run-crate/profiles/process_run_crate/) 对输入、活动和产物的区分，保留关联而不要求项目改用另一套元数据。依据 [官方非交互接口](https://antigravity.google/docs/cli/headless/) 和 [终端沙箱说明](https://antigravity.google/docs/sandbox/?tab=cli) 校验实际回包与访问边界。个人客户端的工作目录隔离不等于操作系统隔离，更不能证明材料适合外发。普通交接只收候选文本，另行授权的实验只在独立副本执行，不赋予对端项目写权。
- **独立探索与复算**　借鉴 [Orca 的并行交付](https://github.com/stablyai/orca/blob/262d33f92f3d687b6f0f837e927c76dd49345471/docs/site/content/docs/recipes/parallel-agents.mdx#L6-L16)。研究者可保留多个解释和负结果。依 [独立实现实验](https://doi.org/10.1109/TSE.1986.6312924) 和 [开放生成研究](https://proceedings.neurips.cc/paper_files/paper/2025/hash/754d5a526a5ee5a47220664a0eb92751-Abstract-Datasets_and_Benchmarks_Track.html)，分别作答仍可能同错。两次计算共用错误筛选时应回查上游，不能据此断言所有分歧都要另写程序。
- **图件**　比较 [CCFA 的视觉设计资源](https://github.com/mikubaka88/CCFA-Skills/blob/d5b507e7c1521c5da477df094fc5e57a6c7a37bb/ccf-visual-composer/references/figure-design-library.md)、[PaperBanana](https://github.com/dwzhu-pku/PaperBanana)、[SciencePlots](https://github.com/garrettj403/SciencePlots) 和 [Scientific Visualization](https://github.com/rougier/scientific-visualization-book)。保留按科学关系检索参考、把图意与渲染分开、按相同尺度复核的做法。按学科、刊物和当前稿件阶段选参考，区分 Science 的[初稿](https://www.science.org/content/page/instructions-preparing-initial-manuscript)与[修回](https://www.science.org/content/page/instructions-preparing-revised-manuscript)要求。Nature 有自己的[制图规范](https://www.nature.com/documents/nature-final-artwork.pdf)及[生成式图像限制](https://www.nature.com/articles/d41586-023-01546-4)。风格包名称不能证明合规。数据图用可复算数值，生成概念草图不得充当实测图。 双端原生位图需核对各自的源文件。按 [Antigravity 的内置图像生成说明](https://antigravity.google/docs/subagents/) 区分委托模型、生成工具和实际图像。仅有文字答复或会话成功标志不足以证明出图。

## 科研协作与技能取舍

- **分层与触发**　[OpenAI 的技能与提示设计](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra)、[Harness Engineering](https://openai.com/index/harness-engineering/)、[Anthropic 的上下文工程](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)及 [Agent Skills 写作建议](https://agentskills.io/skill-creation/best-practices)支持短入口、按需访问和清楚的适用条件。跨阶段的独立判断、授权和证据纪律常驻，具体方法由技能提供。模型名称、长度目标或某个团队的自动化程度不能直接成为通用配置。
- **选择性保留**　[Vercel 的框架任务实验](https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals)提示可能漏选技能。[SkillsBench v4](https://arxiv.org/abs/2602.12670v4)显示平均收益会掩盖部分任务退步。两者均不能外推到创造力或证明存在统一最佳篇幅。基础证据要求不依赖能否命中技能，普通编辑不额外加载科研和成本流程。
- **行为核验**　参考 [Agent Skills 评测](https://agentskills.io/skill-creation/evaluating-skills)、[OpenAI 的技能评测](https://developers.openai.com/blog/eval-skills)、[Anthropic Skill Creator](https://github.com/anthropics/skills/blob/main/skills/skill-creator/SKILL.md)与 [Superpowers Writing Skills](https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md)。在同等资源与证据要求下比较旧版、保留关键原则的基准和新版，覆盖应触发、易误触发及留出场景。静态检查无法代替真实行为对照，测试设计不授予外部调用权限。
- **发现问题与反证**　[Hamming](https://www.cs.virginia.edu/~robins/YouAndYourResearch.html)、[Feynman](https://calteches.library.caltech.edu/51/2/CargoCult.htm)、[Neel Nanda](https://forum.effectivealtruism.org/posts/hmBPqApDXvhLzbiFt/how-i-think-about-my-research-process-explore-understand)、[Heilmeier 的问题清单](https://www.darpa.mil/about/heilmeier-catechism)与 [AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs/blob/main/21-research-ideation/creative-thinking-for-research/SKILL.md)供选题与突破瓶颈参考。采纳重要性、机制类比、假设反转、区分探索和验证、公开不利证据。经验与类比只启发假设，不能替代原始资料，不能要求每轮逐题作答。
- **研究者明确约定**　用户和助手的实质性研究想法都允许先标待查，均须当轮检索，逐项核验全文后再推荐。复用合格版本，同一研究的不同版本不重复计证据。普通文字修订不自动产生科研主张，追问不构成实验授权。按材料、阶段和用途分别审读定量图、示意图、成稿与终稿，单靠排版文本提取无法确认裁切或遮挡。

- **暂停边界与任务状态**　研究者要求合并已知必需缺件，短报、等待通知、核验并补读。是否暂停看本次研究对原件的依赖，旧清单既不自动阻断无关研究，也不解除原暂停。初筛、可选背景和本地转换故障不要求重下。允许收齐在途回执，不为凑清单再派发。

## 通用反例清单（任何来源项目的取值都不自动继承）

- 研究场景数量、任务数量、文献/阅读卡/知识块数量：不是通用验收门槛。
- 指定模型、执行团队与并发数、费用授权与重复次数：逐项目配置，不成为通用要求。
- 字数区间、字体、单双栏、图尺寸、页眉页脚、引文位置等版式项：以真实投稿模板为准。
- 图件载体、图中文字风格：用户偏好与任务要求，逐项目选择；"排除生成式结果造假"是通用要求，载体本身不是。
- 图像工具的实际模型身份、字体文件与分辨率：如实记载；低分辨率原图不能继承为"已验收"。
- 旧项目的验收状态、实验数值与存储位置：历史记录，不是新项目的先验。

## research-topic：选题与调研

**四步法**：源自一次真实合作中用户提出的调研顺序与随后认可的研究进展报告。适用：宽泛方向细化、阶段性调研与选题汇报；已有具体问题时可跳过无关步骤。反例：只列方法名称、用早期准备索引否定后来完成的实验、把行为标签当更强的目标真值、把全部候选想法写成同等成熟的课题。源报告的场景选择、想法数量、实验数值与设备不作为通用要求。

**按证据动态聚焦**：参考 [Neel Nanda 的 Explore–Understand–Distill](https://forum.effectivealtruism.org/posts/hmBPqApDXvhLzbiFt/how-i-think-about-my-research-process-explore-understand)，采纳探索中优先增加信息、发现值得问的问题，以及新发现可使研究返回探索；参考 [Uri Alon：How to Choose a Good Scientific Problem](https://www.weizmann.ac.il/mcb/alon/sites/mcb.UriAlon/files/uploads/nurturing/howtochoosegoodproblem.pdf)，采纳分别判断研究价值与可行性、允许研究目标随发现改变。两者的个人时间安排不作为固定探索周期。[FunSearch 候选数据库实现](https://github.com/google-deepmind/funsearch/blob/main/implementation/programs_database.py)以多岛和行为分组保留不同程序路径，借鉴其避免过早只保留单一路径的做法；不把程序评分、岛屿数量或重置策略套用于通用选题。结合下述 AI Scientist-v2 的分支探索，将这些经验改写为区分方向与下一项检查、比较实质替代问题、随证据展开或聚焦；目标与评价已明确时可集中优化，不要求持续发散。

**精读 P1—P9**：核查七项学者公开策略（Keshav 三遍阅读、Eisner 边读边写、Mitzenmacher 批判性阅读、Carey 等十条规则、Datasheets、Measuring what Matters、Peyton Jones）后按适用范围吸收——采纳按目的选深度、先提取后判断、同假设下重建而不必全量运行；不按名气或星数排序，个人文件组织方式不成标准。另参考 PaperQA2、Ai2 Scholar QA、K-Dense scientific-agent-skills 三个开源仓库（只读未运行）：采纳证据收集与作答分开、先提取可定位内容再综合、先中性理解再映射主张与证据。边界：相关性评分不是证据强度，元数据测试通过不等于语义支持。去重原则：**允许的重复是填写字段，不是第二套规则**。

**深度调研与文献综合 D1—D8（2026-11-12）**：源自 [academic-research-skills](https://github.com/Imbad0202/academic-research-skills) 的 deep-research 技能（本地只读逐文件核对，未运行其检索管线）——检索式五要素与两轮筛选（deep-research/agents/bibliography_agent.md）、去重与多版本关联（其 Step 4.5）、双轴来源分级与利益冲突警示（references/source_quality_hierarchy.md）、三层引用核验＋红旗清单＋拼盘引用反模式（agents/source_verification_agent.md 及其 SKILL.md 反模式表）、矛盾五步消解与张力清单（agents/synthesis_agent.md）、失败路径（references/failure_paths.md）。采纳：工艺流程化、灰色地带记"未核验"、可调和／不可调和二分、综合矩阵角色标注、覆盖声明。边界与反例：不捆绑联网检索脚本——检索用宿主已有工具执行，结果视为待核数据；不照搬其最少篇数（full 10／quick 5）、同行评审占比、偏斜阈值等数值门槛；API 去重改写为 DOI 或题名＋年份＋作者主键的规则型关联；13 代理管线、检查点轮次与 PASS/REVISE 裁定权不进入本库，终局判断保留给研究者。

**近邻命中的处置（2026-11-12）**：来源为用户指定目标——修正 AI 在调研讨论与头脑风暴中的过度防御性新颖性否定（"已在 XX 出现，应从候选撤下"一类终局判决）。方法参照 academic-research-skills 中 devils_advocate 反证针对具体主张而非笼统质疑（deep-research/agents/devils_advocate_agent.md）与 synthesis 不做无分析矛盾陈述的做法。边界与反例：终局判断与放弃决定保留给研究者；反例双方向——直接判死想法与讨好式放宽差异都须拒绝；不引入其检查点轮次与裁定权。

**全文获取、Markdown 精读与接续成本（2026-11-12；2026-11-18 补强）**：用户明确要求真实溯源、摘要初筛后获取全文、以本地 Markdown 深读，并在全文不可得时尽早提供手动获取信息；首轮在既有 D1—D8、P1—P9、模板及协作与接续中定向补充。2026-11-18 用户重申并升格：依赖全文的精读以全文本地落盘并转换为可用 Markdown 为硬前提，下载受阻时及时暂停该精读线、批次收尾汇总全量缺口清单交用户获取、用户补入并通知后才接续；已同步 D1 获取段、D8 失败路径、SKILL 场景流程与贯穿红线及多智能体基座项目 AGENTS（R5）。反例：静默用摘要顶替全文、逐条零散索要、未等用户通知即自行推进。项目 AGENTS 只保留原则与任务路由，不统一项目状态后端。

**本地文献库入库与转换核对（2026-11-25）**：用户要求所有 Harness 在文献分析前把检索到的文献全文下载进项目文献库、合理命名分类并转 Markdown 后再深读，取不到的及时汇总交用户手动下载。核查依据：[Pitkin 等，JAMA 1999;281:1110](https://pubmed.ncbi.nlm.nih.gov/10188662/)（摘要与正文数据不一致或正文缺失 18%—68%）；Walters 与 Wilder，Sci Rep 2023;13:14045（GPT-3.5／GPT-4 生成引文虚构 55%／18%）；[Cochrane Handbook v6.3 §4.6.3 与 MECIR](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/archive/v6.3)（题名摘要初筛、可能相关者取全文、同一研究多报告关联、取不到者标待分类，纳入以全文为准）；PRISMA 2020（Page 等，BMJ 2021;372:n71，流程图分列"寻求获取"与"未获取"报告）；转换器对比 [olmOCR-bench 运行记录](https://github.com/yolow92/pagesift/blob/6aebf81523233b6ccc402546f0669ca1719d11d9/benchmarks/pdf/results-2026-10-22.md)与 [DEV 五工具对比](https://dev.to/jeromebuilds/i-benchmarked-5-open-source-pdf-to-markdown-tools-for-rag-on-real-documents-2026-4heh)（轻量转换器公式与阅读顺序弱，强转换器表格公式好但会丢脚注）。采纳：摘要只作初筛、进入分析或引用者先入库、版本关联不重复、转换器按文献类型选择并回查原件、缺口按批汇总。边界：只走合法来源；不绑定具体转换器；两份对比为第三方单次评测，只作"轻量转换器不可单独信任公式"的依据，不作排名。已写入 D1 获取段与 project-agents 模板项目硬边界。

**按主张回查原页（2026-12-14）**　用户要求保留发散讨论的空间，使重要判断可复查。实际对照发现，多行单元格可能串到相邻组，图像正确时笔记也可能写反条件。故在 P3 区分读文字和看原页，沿用原笔记记录影响。题录初筛和待查设想不要求逐页复读，已有正确的文字也不能替代依赖布局的证据。

**深读八问与断点暂停（2026-11-25）**：用户要求深入分析一律读本地 Markdown，重点理解科学问题、理论、实验方法、创新点、结果、结论、不足与讨论；取不到的文献统计后告知用户，协同分析停在断点，补入后再转换深读。核查并吸收：[Raff 的阅读步骤](https://psy311.wichita.edu/wp-content/uploads/2020/07/Raff_LSE_2016.pdf)（大问题与具体问题分开、先记结果再解释、先形成自己的解释再读讨论、最后对照摘要、查看同行评价）；[DARPA Heilmeier 问题集](https://www.darpa.mil/about/heilmeier-catechism)（现有做法的局限、新在哪里、为何能成）；NeurIPS 论文核对单（如 [2024 年论文所附核对单](https://papers.nips.cc/paper_files/paper/2024/file/b444ad72520a5f5c467343be88e352ed-Paper-Conference.pdf)：主张与贡献相符、局限、理论假设与证明、误差来源、算力）与 [2026 评审准则](https://nips.cc/Conferences/2026/ReviewerGuidelines)（原创性不限于新方法，含新认识与组合）；[Lipton 与 Steinhardt，arXiv:1807.03341](https://arxiv.org/abs/1807.03341)（区分解释与推测、指明经验增益来源、警惕装饰性数学）；李沐三遍读法（[mli/paper-reading](https://github.com/mli/paper-reading) 视频系列，本次经二手整理核对要点，未逐段核原视频：第三遍设想自己怎样做、能否做得更好）。采纳：用户八项作为交付骨架，按上述来源细化为 P2 深读八问；模板第6、7节升为核心节；D8 改为协同分析停在断点并写明断点。边界：八问是交付结构不是阅读顺序；理论、综述、定性论文按 P5 改问法，不虚构实验；这些来源是收敛的经验做法，未证明能提升理解，不作评分量表；NeurIPS 条目面向机器学习投稿，借其问法不借其合规要求。第三方 mli-paper-reading 技能（无可核许可证）只参考其主张—证据—强度账本与隐含假设、缺失对照两项批判问题，不采用其写入用户主目录与加载 CDN 的 HTML 笔记流程。

**前沿覆盖倾斜（2026-11-18）**：用户要求调研覆盖与阅读投入向最新、前沿的高质量文献倾斜，经典方法取建立原理与成熟基线所需即可，不以旧经典挤占前沿覆盖。与既有“不按新鲜度打分、近五年不能替代质量”护栏兼容：倾斜作用于覆盖与投入分配，质量判断仍以适配性与证据为准。已写入问题与创新论证“最近邻与反证”、SKILL 贯穿红线及多智能体基座项目 AGENTS（R5）。反例：整轮调研只罗列旧经典不触前沿，或以“够新”为由跳过必引的经典出处。

| 来源与核查范围 | 采纳内容 | 不适用边界 |
|---|---|---|
| [PaperQA README](https://github.com/Future-House/paper-qa/blob/main/README.md)，只读检索、证据收集、作答、索引复用与固定调用路径说明；所读 Git blob `af05b404aacd6aa3bc6792fcfb650902fc666c1f` | 复用已有材料与索引；证据收集和综合分开；减少重复处理与无效编排 | 作者对固定调用路径开销的说明不证明本项目能节省多少 token；不安装框架，不采用其评分作为科学质量认证 |
| [ScholarQA 实现](https://github.com/allenai/ai2-scholarqa-lib/blob/main/api/scholarqa/scholar_qa.py)，只读摘录、聚类、迭代综合与来源元数据相关实现；所读 Git blob `0f65304725c9e136055e271ecebb7927c30d2b5b` | 摘录—组织—综合，保留来源定位与条件 | 实现允许摘要进入证据提取，不能把其问答流程或摘录结果当作论文全文精读；不引入模型、代理或预算默认值 |
| [Docling 文档结构](https://docling-project.github.io/docling/concepts/docling_document/)及[项目说明](https://github.com/docling-project/docling/blob/main/README.md)，只读层级、文本、图表与来源信息说明 | Markdown 阅读保留原件对应、结构与来源；转换检查和理解检查分开，关键公式、表格与疑点回查原件 | 文档结构能力不保证每份转换正确，也不证明 Markdown 天然消除幻觉；不绑定转换器、不安装新工具 |

上述为文档与源码核查，未运行相关系统。规则场景走查只检查所查情形的适用性，不是成本或科研效果评测；对话轮次、文件读取量等代理指标不能冒充真实 token 或费用。题录、转换、阅读与接续字段复用既有记录，不建立第二套文献台账。

## research-execution：研究执行

**长会话接续与防御性验证止损（R24–R25）**　来自研究者对长会话多次压缩后局部实验替代原问题、以及连续通过的低增益验证挤占上下文的反馈。参考 [Pi 压缩设计](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/compaction.md) 分离目标与进展，[多轮对话研究 §7.1](https://arxiv.org/abs/2505.06120)（Laban 等，2025）提示早期过早假设造成的路径依赖仅靠事后重述只能部分恢复，[目标漂移评测](https://arxiv.org/abs/2505.02709)（Arike 等，2025）提示长上下文中模型易转向顺着近期局部模式续写，[Context Rot](https://research.trychroma.com/context-rot)（Chroma，2025）显示与当前话题高度相似的连贯过时干扰项会显著降低推理可靠性，[Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988)（ETH Zurich，2026）提示过厚上下文文件推高开销并诱发过度检查，[过度思考研究](https://arxiv.org/abs/2412.21187)（Chen 等，ICML 2025）揭示长推理模型在简单或信息饱和子问题上的边际收益递减。研究者进一步确认，口径时效存疑时由主持者按下一步的重要性决定是否核对本场用户原话。摘要与旧记录可能同源，引用和分支内容也可能误导；无须每次压缩都查历史。主动探索与追加核查分开，价值未知时可先调查。方法见 research-execution《协作与接续》《证据反馈与变更控制》和 effort-guard《过度补偿诊断与止损判据》。外部实验不证明本机效果，受邀研究隔离及正式验证要求不变。

### 投稿经验的适用条件

以下是《归档与复用》中检索问题的采纳依据。核验的是方法边界。个案的分数和命运不构成通行要求。

- **局部表现与全程成功。** 相同的分步通过率可以对应完全不同的联合成功率，见领域示例。只有需要证明全程成功时才查联合记录。局部指标本身可以是恰当目标。
- **系统比较与部件归因。** 两个部件同时变化时，同一观测差值既能由前者解释，也能由后者或交互作用解释。比较现成方案可保留整体差异，机制主张需另有识别依据。
- **样本筛选与外推。** 两个总体在入选样本上可以完全相同，在未入选部分却不同。面向明确子集的结论无需代表全体。覆盖未知时保留缺口，排除样本本身不能确定偏差方向。
- **评分权重与排名。** [Dynaboard §5.3–5.5](https://proceedings.neurips.cc/paper_files/paper/2021/file/55b1927fdafef39c48e5b73b5d61ea60-Paper.pdf#page=7)区分默认偏好、指标换算和用户选择。[期刊审稿与答复](https://nhess.copernicus.org/articles/26/5421/2026/nhess-26-5421-2026-discussion.html)及[发表版 §4.1.5](https://nhess.copernicus.org/articles/26/5421/2026/nhess-26-5421-2026.html)说明整体排序相近仍需核实指标含义。若一方在所有同向分项上均严格占优，非负归一化加权不会逆转顺序。正式规则内的描述无需证明所有偏好下均领先。
- **评分一致与评价有效性。** 多位评分者可以一致执行一条错误的单位或容差规则。独立参照与等价输入可以暴露共同偏差。仅报告评分者一致性时不扩大为有效性结论。
- **独立重复与运行重试。** [NeurIPS 作者回复](https://proceedings.neurips.cc/paper_files/paper/2019/file/fe4b8556000d0f0cae99daa5c5c5a410-AuthorFeedback.pdf)举例说明已有独立初始化能回答部分波动问题。继承状态的重试只描述该运行内的恢复。按实际变动来源选单位，不从案例继承重复次数。
- **评审意见与投稿决定。** 对照[有实质争议仍录用的综合评审](https://proceedings.neurips.cc/paper_files/paper/2019/file/fe4b8556000d0f0cae99daa5c5c5a410-MetaReview.html)及[有积极意见但未进入下一轮的期刊记录](https://nhess.copernicus.org/preprints/nhess-2022-136/)。[ICLR 2027 作者指南](https://iclr.cc/Conferences/2027/AuthorGuidelines)另允许决定前撤回。流程按具体年份和场所复核，个人意见仍可用于提出质疑。

投稿经验库由研究者和模型按当前问题自主选用。它提供可核查的先例、反例和方法边界。已有证据足以判断时，额外查阅可能只会增加成本。[选择性检索实验](https://arxiv.org/html/2610.23554v1#S5)研究了特定任务上的检索策略，不能据此设定科研通用频次。

### 研究执行的其他依据

执行域规则主要提炼自真实合作的执行教训：强基线先建立且公平（"方法是否照抄、LLM 有何必要"）、所有方法同分时从逐例预测/实际执行/证据传播/决策改变定位、方案转为绑定产物与复核版本的验收任务、复核输出独立保存防止维护操作污染已验收证据、当前证据可更新而获取与决策历史保留。

**探索与判断（含短循环五问、三层次、四类追问）**：由 [Vuk Rosić 的视频](https://www.youtube.com/watch?v=3ceJEbN2KAs)启发，吸收 [Karpathy 训练经验](https://karpathy.github.io/2019/04/25/recipe/)中的逐步理解与验证、[Neel Nanda 研究指南](https://www.alignmentforum.org/posts/jP9KDyMkchuv6tHwm/how-to-become-a-mechanistic-interpretability-researcher)中的探索/理解/提炼分工，以及 [autoresearch](https://github.com/karpathy/autoresearch/blob/068d93da75aa45f72ba482046f108241aaaf1b8e/program.md)在目标与评价已明确时的固定评价与尝试记录（不直接用其单指标取舍来形成开放研究问题）、[Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory/blob/d9017d90e329112d2a80b7712f37ee9094d2cd27/README.md)的人机分工、[AI Scientist-v2 配置](https://github.com/SakanaAI/AI-Scientist-v2/blob/96bd51617cfdbb494a9fc283af00fe090edfae48/bfts_config.yaml)的分支探索与阶段预算（在给定研究想法内探索实现；不移植自动评分、并发数或阶段配置）、[PaperQA2](https://github.com/Future-House/paper-qa/blob/b9cb21ff05529567606ebab0714562cc3bbc4d79/README.md)的候选/证据/回答分离。[HKUDS AI-Researcher](https://github.com/HKUDS/AI-Researcher/blob/15d629504b91336616e124631f32a02cd952a68a/README.md)用于核对文献—实现—评价的衔接，保留本仓库原流程。[CRUX 跟进评测](https://cruxevals.com/research-notes/crux-2-follow-up/)中两项研究的实验设计改善后仍被专家拒绝，提示研究执行、贡献判断与论文质量应分别检查。视频中的"五秒实验""十五分钟重选题"不作为通用阈值；AI 自评与多模型相互同意不替代独立验证。

**局部核查与新方法探索**　源于研究者对连续局部试验挤占方法探索的反馈。复查已有配对记录发现，同一失效在改变末端判别后可能有不同归因，局部处理方法的胜负无法决定另一项假设能否研究。与既有探索分工、分层验证和投入取舍规则合并，适用于已有授权的可逆探索。反例包括缺少合法输入、核心假设已被否定、协议规定的必要复核和充分满足目标的简单方案。此项不提供新方法有效性的证据。

**长程计划拆分与 Markdown 状态载体（2026-11-05）**：用户明确将“断点”解释为可供人和其他模型检查的短期模块任务标签，并选择 Markdown 直接承载计划、任务、状态、验收与接续。撤销“JSON 必须是唯一任务状态源”的通用规定；保留“同一任务状态只维护一次”的约束。旧 JSON 项目兼容，不迁移实际运行项目。

| 来源与核对范围 | 采纳内容 | 边界与反例 |
|---|---|---|
| 用户提供的 RWB 本地文档：AGENTS.md、docs/TASKS.md、STATUS.md、NEXT_VERSION_PLAN.md、ROADMAP.md 与 F5 任务包；只读审阅 | 计划、任务包、当前状态及验收证据分工；Markdown 任务清单持有事项状态；实现、验证、未覆盖范围分开 | 不移植角色体系、目录数量、真实预算与旧验收状态；历史任务不自动重启 |
| 用户提供的 EvoMeta Infra 本地快照：README、CLAUDE.md、task.json、run-automation.sh；未运行其调度器 | 稳定任务、依赖、逐项推进及接续记录 | passes 布尔值不足以表达待核验和受阻；其 count_remaining 将缺文件或读取失败回退为 0，作为“未知不等于完成”的反例；不采用强制开窗、终止进程或无人值守调度 |
| [Anthropic 长程代理实践](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents)（2025-11-26） | 渐进推进、实际验证与跨会话留下清楚工件 | JSON 较少被不当改写是该开发实验观察，不是 Markdown 无法可靠使用的证明；不固定任务数量或强制逐任务提交 |
| [OpenAI ExecPlans](https://developers.openai.com/cookbook/articles/codex_exec_plans)（核对时已标归档）及 [Harness engineering](https://openai.com/index/harness-engineering/) | 可持续更新的 Markdown 计划、可验证里程碑、决策记录与简短导航 | 仅取方法，不沿用旧模型推荐；不把自包含误解为每个文件重复全部上下文 |
| [Superpowers writing-plans](https://github.com/obra/superpowers/blob/main/skills/writing-plans/SKILL.md) 与 [Beads](https://github.com/gastownhall/beads)（2026-11-05读取） | 能独立验收/退回的任务边界；明确依赖、稳定 ID 与可推进任务 | 不引入完整框架、数据库、自动派发、固定时间粒度或每步 TDD 仪式 |
| [AIDE journal](https://github.com/WecoAI/aideml/blob/main/aide/journal.py)（2026-11-05读取） | 计划、尝试谱系、执行结果与评价相互关联 | 指标优化和代码树搜索不替代开放研究的问题选择与科学判断 |
| [MAST](https://arxiv.org/abs/2503.13657v3)、[METR 长任务评测](https://arxiv.org/abs/2503.14499v4)及 [Birgitta Böckeler 的工程经验](https://martinfowler.com/articles/harness-engineering.html) | 验收和任务理解失败应单独检查；事前指引与事后反馈配合；机械检查与模型判断分工 | 这些资料未验证本技能，不能据此声称 Markdown 或本次改动提高科研正确率；不外推固定时限或独立同分布的错误率 |

适用：跨多步或多会话的研究相关任务，包括复现、实现、分析和证据整理。简单工作可在一份 Markdown 中完成；输入已结构化且主要供程序消费的旧项目可以保留 JSON。真正减少冗余的是减少重复状态与无用字段，不保证 Markdown 天然节省 token。规则和工具格式分别在 research-execution 对应 references 单一维护；模板只保留待填内容。验证依据为随附的兼容与 Markdown 正反例、实际命令检查及独立接续应用检查；覆盖结构、引用和证据绑定，不认证科研正确、真实评审独立性或长程效率提升。

**执行中计划调整与验收依据（2026-11-06）**：用户进一步要求计划调整能落实到任务，而非重新生成整套状态账。核对上述 ExecPlans 的动态更新与决策记录做法后，将本库既有“同步下游”细化为按影响更新、稳定ID、拆分承接和局部重验。计划修订标识文档同步，任务要求摘要绑定局部目标、声明的关键输入、依赖、复核方式和验收条件；不把整份计划哈希绑定到所有任务。反例：只改计划未改任务、产物未变但标准已改仍沿用旧回执、重编ID切断证据、把暂缓或替代计为完成。继承旧JSON/无版本Markdown的兼容边界，但显式提示未核验的修订或要求绑定，不自动迁移。机械摘要不认证语义适用性、隐含依赖或实际复核；来源未验证本方案效果。实施以计划错位、旧回执失配、进度无关变更、承接缺失/环与隔离接续演练验证，不外推科研收益。

**按研究项目接续**　基于研究者对自主选题与简洁目录的要求，项目用自己的工作入口，讨论原话与事后判断分开，实验输入与讨论隔离。转抄共享材料状态容易让过期条目被误作现状。已有共同协议、独立项目或单篇笔记各按实际需要保留，目录名称和层数不具有普遍约束力。

**设计源与任务源二分（2026-11-25）**：用户质疑项目约定的“方案、PLAN、TASKS”三件是否冗余、方案拆成任务后是否还需保留，参照对象为 EvoMeta Infra 的 task.json。核查：EvoMeta 本地快照在任务表之外另有题目、界面参考材料与长篇 README 作需求说明；[Anthropic 长程代理实践](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) 的特性清单由输入规格展开，规格本身不被替代；[GitHub spec-kit](https://github.com/github/spec-kit/blob/main/spec-driven.md) 分 spec、plan、tasks 三层，任务由计划派生、规格是持续维护的真相源；[Kiro 规格](https://kiro.dev/docs/specs/) 为 requirements、design、tasks 三件，tasks.md 即实施计划并按依赖分波执行，任务回链需求编号；[Nygard 架构决策记录（2011）](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) 指出决策动机最难追踪，缺少理由只能盲从或盲改；SPIRIT 2013 要求方案修订注明日期，方案作为原始意图记录可与最终报告对照以发现选择性报告（[Chan 等，Ann Intern Med 2013](https://europepmc.org/backend/ptpmcrender.fcgi?accid=PMC5114123&blobtype=pdf)）。反面：[Böckeler 对 Kiro、spec-kit、Tessl 的评测](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html) 指出多份 Markdown 相互重复、审阅负担重、小问题套大流程。采纳：总体计划（方案）为唯一设计源，TASKS 为唯一状态源并以依赖表达先后，不另建只列步骤的第三份计划，README 只导航。边界：两份是默认不是下限，小任务可合为一份；不采用 passes 布尔值（理由见 2026-11-05 条）；上述来源多为软件开发经验，未证明能提高科研正确率。

### 用户指定任务的跨 Harness 执行（2026-11-07）

用户明确选择：科学讨论与方案制定保持正常对话；仅由用户指定的具体任务使用当前Codex主持、Claude Code执行、模块返回后审核的方式。授权范围内连续推进，其他窗口、旧项目及普通任务不自动启用。Markdown仍是任务状态权威；进程事件、派发摘要和回执是尝试证据，不另建任务数据库。

| 来源 | 采纳 | 边界与反例 |
|---|---|---|
| [Claude Code程序化执行](https://code.claude.com/docs/en/headless)，2026-11-07核对文档与本机help | print模式、流式结果、明确会话ID、bare模式隔离自动发现 | CLI退出0不等于业务验收；结果字段与回执还需检查。bare模式所需API凭据与订阅登录不同，不能泛称所有账户可用 |
| [Agent Teams](https://code.claude.com/docs/en/agent-teams#limitations) | 按独立产出选择并行、先串行再验证并行 | 仍有实验性及恢复限制；首版桥接使用显式前台Agent，不默认启用Teams，不声称回复结束后全部子作业必然结束 |
| [Sub-agents](https://code.claude.com/docs/en/sub-agents)、[Settings reference](https://code.claude.com/docs/en/settings-reference)、[Memory](https://code.claude.com/docs/en/memory) | 会话级自定义代理、明确工具范围、独立配置目录与自动加载控制 | 本机bare模式下即使注册代理仍缺少Agent工具；并行改用专属配置且禁用普通自动加载。托管策略仍由CLI执行，不能据此声称绕过组织约束或构成沙箱 |
| [ACP/acpx](https://github.com/openclaw/acpx)、[CCG Workflow](https://github.com/fengshao1227/ccg-workflow) | 会话身份、结构化交接、职责分开 | 保留为扩展参考，不引入新任务系统；CCG默认主控角色与本次不同；acpx自述pre-1.0，不以项目热度认证本机GLM适配 |
| [Codex App Server](https://learn.chatgpt.com/docs/app-server) | 区分会话/轮次/事件/审批及外部运行生命周期 | 用户选择当前会话主持，首版不建立后台主控；不假定可随意唤醒原桌面聊天 |
| 用户提供RWB的HARNESS_INTERFACE_COMPARISON_2026-10-19.md（只读） | 请求接纳、运行结束与业务完成分开，旧版本结果拒绝、未知效果先查询 | 不移植角色体系、存储系统或其全部运行保证 |
| [MAST](https://arxiv.org/abs/2503.13657)、[Agent Laboratory](https://arxiv.org/abs/2501.04227) | 任务定义、协作理解与验证分别处理；保留研究者反馈 | 异构模型并不自动独立，模型一致不认证科学正确；论文没有验证本机组合，不外推固定效率提升 |
| [Windows Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects) | 本次进程树归属、关闭与残留检测 | 不是文件系统沙箱；WMI/远端服务等不属于普通子代保证，首版不支持 |

工具检查覆盖声明的范围、版本、返回结构、文件变动与普通进程树；无法认证用户授权真实性、模型实际身份、科学判断和未声明依赖。显式执行约定与owner字段是协作约束，不是抵御恶意代理的安全边界。实际验证以隔离正反例、真实小任务交接和独立应用检查为准；保留失败修订和未覆盖范围，不把准备成功或模拟通过写成真实模型执行成功。

### 审核回应、收敛与历史交叉核查（2026-11-07）

用户提出执行者可再检查主持审核中的冗余，随后明确强调增加轮次的效率与稳定性成本。采用一次主审、按影响回验、快速核实合并入已有修回调用；无实质意见直接推进。已完成模块的交叉核查仅覆盖用户指定范围，以独立报告承接，不把原已验收状态改回待做。

| 核对来源 | 采纳 | 不外推的部分 |
|---|---|---|
| [Superpowers receiving-code-review](https://github.com/obra/superpowers/blob/main/skills/receiving-code-review/SKILL.md) | 先核实意见与当前实现是否相符，允许以证据反驳；检查是否引入不需要的功能 | 不照搬所有反馈不清就停下整项工作的规定，也不移植其措辞禁令；独立且明确的工作可继续 |
| [Google code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html) | 技术事实优先，区分必要修正与非强制建议，兼顾质量与推进 | 软件“足够好”不意味着可降低科研证据要求；关键未知仍需解决或限制结论 |
| [Claude Code团队的审核经验](https://claude.dev/blog/solving-code-review-at-anthropic/)（2026-10-15发布，2026-11-07读取） | 验证实际输出、以位置和证据提出问题、校验误报；后续审核聚焦变更，不重复旧发现，避免代理互相驱动无尽修回 | 这是团队自身经验，不证明本机GLM效果；不移植完整多层门禁、投票系统或默认多轮。其轮次限制不是本库统一任务配额 |
| [When and Why Does Multi-Agent Debate Fail and Does It Really Underperform? v2](https://arxiv.org/abs/2510.20963v2) | 竞争或过早共识均可能抑制有效分歧，协议应围绕可核对信息 | 属于特定评测与协议研究；不能推导跨Harness/异构模型必然降低幻觉，更不能拿模型一致替代原文、数据与测试 |

适用：已选择跨Harness的模块修回，或用户明确指定的历史产物复核。反例：每个通过模块再派一轮“确认”、每条建议都变成任务、未经核对就采纳误报、以“已有测试”回避不同边界、因达到轮次上限而放行、历史核查顺带改代码、将负面核查报告验收等同原模块通过。工具本轮未改；新规则以隔离应用演练及现有接口接入检查验证，不将减少轮次直接记成可靠性提升。

### GitHub模块记录与任务归组（2026-11-08）

用户选择以总览加模块PR改善实验过程可见性，明确PR复用既有Codex审核，通过后在指定范围内自动合并。该能力独立于跨Harness；方案认可不自动变成执行或发布授权。任务Markdown继续唯一维护状态，GitHub总览是带来源版本的派生视图。

| 来源与核对范围 | 采纳 | 边界与反例 |
|---|---|---|
| [GitHub Flow](https://docs.github.com/en/get-started/using-github/github-flow)和[Draft PR说明](https://docs.github.com/en/pull-requests/reference/pull-requests)（2026-11-07读取） | 模块开始即建立分支和草稿，持续提交有意义变化，合并后新工作另开分支；PR保存过程 | 不按每个task/随机种子建PR；PR不是任务状态源；不增加人工或模型审核层 |
| [Martin Fowler分支模式](https://martinfowler.com/articles/branching-patterns.html) | 频繁集成、维护可信主线，减少长期分叉 | 不把软件交付时长阈值套给昂贵科研实验；main可包含可信负结果，不等于科学假设获支持 |
| [Superpowers结束开发分支](https://github.com/obra/superpowers/blob/main/skills/finishing-a-development-branch/SKILL.md)及[worktree方法](https://github.com/obra/superpowers/blob/main/skills/using-git-worktrees/SKILL.md)（2026-11-07只读） | 隔离工作、核对实际集成结果 | 不移植整套审批菜单、每轮全量测试或默认嵌套worktree；本库桥接副本必须在权威目录外 |
| [GitHub CLI合并](https://cli.github.com/manual/gh_pr_merge)、[创建PR](https://cli.github.com/manual/gh_pr_create)与本机gh 2.92.0帮助 | 明确仓库/头提交、stdin多行正文、原生合并、查询恢复 | --match-head-commit不原子锁定目标基线；合并后核对父提交和内容。gh pr create --dry-run可能仍推送，不能拿它充当纯只读模拟 |
| [GitHub Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects)、[DVC实验管理](https://doc.dvc.org/user-guide/experiment-management)及[Vibe Kanban停运说明](https://www.vibekanban.com/blog/shutdown)（前轮调研） | 区分展示、实验实例和代码集成；借鉴清楚的工作入口 | 首版不引入看板同步框架、每次实验的普通分支或依赖停运项目的远程服务 |

本库分组判断以共同产出、变更关联、可共享且充分的验收、一起集成/回退是否自然为依据。机械工具仅核对ID、唯一归属及收缩后的依赖图，不能认证任务粒度、科研意义或隐含依赖。反例：把同一阶段全部任务合组、将评分正确性与性能比较混为一次通过、因一个成员完成即标整组通过、最终删除范围外文件却忽略它仍在Git中间历史、将PR关闭或合并响应超时当成完成。

实施验证使用本地bare Git远端、模拟GitHub、原任务/桥接兼容测试和独立应用检查。真实仓库尚未指定，未进行真实GitHub创建、推送或合并；模拟通过不证明所有账户权限、分支保护/合并队列或长期使用效果。检查密钥模式和文件范围只是有限预检，不声称构成操作系统沙箱或完整泄漏检测。

## paper-writing：论文写作

- **关键结果核对**　依据本地配对数据的错分子、反向表述对照。单个数字在别处出现不能证明分数和比较方向正确。改写提示可回查原文，配对二元数据可按原始判定列复算。加权指标、不同分母或未确定缺测口径时沿用项目分析方法。

**W3、W5—W9 表达与论证**：源自一套 SCI 写作经验材料（八组经验、32 项判断，逐项处理：9 项合并、4 项补充、15 项修正适用边界、4 项仅记来源）。修正为不成立为硬规则的：引言固定四段每段五行、摘要固定五句、结论固定三四句、阅读数量门槛、导师对白与个人经历。公开核对过 Nature 摘要示例、Springer Nature 结果与讨论说明、Manchester Academic Phrasebank（只作边界核对，不是合规保证）。

**A1—A7 附录分工**：区分政策（某刊会某阶段要求）、范文观察（某版本怎样安排）与本仓库建议（可迁移判断）三层——从"某论文这样写"推不出"都应这样写"。政策核对 ICML/NeurIPS/Nature 格式与 SI 说明：评审没有阅读补充材料的义务，正文自足原则（A1、A2）由此而来。七篇范文各取一点（评价原理与可执行细节分层、过程概括配实际标注指令、完整案例落实领域测试、关键负结果留正文、新评价体系分层解释、边界算例解释指标含义、多载体共同支撑论证）。教训：引用范文前先核验材料齐全。

**W9 量化参考带与 F7**：来自《SCI论文方法论手册》部分章节（按适用范围移植，板块化润色与五遍编辑法未采纳，避免与 W3—W8 分工重复）、de-ai-taste 中文信号库三类信号（结构节奏、标点排版、内容姿态）、Gopen & Swan 一句（旧信息在前、重点居尾），以及两篇交流报告重写的实测标定。**标定样本仅两篇，全部阈值为初版，随使用修正**；机械判定并入 writing_lint（rhythm/parity/layout）。2026-11-15 按 lieflat-less-ai-tone 配对复测证据重标：句长/段长均匀度实测人机无差异，段长CV与宽度带占比从失败门降为可读性警告（见下条登记），其余阈值不变。

**审稿意见路线图与回复信（2026-11-12）**：源自 [academic-research-skills](https://github.com/Imbad0202/academic-research-skills) 的 revision-coach 思想（审稿意见解析为不可变 Roadmap＋作者逐条裁决）、revision_response_template（回应—行动—变化三段结构）、rebuttal-audit（只审覆盖度不代写、不代审对错）。采纳：条目不可改写、判断变化追加不抹除、每条裁决给依据、覆盖度逐条核对。阶段要求差异核对（初投／修回／录用分治）与发表阶段版本分存参考 nature-skills 的期刊阶段门做法（初投不以生产级排版拒收；录用后补齐），具体要求以目标刊当前指南为准、登记核验日期，Nature 语境值不照搬。意见解读与排序另参考 [Rebuttal-Skill](https://github.com/TobiasLee/Rebuttal-Skill)：采纳其“推断意见背后的核心关切并交作者确认、修回可行性评估、按最可能改变审稿结论排序行动、生成式辅助先核对 venue 政策”；其两段式（先分诊后成稿）与“Direct Answer→Evidence→Revision”结构和本库路线图＋回应—行动—变化同构，不另建第二套。边界与反例：三门盲序复审与检查点轮次机制不采纳（与本库“机械／实质分层、研究者终局裁决”的既定边界一致）；不代作者决定最终提交内容。边界与反例：不引入其多代理分工与裁定权；修订状态与版本账目仍由 research-execution 技能交接与修回模板唯一维护，不建第二套状态账；回复不虚构审稿人让步、不把部分回应写成完全解决。

**统计报告完整性清单（2026-11-12）**：源自 academic-research-skills 的 statistical_reporting_standards.md（academic-paper-reviewer/references）——通用报告清单与分方法最小报告项。改写：APA 具体格式（小数位、符号样式）通用化为"报告什么"判据，格式随目标刊；补机器学习语境（划分、种子或折、曝光登记），与数据准入及 figure-craft 技能 FIG11 图注最小项同源不同粒度。边界与反例：清单管报告完整性不管结论解读（解读仍归统计推断与外推节）；缺项要么补齐要么写明不适用，不逐项打勾代替核对。

**二期对标增量（2026-11-12，本地克隆逐文件只读核对）**：以下为第一批登记之外的增量吸收，各来源采纳与边界如下。

| 来源 | 采纳 | 边界与反例 |
|---|---|---|
| [deep-research（dzhng）](https://github.com/dzhng/deep-research)（src/deep-research.ts） | 检索式绑定研究目标并逐轮收窄（D1）、学习点蒸馏且必须带来源映射（D2） | 其 learnings 无来源映射、单查询失败静默吞掉、字符串弱去重作为反例登记（D5/D8 不重蹈）；广度减半等数值策略不照搬 |
| [gpt-researcher](https://github.com/assafelovic/gpt-researcher)（skills/writer.py、curator.py） | 无证据即弃权（D8）、snippet 不当全文引用（D5）、检索失败留痕（D8） | 其多代理编排与来源策展管线不进入本库 |
| [storm（stanford-oval）](https://github.com/stanford-oval/storm)（outline_generation.py 等） | 先验大纲用证据修订、章节绑定证据格（D7）、多视角提问分别记录（D1） | persona 代理化实现不采纳，视角以提问维度落地 |
| [paper-qa](https://github.com/future-house/paper-qa)（src/prompts.py） | 逐字引文锚点与位置记录、修订不沿用过期条目（D5） | 其引用键机器校验格式与 CANNOT_ANSWER 哨兵短语机制不随库分发，弃权要求以条文表达 |
| [paper-writing-skill（SNL-UCSB）](https://github.com/SNL-UCSB/paper-writing-skill) | 引言初稿作护栏、证据后重写（W1）；压缩操作记录前后字数、超半数回结构处理（W10）；整合遍历查术语漂移与首句职责（W10） | 其 M1—M18/S1—S31 双门、红队闭合门与 loop 账本不引入——本库以审查单＋交付闸门表达同类要求；闭合门以"关键问题修复复验后交付、不以轮次用尽放行"条文落地 |
| [sciwrite（labarba，Sainani 判据）](https://github.com/labarba/sciwrite) | 谓语埋没、被动三分条件、模糊指示词带名词、名词化还原（W9）；二手统计量回核一手（W7） | 香蕉规则、同义词纪律本库 W9 已有（同义词循环条目），不重复登记；摘要 move 审计以 W8 既有功能清单表达 |
| [Rebuttal-Skill](https://github.com/TobiasLee/Rebuttal-Skill)（补充） | 意见优先级四维（严重度×决策影响×共享度×解决置信）、有依据不执行实验的标注、共享意见合并回应（投稿与修回） | 会议机制（AC 私信、分数-文本不符流程、confidential note）不采纳；重投 R0—R3 积压表属会议语境，期刊转投以可行性评估覆盖 |

以上各仓库均未运行其代码；本库条文为独立改写，不含其原文。

**成稿去AI味对标增量（2026-11-15，本地克隆逐文件只读核对）**：源自 [lieflat-less-ai-tone](https://github.com/larashero3-dotcom/lieflat-less-ai-tone)（**CC BY-NC 4.0**，作者 shiujan；未运行其研究复现脚本）。两份适配脚本与条文改写在文件头与本条目署名来源并标明改动。**本仓库自 v0.3.0 起公开分发：除这两份适配脚本外仓库主体采用 MIT License；`scripts/ai_tone_detect.py` 与 `scripts/ai_tone_report.py` 随件保留上游署名与 CC BY-NC 4.0 许可证声明（协议全文见根目录 `LICENSES/` 与 `NOTICE`），NC 条款仅对这两份脚本及其改编版继续生效（CC BY-NC 4.0 无 SA 条款，不传导至周边 MIT 文件）。**

| 采纳 | 边界与反例 |
|---|---|
| W9 结构条目证据修正：rule of three 收窄为"高度同构三连"（宽口径排比无区分力）；同义词循环升级为段级同义重命名判据（≥2次/段为重灾段）；二元对比并页翻案腔表述；新增衔接零跳转（≥6连环）；冒号句收窄为"结论提示"子类 | 序数词小标题、"这意味着"复述、空转句引列表、概括替代、精确数字堆砌、漂亮词黑名单、名词化/明喻/设问/模糊量词/首先其次总之、句长段长参差——两轮实测人机无差异或反向，全部进W9"已否决特征"永不清理 |
| W9 句法新增翻译腔四种（过长前置定语约15字/的的连用、当…时从句、前置话题壳、句首连接词当路标）；句长条目改"不制造参差"；模糊指示词条目补"频率不作信号"注记 | 套语替换表保留但判据改为语义精确性（漂亮词频率不显著）；总分总八股保留为文体控制并注明非AI统计信号；显式序列词为文体要求不算AI味 |
| W10 新增成稿清理六条纪律（最小改动、信息守恒、不制造参差、结构不动、风格参考优先、改后自查） | 比喻贴切度/暗喻/拟人化喻体归人审区默认保留，模型不判贴切度；问句、设问、文学性表达、对话体不清理 |
| 新建 references/成稿去AI味检测与语义判据.md：三层分工（脚本/语义/人审）、A/B/C/X/F/H分级（按改动风险不按特征强度）、检测→报告→用户确认→改写→复测流程、语义层四项封闭判据与汇总口径、报告口径（研究显著≠本篇显著、不静默删项、保留需举证、F指纹不反推模型）、学术文体排除 | 通识判例不入库；判断纪律（封闭标签、逐条独立、兜底标签）保留但其43万次打标规模是来源研究事实，不是本库验收依据 |
| 适配脚本 scripts/ai_tone_detect.py（源自其 detect.py）与 scripts/ai_tone_report.py（源自其 report.py）：正则、阈值与人类参考值未改；新增学术文体排除（列表/表格/引用/参考文献/题注/独立公式行不计数，行内公式先剥离）；建议文案改指W9条目 | 商业授权提示段未采纳（源技能商业模式条款，非许可义务，私有科研用途不传导）；examples/ 通识案例未采纳（非学术文体且涉来源项目内容）；compare-human-ai.py、check-structure.py、check-translationese.py 研究复现脚本未采纳（检测能力已含于 detect.py，吸收即冗余） |
| writing_lint.py：段长CV与宽度带占比由失败降为警告（阈值常量同步），docstring 记录分工（lint 管交付闸门，detect 管分级候选报告） | rhythm 其余项（元话语、加粗冒号、顿号、连续同带句）阈值不变，仍为警告级；parity/layout 未动 |
| 新增 templates/成稿去AI味检测报告模板.md（空白待填）；SKILL.md 规则地图、写作流程"成稿去AI味清理"行与贯穿红线补条；report-writing 按名提及 ai_tone_detect.py（沿用 writing_lint 例外登记模式） | 检测报告是改前确认点不是交付闸门；单篇未做显著性检验不得宣称统计显著、不得断言作者是AI——此为来源结论亦为本库红线 |

验证依据：W9 变动条目与已否决清单的两轮实测数据（首轮629篇对照、复测270对同题同事实配对＋43万次语义判断）引自源仓 RESEARCH.md 与 SKILL.md，**本库未复现其研究**；适配脚本已以构造的中文学术正反例（阳性段/X级段/排除项）跑通检测、候选抽取与前后对比报告，并用旧版样张回归 writing_lint 三模块（均匀类指标降为警告后无失败误报）。参考值来自通识中文语料，学术论文语料未重标定，全部标[可调]/初版随使用修正。

**正向起草与句段工法 WC1—WC8（2026-11-25，开源对标＋分层顶刊语料量化实证＋W9/去AI味单点合一）**：起因于实测发现事后去 AI 味规则难以拦截编年流水账、百科拼盘、弱因果与说明文腔等结构病灶，且将“起草工法”与“去 AI 味”分置多份文档会引发段际咬尾 vs. 衔接零跳转、因果推进 vs. 句首连接词等规则冲突。经五项许可清晰开源仓库只读审计、一手科学写作与语篇文献核读，以及 17 篇跨层顶刊（24 节）量化与 `--deep` 依存句法实证后，将原 W9 语言、防机械腔、套语替换、已否决特征（X 级）与范文拆解统一归口至 `references/正向起草与句段工法.md`（WC1—WC8，明写四级冲突裁决优先级），`论文组织与语言规范.md` 保留 W1—W8/W10 与 W9 路由指针及终稿节奏带，`成稿去AI味检测与语义判据.md` 收敛为纯成稿冻结后审计 SOP，配套 `templates/起草前问题因果链与段落蓝图.md` 与 `scripts/prose_audit.py`（过程语料与旧版案例已从技能仓彻底清除）。

| 来源与许可证 | 采纳内容 | 边界与反例（明确不采纳） |
|---|---|---|
| [Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills)（Apache-2.0，HEAD `c300047`，本地只读 `nature-writing`、`nature-polishing` 与 `nature-shared/core/nature-introduction.md`） | 引言删去检验（Deletion Test）、精确未知句、答案晚出场、单句单职、结果肯定带数与对冲分层、无统计检验慎用 `significantly`/“显著”、中译英“译意图不译语序” | 其 20 篇 *Nature Communications* 词频为英文单刊标定，不作通用硬配额；无中文原生学术语序细则与离线量化脚本 |
| [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills)（MIT，HEAD `77e7c2c`） | 引言先逆推后顺写、按读者熟悉度选四类开篇、反“增量补丁腔”警示、一段一义与逆向大纲（注：其 `introduction.md` 与 `nature-skills` 同源，只计一次） | 偏 CV/ML 顶会叙事（强制 Teaser 图、固定 5 段），不作跨学科或学位论文硬模板 |
| [DT-wanf/SCI-Skills](https://github.com/DT-wanf/SCI-Skills)（本地 3.0.2） | 选刊、投稿前预审、数据可用性与提示词 54 供按需核对。借鉴稿件证据与读者匹配、必要修正与可选提升、补实验对应质疑、数据和代码按实际权限声明，合入《投稿与修回》。 | 概念稿只讨论潜在方向。同源写作经验不重复计入，不移植整套流程、脚本或录用预测。 |
| [134Chen/zh-literature-review-writer](https://github.com/134Chen/zh-literature-review-writer)（MIT，HEAD `1f1e393`） | 中文工科综述从物理对象/数据条件切入、6 槽位问题驱动链、去虚化总结动词、禁无据阶段标签/臆造改进链/综述里教材式科普/段尾套话帽 | **否决**“禁合并多作者同句 / 禁聚类引用”硬规（仅适配少数明文要求一句一篇的体例，顶刊鼓励概念聚合引用）；**否决**“Sub-10 AIGC Pass”（违反 W9 不为规避检测改写红线） |
| [stephenlzc/sci-introduction](https://github.com/stephenlzc/sci-introduction)（MIT，HEAD `0b0c602`） | 写前打乱作者序做去作者化主题聚类、显性分歧诊断先于缺口陈述 | 其社科“西方理论/本土语境二元对立”、强制 800–1200 字及特定引用符号不适用于理工科顶刊 |
| [K-Dense-AI/claude-scientific-writer](https://github.com/K-Dense-AI/claude-scientific-writer)（MIT，HEAD `9820740`，核读 `scientific-writing/references/writing_principles.md`） | 准确性先于流畅度、不设一刀切句长/引用密度硬配额、一词一义、离线零依赖脚本架构 | 临床医学报告清单（CONSORT/PHI）与重型 JSON 脚手架不在本技能范围 |
| 学术方法论与语篇标准：Mensh & Kording（*PLOS Comput Biol* 2017，DOI `10.1371/journal.pcbi.1005619`，已读全文 XML）、Kobak 等（*Science Advances* 2025，DOI `10.1126/sciadv.adt3813`，已读全文 XML）、Swales CARS、AllenAI SciCite（Apache-2.0）、北大 SciDTB；LCR-ADS-Lab/TAACO（CC BY-NC-SA，只借相邻句词项衔接口径，未拷代码） | 段落与全篇递归 C-C-C（语境—内容—结论）骨架、避免话题之字跳动、重起炉灶优于对坏段落小修小补、以 CARS + SciCite + Topic-Stress 作逐句剖析封闭标签 | *Science Advances* 2025 针对 1500 万篇生物医学摘要超额词表，仅佐证“LLM 留下表面风格词印记但表面去词不解决论证结构”；未将任何 CC BY-NC-SA 代码拷入本库；`shangzongjiang/paper-writer-skills` 因无明确 LICENSE 仅作方向观察未克隆 |
| 17 篇分层顶刊量化实证（24 节，含英文 OA 与中文核心顶刊；深层句法接入 [spaCy](https://github.com/explosion/spaCy) MIT 与 [TextDescriptives](https://github.com/HLasse/TextDescriptives) Apache-2.0） | 确立 5 项强区分信号：编年作者主语比（英顶刊 0%、中顶刊 10%）、单句综合引用率（英 54%–71%、中 39%）、因果/平推连接词比（顶刊 1.1–3.7）、中文术语稳定度 MTLD（中顶刊 ~78）与句际 Topic-Stress 接力（中顶刊 ~0.88），以及 `--deep` 主谓依存距离 `svDist`（英 Nature 3.05、中顶刊 2.78–3.16）与英文 Nature 短依存带（`tdDep` 3.25、`subjOff` 2.35）；补充实证确立引文槽位颗粒度（同质 1 句 1 槽占 62%–79%、精准归因允许 1 句 2 槽、反 ≥3 单篇长子句伪综合）、反同段相邻句重复单引（结合 APA 7 / IEEE / Nature 过引规范与本地 81 段中文真刊 0/34 实测）、反中文段首孤立短贴签/空宣示句（本地中文真刊段首中位 74 字、≤22 字占比 0%）、反正文叙事斜线拼接短语 `A/B`（结合 GB/T 15834—2011 §4.17、APA 7 / CMOS / IEEE / Nature 规范与本地 11.4 万字中文真刊仅 0.26/万字实测，放行单位、分数、代码/URL、固定技术缩写与受限表头）、控正文特指/强调引号 `“”`（结合 APA 7 / Nature 禁强调引号＋首现即止原则与本地 11 篇中文真刊中位 0.00/千字、均值 0.14/千字实测，放行直接引语与单次新造词首现，并同步修正 `ai_tone_detect.py` 引号 F 指纹注释避免通识/学术方向倒挂）、控正文解释性长括号夹注与括号嵌套（APA 7 / Nature，放行缩写首现、引文与统计/图表定位）、前向逻辑单调性（禁先用后定义与结论因果倒挂，区分合法章节导览）、中文正文西文/数字紧排（遵循中文期刊/学位论文排布与 GB 3101 数值—单位留空例外）、英文顶会顶刊两大正文引用体系（ICML/ICLR/ACL 著者-出版年制仅写姓 Surname vs. Nature/IEEE/GB/T 7714 顺序编码制）与文末参考文献悬挂缩进＋两端对齐（严禁分散对齐，长 URL/DOI 合理断行）及语态分工（综述主动优先、中顶刊显性被动 9.5%、Nature 引言 20.0%，中文承接焦点优先用无标记受事主语） | 属于小样本探索校准，阈值全部标为起草期诊断提示非交付失败门；实证纠偏四项直觉假说：（1）中文期刊自身仍残留弱动词套语（中位 2.6/千字），须结合 Nature/Science 零废话标准择优而学；（2）中文裸词级平均依存距离 `spacy_dep_dist_mean` 因长流水句较高（3.93–4.00），不得用作中文硬失败门；（3）“一句只能有一个引文位置”不成立（Nature 1 句 2 槽达 30.8%），真正须拦截的是句内多篇单引文长子句伪综合与同段相邻句无间隔重复单引（中间插他文、跨段或不同页码定位例外）；（4）“零被动一刀切”不成立，强行全改主动会破坏 Topic-Stress 连贯；`prose_audit.py` 默认维持纯 Python + `jieba` 零重依赖，`--deep` 按需启用 |

**方法章反软件工程过程化、公式极简自足与简朴框图增量（2026-12-07，跨会话长稿复盘＋开源横向核对）**：起因于多轮学位开题报告与方法章改写实践暴露：仅靠引言/综述规则无法阻止模型在读取代码与任务卡后将方法方案章写成“软件工程过程化说明书 / 状态机运行日志”、产生漏主语电报短句链、混入运维账务黑话与生造缩略词，或在求解节滥用跨节裸公式编号充当行文拐杖。经本地只读核对 `SNL-UCSB/paper-writing-skill`（`section_rhetorical_moves/design.md`：“Lead with the abstraction, not the implementation；禁从解析配置等底层设施起笔”）、`Master-cai/Research-Paper-Writing-Skills`（MIT，`method/example-of-the-three-elements.md`：模块“瓶颈动机→数学表示映射→机制性质”三要素）、`labarba/sciwrite`（MIT，`section-guidance.md`：引言禁泄方法细节）及 `sylvainhalle/textidote`（GPL-3.0，仅观察其剥离数学环境查行文机制，未引任何代码或依赖），并横向对比 `LifelongLazyLearner/qu-ai-wei`（MIT）、`AIScientists-Dev/academic-humanizer`（MIT）与 `crabin/paper-humanizer-skill` 后确认：本仓既有三阶段脚本链已覆盖通用套语与守恒检查，不另建第二套去 AI 味包或第四个脚本，全部原位融入 `WC4—WC6`、`W1—W5`、`M1—M4`、`F1/F3` 与 `prose_audit.py`（新增 `--section method`）。边界与反例：不禁止计算机系统或软件工程学科本身的正式术语（仅拦截将通用算法/物理问题写成运维账本与代码执行流）；合法单次“见图 1/式(4-1)”定位不计错误，仅拦截单段密集裸公式编号填空式回引与“详见第 X 章”机械缝合语；简朴纯白底框图规范面向方法架构与流程图，定量数据图配色仍按 `figure-craft` `FIG8` 执行。

## figure-craft：科研图件

**nature-figure 摘编**：契约、语义色族、刊印与渲染检查、多面板架构、图注最小项来自 nature-figure v2.8.0（Apache-2.0，本地只读摘编，未运行其脚本）；原"四原型"只保留排布骨架（定量网格、图像加定量、非对称混合），该摘编只提供数据图依据，示意图与架构图另依 FIG13—14 审读。迁移保留原边界：期刊毫米、字号与色板 hex 不作通用规则，未知填 null；AI 生图路线、后端排他约束与脚本分发不引入。

**多面板与导出要点（nature-figure，2026-11-21 复核）**：[Yuan1z0825/nature-skills](https://github.com/Yuan1z0825/nature-skills) 的技能索引与 README（只读，未读其内部全部文件）。采纳：三级面板层级（总览→偏离→关系）、最终尺寸出图、SVG 保留文本节点的 rcParams 思路、渲染后文字与图形碰撞审计的存在性。改写为 FIG7、FIG10。边界与反例：不把其模板当默认，不引入其 AI 生图与脚本分发。

**先剖面后选图（scipilot，MIT）**：[Haojae/scipilot-figure-skill](https://github.com/Haojae/scipilot-figure-skill)（只读仓库 README，未运行其脚本）。采纳：数据剖析先于绘图、按数据形态与论证目标选图、主动拦截常见错误（n<10 均值柱、双 Y 轴、饼图与 3D、彩虹色、一图多论点、缺字、标号错位）、出图后"程序＋读图"自检闭环、按最终尺寸出图。改写为 FIG2、FIG3、FIG5、FIG7—FIG11 与反模式清单。边界与反例：不把其九类配方当规则，不采用 plotly 交互路线与依赖栈；其"读图"只能补充视觉审读，不能替代文本提取与尺寸实测。

**期刊图件规格（Nature 作者指南，2026-11-21 读取）**：[Final submission](https://www.nature.com/nature/for-authors/final-submission)。采纳：单栏 89 mm、一栏半 120—136 mm、双栏 183 mm、页深 247 mm；正文最大 7 pt、最小 5 pt、面板标号 8 pt 粗体；线宽 0.25—1 pt；照片 300—600 dpi；不转曲、不栅格化文字；RGB。用于 FIG9、FIG10 的典型值表。边界与反例：这是 Nature 单刊的现行要求，不是通用规则；投稿前必须核对目标刊当期指南与项目 submission_profile.json。

**误差条规则（Cumming、Fidler、Vaux，J Cell Biol 2007）**：[Error bars in experimental biology](https://rupress.org/jcb/article-abstract/177/1/7/34602/Error-bars-in-experimental-biology)。采纳其方向：误差条必须说明表示什么、给出 n、只用于独立重复、区分 SD 与 SEM／CI、图上比较不能只看重叠。改写为 FIG4 的四问与常见误用。边界与反例：原文面向实验生物学，未复制其数值判据；本库按统计协议与目标领域调整，不把"区间重叠"简化成显著性判据。

**小样本展示个体（Weissgerber 等，PLoS Biol 2015）**：[Beyond Bar and Line Graphs](https://journals.plos.org/plosbiology/article?id=10.1371%2Fjournal.pbio.1002128)。系统综述显示顶刊生理学论文多用均值柱与折线，掩盖分布与个体。采纳为 FIG5 的"小样本显示个体点、均值柱不作唯一表达"。边界与反例：不设"所有图必须点图"的硬规则；大样本且分布已知时汇总图仍可用，但须同时给区间。

**十条绘图规则（Rougier、Droettboom、Bourne，PLoS Comput Biol 2014）**：[Ten Simple Rules for Better Figures](https://journals.plos.org/ploscompbiol/article?id=10.1371%2Fjournal.pcbi.1003833)。采纳：先明确读者与主张、不用默认设置、不堆装饰、坐标轴标注、颜色有意义、字号可读、避免不必要的三维。改写为 FIG1、FIG8、FIG9 与反模式。边界与反例：其"不要用默认设置"不等于堆样式；规则不提供具体阈值。

**顺序可靠性与 HOPs（Hullman 等，PLoS ONE 2015）**：[Hypothetical Outcome Plots Outperform Error Bars and Violin Plots](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0142444)。采纳为 FIG4 的可选增强：判断顺序可靠性时可用分帧或动态表达，静态图仍须给区间。边界与反例：该结论来自特定读者实验，不构成一切场景都该用动画；投稿静态版式仍以静态图为准。

**色图误用（Crameri 等，Nat Commun 2020）**：[Scientific colour maps](https://www.fabiocrameri.ch/colourmaps/) 与 The misuse of colour in science communication（DOI 10.1038/s41467-020-19160-7）。采纳：感知均匀、色盲友好、灰度可读、避免彩虹与 jet。改写为 FIG8 与反模式第 5 条。边界与反例：具体色值由项目登记，不把某一套色图设成唯一正确；定性配色的语义色族优先于色图选择。

## report-writing：非论文报告

R1—R5 与风格契约卡直接提炼自两篇交流报告的重写实战（诊断证据：段长变异系数 0.38→0.45 / 0.20→0.37，单一宽度带段落从 58/80、67/71 集中降为四档分布，行首禁则 4/5 处归零，元话语 26→9 / 42→14 次）。适用：非投稿文体；判断依据是"重写是否丢事实、是否用分析腔元话话替代直接陈述"，不是篇数或字数。

**学术答辩与汇报演示双轨规范 R6（2026-12-07）**：提炼自多轮硕士开题答辩演示文稿与逐页口头汇报稿的导师审阅及修订实战，并结合 Michael Alley 的 Assertion-Evidence 科学演示认知负荷原则（完整句论断降低冗余与分心负荷，细节推导入讲稿备注）及 GitHub 开源演示技能（`PHY041/claude-skill-academic-ppt`、`hplgit/MAlley-slide-templates`、`wetlink/ppt-maker-skill`，仅对照设计边界，未引入外部生成脚本）。采纳：评委信息自足（禁引报告公式号）、单向认知递进序、屏显主谓完整句与现状页零学者人名、方案页“针对问题→方法思路”与评价指标页零公式模块框、东亚字体真加粗左对齐及 1:1 逐页口头讲稿协同。边界与反例：不强制套用美式满幅顶栏句标题覆盖国内高校固定眉栏模板；字数密度与页数随实际答辩限时调整，不设固定页数硬门槛。

## turn-report：正式结论与交付

**知识限度免责与结论先行（2026-11-20）**：来源为 [Wikipedia: Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing)（CC BY-SA，WikiProject AI Cleanup 维护；只取模式分类与其对"统计上最可能的表达"这一成因的解释，不逐字复制其文本）、[blader/humanizer](https://github.com/blader/humanizer)（MIT，26 模式；重点采纳 #22 聊天残留、#23 知识限度免责与猜测、#26 重讲读者已知并主张"先给决定"；采纳其"单一弱信号不单独触发、需与另一信号共现"的门控做法）与 Humanizer-zh（MIT，中文词表参考，实施时复核许可证）。适用于正式汇报、任务完成说明与重要变更说明，简单问答直答。边界与反例：不采纳其"加人味"目标（其 README 亦自称不试图骗过检测器），本技能只管决策是否清楚；不做作者归属判断；不删限定条件、单位与未做声明；不搬英文专属特征（破折号、弯引号、格式徽章）。

**校准而非去防御（2026-11-20）**：来源为 [Conformal Linguistic Calibration](https://arxiv.org/abs/2502.19110)（事实性与具体性之间存在可调的权衡，说明"说得更具体"与"说得更可能对"不是同一件事）、El Attar 等 2026（[arXiv 2606.04177](https://arxiv.org/abs/2606.04177)，写作特征随模型与文体变化，不宜作身份判据）与 humanizer-pro 自报的误报 0.2%、命中 3.1%（统计型检测不可靠）。采纳：五档强度映射，以及"过防御与过自信是同一错的两端"。适用：一切对外汇报的措辞强度。边界与反例：不以统计特征判定"AI 味"；不要求用户交代生成模型；未知来源文本照常按结构判；有依据的单次"可能"是准确而非防御。

**缩写首现（2026-11-20）**：来源为 [Microsoft Style Guide · Acronyms](https://learn.microsoft.com/en-us/style-guide/acronyms)（全称后接括号缩写、后续直接用、只用在读者熟悉的缩写上、不为产品名造缩写）、[IEEE 802 编辑规则](https://mentor.ieee.org/802.15/dcn/10/15-10-0324-09-0000-wg-editors-instructions.pdf)（全称小写，专名除外）与国家标准 GB/T 7713.1—2006《学位论文编写规则》及高校实施细则（中文缩略词首现注明全称，外文缩略词在译名后用圆括号注明原词全称）。采纳：首现格式、一篇一次、集中登记、单位与代码例外、全称未知标"待核"。适用：汇报、文档与图注中的术语首现。边界与反例：不复制上述文本原文；不把"展开"当义务——能用中文全称就不用缩写；不臆造英文全称；不为凑格式把单位、文件格式或代码标识符展开。

**结论先行的既有实践（2026-11-20）**：Plain Writing Act 2010 与 BLUF（Bottom Line Up Front，结论前置）作为公开先例；ASD-STE100 简化技术英语（ASD 标准，版权归 ASD，仅取"一句一义、主动语态、避免名词堆叠"的思想，不复制规则与受控词表）。内部复用 report-writing 的 R4 直接陈述、paper-writing 的 W9/W10 与成稿去 AI 味检测与语义判据（A/B/C 分级；该文件的 X 级在本技能改称 P 级，避免同名异义）、论文组织与语言规范的"缩写首次给全称、不编造缩写展开词"。边界：文档成稿仍归 W9；本技能不复制其判据，只处理交付时的结构与措辞。

**完成声明需可验（2026-11-20）**：参考 [obra/superpowers](https://github.com/obra/superpowers) 的 verification-before-completion 技能（只读，未运行），采纳"没有运行验证不得声称完成"。边界：不引入其审批菜单、每轮全量测试与嵌套流程；T2 只要求在汇报里标注证据状态，不改变项目既定的验收流程。

## effort-guard：投入与止损

**用户观察（2026-11-20）**：来源为本轮真实对话——用户指出执行模型（Codex 与 GPT 组合）在实验与项目中不估算时间、token、精力与迭代维护成本，随便开工，出错后大量测试与打补丁。用户同时提出反证条件：这样的规则会不会压制模型的发散能力。本技能即按这两条约束设计：既设止损，也不把成本闸前置到探索阶段。适用：多步、多轮或产生费用工作的过程决策。反例：以"用户已说过"为由照抄某次阈值或某项目预算。

**LLM 编码失败模式（Karpathy，2026-01）**：原帖在 X，本仓库未直接抓取；据 [DEV 社区整理](https://dev.to/evan-dong/why-your-ai-coding-assistant-keeps-overengineering-4-rules-that-actually-fix-it-d8a)、[malskill 的 code-guidelines](https://github.com/aeondave/malskill/blob/main/coding/code-guidelines/SKILL.md) 与 npm 包说明三处转述互相一致：模型替你假设且不核对、把代码与 API 复杂化、为简单需求写上千行、顺手改动与任务无关的代码。采纳其行为条目，改写为 E3 最小起点、E4 一次一处。边界与反例：二手转述，未见原文逐字；不把"少写代码"当省事借口，也不把作者的个人风格当标准。

**最简方案优先（Anthropic，2024-12）**：[Building effective agents](https://www.anthropic.com/research/building-effective-agents) 的核心句是 find the simplest solution possible, and only increase complexity when needed。原页在本机抓取失败，经一份课程转引核对（措辞一致）。采纳为 E3。边界与反例：该文面向 agent 系统设计，不构成科研投入阈值；"简单"不指代码行数少，而指组件与自主度够用即可。

**YAGNI 的时机论（Kent Beck，2026-06-24）**：[The Cost YAGNI Was Never About](https://newsletter.kentbeck.com/p/the-cost-yagni-was-never-about)（已读全文）。核心：YAGNI 不是省钱，而是期权与时间价值两笔账；提前建结构等于在信息到达前行使选择权，模型"不懂 YAGNI"，生成变便宜只让违反更便宜、理解更少。采纳为 E3、E8 与探索保护。边界与反例：YAGNI 不等于不设计，作者明言"需要就建"；本文的净现值论证借自软件设计语境，不直接换算科研投入。

**thrash 阈值与治理（Zenodo 预印本，2026-02-13）**：[Governed Agentic Coding](https://zenodo.org/records/18629666)（已读摘要与描述）。现象：循环拉长后声明失去约束力、范围溶解、执行者自授权；经济后果是反复调试、回归震荡与调用消耗。采纳其现象命名与"把停机与拒绝当一等成功"的结构建议（E5、E6）。边界与反例：单作者预印本，非同行评审；不采用其 Governor/Coder 双会话架构，也不把其阈值数字当通用标准。

**自估预算不可靠（NeurIPS 2026）**：[Budget Guard](https://neurips.cc/virtual/2026/loc/sydney/168981)（已读摘要）。长周期 agent 自报的剩余预算区间覆盖率仅 2%—52%，外置校准区间在 19 组中 18 组超过 85%；多资源环境可行性闸把每次成功成本从 $1.61M 降到 $0.87M，但单资源 token 任务只省 3%—7%。采纳：外置判据、按区间不用点估计、收益集中在时间与人工同时受限的场景（E1、E6）。边界与反例：回放而非在线部署；单一环境案例，不外推节省比例。

**预算感知（ICML 2026）**：[Towards Budget-Aware Agents](https://icml.cc/virtual/2026/67798)（页面抓取失败，仅据检索摘要）。把预算感知形式化为"中间过程能否给出剩余资源区间以及任务是否仍可完成"。采纳其问题定义，用于 E1 要求写区间。边界：未读全文，不引用其指标数值。

**有界循环原语（2025—2026 社区对照）**：[agentsop 的跨框架对照](https://github.com/agentsope/skillalchemy/blob/955562e4416c483da946e9c95a1c3974ac52df3c/skills/agentsop-bounded-loop/references/R2-cross-framework.md)列出 LangGraph `recursion_limit=25`、OpenAI Agents SDK `max_turns`，并指出"把上限调高来修循环"是已知陷阱。采纳为 E5 的"不静默放宽"。边界：第三方技能库整理，未经独立验证；不同框架语义不可直接换算。

**两次停手的工程经验（社区 CLAUDE.md）**：[claude-code-guide](https://github.com/ytrofr/claude-code-guide/blob/refs/heads/main/best-practices/BEST-PRACTICES.md) 记录"同一 bug 两次失败必须停、先追踪数据流再改"。E5 仅将反复失败视为重新诊断的信号。这是个人工程经验。有新的可复现原因时可在授权内继续，不能靠次数推断已无解。

**时间压力与创造力（Amabile 等，HBR 2002）**：[Creativity Under the Gun](https://store.hbr.org/product/creativity-under-the-gun/R0208C)（摘要与 [APA 报道](https://www.apa.org/monitor/nov02/tickingclock.html)）。九千余份工作日记显示时间压力通常降低创造性探索，而当事人常自以为更努力。采纳为探索保护：预算压力不施加在"要不要想"（第二节）。边界：人类组织研究，迁移到 agent 属类比，不作因果外推。

**约束与创造力的倒 U 形（Acar、Tarakci、van Knippenberg，2019）**：Journal of Management 45(1):96—121，DOI 10.1177/0149206318805832（读过摘要与引用）。约束过少与过多都抑制创造性产出，中等约束配合自主性最优。采纳为"只在决策点施加、强度中等"。边界：组织行为学证据，不提供可套用的数值阈值。

**重复采样的收益与瓶颈（2024）**：[Large Language Monkeys](https://arxiv.org/abs/2407.21787)（已读摘要）。覆盖率随采样数对数线性增长；SWE-bench Lite 从单次 15.9% 到 250 次 56%；无自动验证器时多数投票与奖励模型在几百样本后饱和。采纳为 E7 选择器条件与探索保护。边界与反例：编码与形式证明可自动验证，科研判断多数不可；覆盖率不等于可用性。

**可控的测试时计算（2025）**：[s1](https://ar5iv.labs.arxiv.org/html/2501.19393)。预算强制既能强制终止、也能追加"Wait"延长，可控性本身带来正向 scaling。采纳为"闸要能松开"，支撑按难度分级。边界：推理模型实验，不直接外推到工程修复循环。

**过度思考（ICML 2025）**：[Do NOT Think That Much for 2+3=?](https://icml.cc/virtual/2025/poster/45540)。长推理模型在简单问题上产生冗余推理，存在可压缩空间。采纳为按难度分级的收紧依据。边界：仅据摘要，未复现其压缩方法。

**过早收敛与多样性（类比来源）**：[Premature convergence in morphology and control co-evolution](https://produccion.siia.unam.mx/Publicaciones/ProdCientif/PublicacionFrw.aspx?id=649478)。目标驱动的搜索会丢多样性，质量-多样性类方法为对抗此点而设计。采纳为"单一判据越早介入，替代路线越少"。边界与反例：演化计算结论，迁移到研究工作流属类比，不作为 LLM 行为的直接证据。

## project-agents：项目侧 AGENTS 模板

**项目侧 AGENTS 模板（2026-11-20）**：来源为 [AGENTS.md 开放约定](https://agents.md/)与 [Codex 官方加载说明](https://learn.chatgpt.com/docs/agent-configuration/agents-md)（本文件"项目 AGENTS 入口与规则分层"条目已核）及 [HumanLayer 的指令文件经验](https://www.humanlayer.dev/blog/writing-a-good-claude-md)：项目入口保留长期原则与按需读取路由，路径由项目 README 登记，详细流程放技能内按需加载；目录发现不等于任意跨目录聊天都会加载目标项目文件。模板由一份真实项目的常驻约定抽象而来，删除全部项目名、目录、状态后端、领域参数与验收状态，只保留通用原则和任务入口。适用：新建或改造研究项目的根 AGENTS.md。边界与反例：不携带来源项目的模型、预算、题名与验收状态；不复制技能正文，避免两处维护；具体配置写在项目 README 或已启用的工具配置中；模板随仓库分发，但不参与 research-max 自身的维护判断。

**项目 AGENTS 入口与规则分层（2026-11-12）**：核对 [AGENTS.md 开放约定](https://agents.md/)与 [Codex 官方加载说明](https://learn.chatgpt.com/docs/agent-configuration/agents-md)：项目入口保留长期原则与任务路由，具体路径以项目 README 为准，详细流程按需读取；目录发现不等于任意跨目录聊天都会加载目标项目文件。参考 [HumanLayer 的指令文件经验](https://www.humanlayer.dev/blog/writing-a-good-claude-md)及 [steipete/agent-scripts 的 AGENTS.MD](https://github.com/steipete/agent-scripts/blob/main/AGENTS.MD)中的精简常驻内容、按需查阅项目资料与验证实际结果的做法，不移植其特定工具、提交习惯或授权范围。用户提供的 AGENTS 样例仅作结构参考，文档里的命令不视为当前执行指令。此次按用户确认范围统一两项目原则与路由，保留各自任务状态入口；约 80 行、8 KiB 是本次项目维护目标，不冒称官方限制。

## base-template 与基座搭配：外部工作区与支撑层（2026-12-28）

**范围定位**：`docs/pairing-with-base.md` 与 `base-template/` 只规定“如何为一个私有领域基座工作区组织入口、挂载技能、连接文献库/研究记忆/投稿经验与领域确定性框架”，不新增第八项科研技能，不改变七项技能内部规则；其中提到文献分级核验时以 `research-topic` D8 为权威，任务/关卡以 `research-execution` 为权威，汇报格式以 `turn-report` 为权威，此处只做跨组件接口约定。

- **薄常驻入口与扁平技能发现**：沿用本文件“project-agents：项目侧 AGENTS 模板”条目已核的 [AGENTS.md 开放约定](https://agents.md/)与 [Agent Skills 规范](https://agentskills.io/specification)（`<skills目录>/<name>/SKILL.md` 扁平发现、`name` 与目录名一致、渐进式披露）。按单技能子目录分别挂载比把整个方法库根目录当作 skills 目录更干净（不混入 `docs/`、`integrations/`、`examples/` 等非技能目录，支持选择性挂载）；junction/symlink 在本机共享上游源码，`--copy` 则需显式重同步。边界：目录联接与文件位置**不构成操作系统级访问隔离**；Windows junction 仅限本地目录路径。
- **角色区分与三层记录分离**：提炼自使用者在多项目科研基座（私有、不随本仓分发）中的持续实践，与 [Anthropic 多智能体研究系统的上下文工程](https://www.anthropic.com/research/multi-agent-research-system)（子代理隔离上下文、只回传必要结果）方向一致。原文归档、项目 `PLAN`/`TASKS`、可选洞见游标库三层各司其职，防止摘要与旧记录同源遮蔽最新修正；受邀独立研究、盲审与被测系统禁读禁写研究记忆库。边界：提示词禁读规则与工具权限须配合真实目录边界核对，不能宣称未做物理隔离就绝对读不到。
- **中央文献库与中性供件**：题录 `stable_id` 唯一身份与 `versions` 版本归并借鉴文献计量去重惯例（同一研究预印本/会议/期刊版不重复计为独立证据）与 [Process Run Crate](https://www.researchobject.org/workflow-run-crate/profiles/process_run_crate/) 对实体版本与活动产物的区分；`fulltext.md` 物理页锚点 + 原页回查 + 转换回执哈希对应本库“全文获取、Markdown 精读与接续成本”条目及 D8。“中性供件”（导出原件与同版全文，剥离 `notes.md`、阅读状态、批注与 `claims`）来自使用者实践中的反向教训——把主持者摘要或阅读笔记交给受邀模型会造成观点预置与假独立。边界：机构订阅 PDF、未发表手稿与他人评审材料受版权/保密约束，外发给外部云端模型前必须核实许可与当轮授权；导出供件不更新中央题录。
- **领域确定性执行框架的写权限边界**：提炼自使用者在物理任务协作系统中的工程实现与复盘（通用候选验证、事务存储、回执对账、派生配置 `--check` 防漂移），与 [spec-kit](https://github.com/github/spec-kit) 的 constitution/契约前置思想在“程序硬约束优先于自然语言承诺”上相通，但不引入其软件 SDD 阶段流程。核心边界：LLM 提案与失败解释须经确定性验证器与事务提交改变系统状态；工程自检、真实模型运行与科学结论三层分别举证；多 Agent 增量须与同预算/工具/信息条件的经典工作流与单 Agent 公平对照。反例：把报错文本原样反复喂回同一模型充当“诊断闭环”、新建空目录宣称实现未接通的研发链。
- **投稿经验库按需查阅**：与 `research-execution`《归档与复用》“投稿经验按需查阅”一节同源；此处只给外部私有经验库的索引表、决定状态术语与“案例线索→条件性提醒→通用方法”三级分级模板，不打包任何真实案例库。反例：把同一稿件的多轮审稿/重投当作多个独立证据、用非随机案例估算录用率、将单案例未核实解释直接写成通用规则。
- **仓库级许可证组合**：主体原创代码与文档采用 MIT License；`paper-writing` 中改编自 `lieflat-less-ai-tone`（CC BY-NC 4.0）的两份脚本按上游许可要求保留 CC BY-NC 4.0（见根 `NOTICE` 与 `LICENSES/`）。依据 CC 官方 4.0 模块条款，CC BY-NC 4.0 不含 SA（ShareAlike）条件，与周边 MIT 文件集合分发时不改变周边文件的 MIT 许可；但合并再分发这两份脚本时须为其单独标注许可并遵守非商业限制。
