# 第 00 章阅读卡 · 格式也能成为可验证的要求

[回到课程](../docs/00-start/README.md) · [离线加练](../extras/README.md)

**阅读问题**　怎样把一句「请按要求回答」改成两名评审都能验证的条件？

1. 打开 [BenchHub 的 IFEval 条目](https://benchhub.wiki/explore?uid=ifeval%2Fbase)。记录基准名称、版本、所选报告和查阅日期。若入口变更，在[基准检索](https://benchhub.wiki/explore)输入 IFEval。
2. 回到 Zhou 等人的原始论文 [Instruction-Following Evaluation for Large Language Models](https://arxiv.org/abs/2311.07911)。摘要举了可验证的长度和关键词次数约束。选一个例子，写出可执行的判定办法和会让它出错的边界例。
3. 对照本章「只用两个数字字符」的要求。将「恰好两个数字」与「数值确实为 14」分成两项。构造一个满足格式却没有答对的回答。
4. 用一句话说明，为什么本章的 8 题通过率不能放到 IFEval 排行榜中。

**记录模板**　主张 ____　原始出处及查阅日期 ____　任务与子集 ____　评分条件 ____　支持范围 ____　仍需核实 ____。

**核对提示**　原创图书馆题与外部基准的题目、判定器、任务组合和分母均不同。这里借用可验证约束的思想。本章没有复制原题或转录榜单成绩。离线时用第三步和[加练](../extras/README.md)完成同一学习目标。

## 教学设计参考

五篇的每项阅读都对应一个可以动手验证的问题。

| 章 | 资料 | 带着什么问题读 |
|---|---|---|
| 01 | [CheckList](https://aclanthology.org/2020.acl-main.442/) | 怎样只改一个条件，测出系统是否对它敏感？ |
| 02 | [ARC Prize 测试政策](https://arcprize.org/policy)、[WBench 原榜](https://meituan-longcat.github.io/WBench/)、[HELM](https://arxiv.org/abs/2211.09110) | 哪些运行条件和覆盖范围决定了两份成绩能否比较？ |
| 03 | [人工评价中的定义与记录](https://aclanthology.org/2020.inlg-1.23/) | 怎样让另一名评审理解并执行相同的要求？ |
| 04 | [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) | 数据发布者应如何交代来源、范围和维护条件？ |
| 05 | [Cohen’s κ 的计算](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) | 用两人的边际比例怎样算出期望一致率？ |
| 06 | [F1 的定义与参数](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.f1_score.html) | 指定正类和零分母处理后，计算结果与手算是否相同？ |
| 07 | [统计方法选择](https://aclanthology.org/P18-1128/)、[配对重采样](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html)、[McNemar 检验](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html) | 抽签时什么东西不能拆开？哪两格为配对检验提供信息？ |
| 08 | [Python 的 CSV 读写](https://docs.python.org/3/library/csv.html) | 同一条回答含双引号和换行时，怎样来回读写并保留原文？ |
| 09 | [IFEval 原文](https://arxiv.org/html/2311.07911v1) | 逐指令、逐提示、严格与宽松如何组织为四个指标？ |
| 10 | [MMLU](https://arxiv.org/abs/2009.03300)、[CMMLU](https://arxiv.org/abs/2306.09212)、[MMLU-Pro](https://arxiv.org/abs/2406.01574)、[GSM8K](https://arxiv.org/abs/2110.14168) | 语言、选项数与答案抽取分别改变了什么？ |
| 11 | [HumanEval](https://arxiv.org/abs/2107.03374)、[SWE-bench](https://arxiv.org/abs/2310.06770) | 函数级测试与仓库问题修复分别需要哪些执行证据？ |
| 12 | [MT-Bench 与 Chatbot Arena](https://arxiv.org/abs/2306.05685)、[WBench 原榜](https://meituan-longcat.github.io/WBench/) | 被评输出相同时，裁判换位和打分的差别怎样核对？ |
| 13 | [RAGAS](https://aclanthology.org/2024.eacl-demo.16/)、[Lost in the Middle](https://arxiv.org/abs/2307.03172)、[LongBench v2](https://arxiv.org/abs/2412.15204) | 关键条款在输入里，是否能保证回答正确？ |
| 14 | [MMMU](https://arxiv.org/abs/2311.16502) | 怎样用文字转写和证据区域区分读图与学科推理的困难？ |
| 15 | [BFCL](https://gorilla.cs.berkeley.edu/leaderboard.html)、[GAIA](https://arxiv.org/abs/2311.12983)、[τ-bench](https://arxiv.org/abs/2406.12045) | 参数、答案和环境状态分别能证明哪一层成功？ |
| 16 | [CheckList](https://aclanthology.org/2020.acl-main.442/)、[污染测量讨论](https://arxiv.org/abs/2310.18018)、[LiveBench](https://arxiv.org/abs/2406.19314) | 改写失败和题库重合各自支持多强的结论？ |
| 17 | [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) | 公开后还能否声明题目未见？ |
| 18 | [lm-eval 0.4.10](https://pypi.org/project/lm-eval/0.4.10/)、[任务配置](https://github.com/EleutherAI/lm-evaluation-harness/blob/v0.4.10/docs/task_guide.md)、[评测入口](https://github.com/EleutherAI/lm-evaluation-harness/blob/v0.4.10/lm_eval/evaluator.py) | 从固定输出复算到重新生成还缺什么？ |
| 19 | [Google SRE 小流量发布实践](https://sre.google/workbook/canarying-releases/) | 哪一条异常应阻止继续放量？ |
| 20 | [HELM](https://arxiv.org/abs/2211.09110) 与[毕业项目读榜任务](../projects/part5.md) | 应同时记录哪些维度才能解释质量与成本？ |

第五篇资料查阅于 2026-12-23。第 17 章 B9 关注版本变更，第 18 章 B7 核查模型身份。[毕业项目](../projects/part5.md)列有 B1～B8 的练习入口。公开网页只作选修入口，缺失项回原站核查，无法验证则保留未知。

第四篇的论文与官方页面查阅于 2026-12-23。以本地自编材料演示方法，未引入上述基准的试题或成绩。做榜单延伸练习时，从各章实验的 BenchHub 入口回到原站，记录日期、任务版本、目标、工具、样本分母与限制。网页会更新，缺失信息保持未知。

**选修说明**　第 13、14 章合做 B6，第 15 章做 B5，第 16 章做 B8。只需访问公开页面，常规网页请求会发往对应站点，无需上传作业、购买接口或提交账号信息。离线可直接复查 R06、V05、S5-2 和第 02 章 P1、P6，标明未查实时网页。

[Datawhale 的 Hello-Agents](https://github.com/datawhalechina/hello-agents) 与 [Happy-LLM](https://github.com/datawhalechina/happy-llm) 是课程组织的参考读物。两者的项目、教材和标识归各自权利人。Easy-Bench 独立编写与维护。
