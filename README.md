# Easy-Bench · 从零开始学习大模型评测

**新助手比旧助手多答对一道题，你会同意上线吗？**

青禾图书馆准备更换问答助手。馆员给了你 8 条真实感十足的模拟请求、两个匿名版本的回答和一份馆规。你有 30 分钟交出一条建议，还要能向同事解释，哪条证据让你做了这个决定。

**[第一次接触评测？从一道卷外题开始](docs/start-here.md)**　｜　[第 00 章 · 多答对一道题，能上线吗？](docs/00-start/README.md)　｜　[离线练习页](labs/00-start/practice.html)　｜　[下载版工作纸](labs/00-start/worksheet.csv)

> 第 00～20 章现已可学。核心课程免费，无需账号、显卡或模型接口。HTML 在 GitHub 上会显示源码，请下载原文件后用浏览器打开。本地仓库内直接双击每章的 `practice.html`。

[人工评测与零代码路线](docs/paths/README.md)　｜　[读榜与选型](references/README.md)　｜　[Python 实验](labs/README.md)　｜　[毕业项目与评分](projects/part5.md)

## 第一篇 · 把「感觉不错」写成可验证的任务

用 10 小时走完一次评测设计。从「为什么会虚报预约成功」开始，写出可验证的任务、读懂外部基准、制定评分标准，最后交出一套含 24 道题的评测集。

| 学习章节 | 动手做什么 | 实践入口 |
|---|---|---|
| [01　大模型评测究竟在测什么](docs/01-foundations/README.md) · 2 小时 | 设计三项要求，检查六组对照 | [实验](labs/01-foundations/README.md) · [互动](labs/01-foundations/practice.html) · [解析](solutions/01-foundations/README.md) |
| [02　读懂一个 Benchmark 和一张榜单](docs/02-leaderboards/README.md) · 2 小时 | 核查 ARC-AGI-3、WBench 和六组成绩 | [实验](labs/02-leaderboards/README.md) · [互动](labs/02-leaderboards/practice.html) · [解析](solutions/02-leaderboards/README.md) |
| [03　人工评测与评分标准设计](docs/03-rubrics/README.md) · 3 小时 | 写量表，独立判 12 条回答，修订后复判 | [实验](labs/03-rubrics/README.md) · [互动](labs/03-rubrics/practice.html) · [解析](solutions/03-rubrics/README.md) |
| [04　构建评测集与维护金标准](docs/04-datasets/README.md) · 3 小时 | 处理 27 条候选，交付 12 个家族的 24 题 | [实验](labs/04-datasets/README.md) · [互动](labs/04-datasets/practice.html) · [解析](solutions/04-datasets/README.md) |

[实验操作指南](labs/README.md) · [篇末作品 A 与四题复核](projects/part1.md) · [学习路线](docs/paths/README.md)

## 第二篇 · 从打分到可复核的结论

**同样一批回答，为什么两份报告的分差不一样？** 从作品 A 的四道校准题开始，用 13 小时学习独立判分、选择指标、估计差异和回放记录。最后请另一位读者在表格里复算程序生成的报告。

| 学习章节 | 动手做什么 | 实践入口 |
|---|---|---|
| [05　标注一致性、盲评和仲裁](docs/05-agreement/README.md) · 3 小时 | 盲评 12 道新题，手算 κ，保留原判并仲裁 | [实验](labs/05-agreement/README.md) · [互动](labs/05-agreement/practice.html) · [解析](solutions/05-agreement/README.md) |
| [06　指标、分母和聚合方式](docs/06-metrics/README.md) · 3 小时 | 分析拒答，调整流量权重与平局规则 | [实验](labs/06-metrics/README.md) · [互动](labs/06-metrics/practice.html) · [解析](solutions/06-metrics/README.md) |
| [07　小样本、随机性和不确定性](docs/07-uncertainty/README.md) · 3 小时 | 从 8 题扩到 30 个家族，比较两种配对抽样 | [实验](labs/07-uncertainty/README.md) · [互动](labs/07-uncertainty/practice.html) · [解析](solutions/07-uncertainty/README.md) |
| [08　从零搭建一个最小评测程序](docs/08-runner/README.md) · 4 小时 | 回放第 04 章的 24 题，切换评分规则、排错和断点恢复 | [实验](labs/08-runner/README.md) · [互动](labs/08-runner/practice.html) · [解析](solutions/08-runner/README.md) |

**[篇末作品 B · 让另一位读者复算你的 A/B 结论](projects/part2.md)**　·　[教学材料与数据关系](data/qinghe/README.md)　·　[术语小抄](docs/glossary/README.md)

独学时可以对照模拟评审。组队时请先各自填写原判，再看示例。第 07 章的 60 对模拟结果中，前 24 对可以在第 08 章逐题重现，另 36 对仅提供统计练习标签。

## 第三篇 · 常见能力与评分方法

**如果评分器自己也会犯错，你怎么发现？** 从第 08 章的三处改判开始，花 11 小时检查指令、知识、数学、代码和开放式回答。最后用一批单独留出的用例，核对评分规则的修订是否引起新错误。

| 学习章节 | 动手做什么 | 实践入口 |
|---|---|---|
| [09　指令遵循与确定性评分](docs/09-constraints/README.md) · 2 小时 | 拆开内容与格式，审查六类要求、18 条输出 | [实验](labs/09-constraints/README.md) · [互动](labs/09-constraints/practice.html) · [解析](solutions/09-constraints/README.md) |
| [10　知识、数学与推理评测](docs/10-reasoning/README.md) · 3 小时 | 重排六道选择题，检查六道数学题的单位、容差与抽取 | [实验](labs/10-reasoning/README.md) · [互动](labs/10-reasoning/practice.html) · [解析](solutions/10-reasoning/README.md) |
| [11　代码生成与软件工程评测](docs/11-code/README.md) · 3 小时 | 测试五个续借函数，枚举组合复算 pass@k | [实验](labs/11-code/README.md) · [互动](labs/11-code/practice.html) · [解析](solutions/11-code/README.md) |
| [12　开放式回答、偏好比较与模型裁判](docs/12-judges/README.md) · 3 小时 | 对调 12 对回答，核对两套模拟裁判的 48 条裁决，回看 WBench | [实验](labs/12-judges/README.md) · [互动](labs/12-judges/practice.html) · [解析](solutions/12-judges/README.md) |

**[篇末作品 C · 审查一套评分器](projects/part3.md)**　·　[审查模板](templates/scorer-audit.md)　·　[实验操作指南](labs/README.md)

先交个人判断，再打开参考分析。第 12 章分成 8 对校准题与 4 对复核题，请先保存校准原判并写下分流规则。想保留独立练习体验时，暂时不要查看完整参考文件。

## 第四篇 · 从单次回答走到完整系统

**读者没收到预约编号，库存却少了一间。助手该怎样确认？** 从第 00 章的 Q04 出发，用 14 小时练习查文档、标图上证据、重放工具调用、复核同义改写。最后提交一次能排除其他解释的系统复盘。

| 学习章节 | 动手做什么 | 实践入口 |
|---|---|---|
| [13　检索增强生成与长上下文](docs/13-retrieval/README.md) · 4 小时 | 查 8 篇带日期的馆规，对照 12 题的三种输入，移动关键条款 | [实验](labs/13-retrieval/README.md) · [互动](labs/13-retrieval/practice.html) · [解析](solutions/13-retrieval/README.md) |
| [14　多模态评测与证据定位](docs/14-vision/README.md) · 3 小时 | 在地图、时间表、统计图上定位 9 道题的证据，切换转写与遮挡 | [实验](labs/14-vision/README.md) · [互动](labs/14-vision/practice.html) · [解析](solutions/14-vision/README.md) |
| [15　工具调用、Agent 与任务完成](docs/15-agents/README.md) · 4 小时 | 逐步回放 6 个场景的 18 条轨迹，检查库存、重复落单和无凭据承诺 | [实验](labs/15-agents/README.md) · [互动](labs/15-agents/practice.html) · [解析](solutions/15-agents/README.md) |
| [16　鲁棒性、偏差、污染与基准饱和](docs/16-robustness/README.md) · 3 小时 | 复判 10 组三联题，查跨集重合、模板捷径和政策变更 | [实验](labs/16-robustness/README.md) · [互动](labs/16-robustness/practice.html) · [解析](solutions/16-robustness/README.md) |

**[篇末作品 D · 系统复盘](projects/part4.md)**　·　[复盘模板](templates/system-review.md)　·　[三幅原创图版与等价文字](data/visual/README.md)

四章共 49 道互动判读题。检索、图版生成、预约状态变化和统计均可在本机复算。模拟回答和动作脚本用于练习故障诊断，页面不会发起真实预约或调用模型。

## 第五篇 · 从自建 Benchmark 到产品验收

**如果总分提高、成本降低，但预约确认变得不可靠，你会怎么决定？** 用 18 小时完整走过一次基准试测、框架复算、发布评审和毕业答辩。沿用青禾的 24 题与 12 个意图家族，最后把原始证据交给另一位读者复核。

| 学习章节 | 动手做什么 | 实践入口 |
|---|---|---|
| [17　设计并发布自己的小型 Benchmark](docs/17-benchmark/README.md) · 4 小时 | 用 3 个基线试测，整理 Qinghe-Eval v0.1 本地审阅包 | [实验](labs/17-benchmark/README.md) · [互动](labs/17-benchmark/practice.html) · [解析](solutions/17-benchmark/README.md) |
| [18　框架复现、性能、成本与选型](docs/18-parity/README.md) · 3 小时 | 对齐两份 20 题日志，查出抵消的误判，选修 lm-eval 固定回放 | [实验](labs/18-parity/README.md) · [互动](labs/18-parity/practice.html) · [解析](solutions/18-parity/README.md) |
| [19　企业级评测体系与评测产品经理实战](docs/19-acceptance/README.md) · 3 小时 | 主持三场模拟评审，在五项指标看板上检查风险和缺证 | [实验](labs/19-acceptance/README.md) · [互动](labs/19-acceptance/practice.html) · [解析](solutions/19-acceptance/README.md) |
| [20　毕业设计与同行复核](docs/20-capstone/README.md) · 8 小时 | 先判 16 对再冻结，复查 8 对，提交八个目录和一页建议 | [实验](labs/20-capstone/README.md) · [互动](labs/20-capstone/practice.html) · [解析](solutions/20-capstone/README.md) |

**[领取毕业任务书](projects/part5.md)**　·　[冻结单](templates/freeze.md)　·　[评分表](templates/graduation-score.csv)　·　[复核单](templates/peer-review.md)

可选人工验收、系统诊断、读榜选型三条路线。首次独立练习请先领[匿名工作纸](labs/20-capstone/README.md)，交卷后再打开[完整示范作品](solutions/20-capstone/README.md)。示范使用公开教学材料，自查和真实同伴复核分开标记。

## 选一种学法

### 我在做人工评测

先读[五条规则](docs/00-start/README.md#rules)，再用纸笔、CSV 或离线练习页独立评分。每次扣分都写下可核实的依据。做完后与同伴对照，看看分歧来自规则还是证据。

### 我想做模型选型

拿[一页版本评审单](templates/decision.md)当作任务书。先定替换条件，再比较总分、逐题得失和严重错误。最后向负责人说明下一步需要哪三种测试。

### 我想搭评测程序

先独立完成盲评，再用 [Python 实验](labs/00-start/README.md)复算。程序会检查缺失题、错配回答和矛盾标签，再把两份位置不同的工作纸还原到同一个比较口径。

初次运行请在仓库根目录试 `python labs/00-start/run.py --help`。看到使用说明后就可以开始。每章按「正文 → 实验与互动 → 保存原判 → 解析」学习。完成第 08 章后再用同一批回答做毕业项目时，请标明接触过这些材料。

<details>
<summary>展开 00～20 章演示和测试命令，含参考结果入口，建议交卷后再用</summary>

在仓库根目录运行，每次只复制当前章节的一行。第 12 章先做校准，冻结规则后再用 `--phase verify` 打开复核结果。

```bash
python labs/00-start/run.py --demo
python labs/01-foundations/run.py --demo
python labs/02-leaderboards/run.py --demo
python labs/03-rubrics/run.py --demo
python labs/04-datasets/run.py --audit solutions/04-datasets/cases.csv solutions/04-datasets/split-manifest.csv
python labs/05-agreement/run.py --demo
python labs/06-metrics/run.py --demo
python labs/07-uncertainty/run.py --demo
python labs/08-runner/run.py --demo
python labs/09-constraints/run.py --demo
python labs/10-reasoning/run.py --demo
python labs/11-code/run.py --demo
python labs/12-judges/run.py --phase cal
python labs/13-retrieval/run.py --demo
python labs/14-vision/run.py --demo
python labs/15-agents/run.py --trace S5-2
python labs/16-robustness/run.py --demo
python labs/17-benchmark/run.py --demo
python labs/18-parity/run.py --demo
python labs/19-acceptance/run.py --demo
python labs/20-capstone/run.py --demo
python -m unittest discover -s tests -v
```

</details>

建议使用 Python 3.11 或更新版本。以上核心命令只需标准库，五篇核心练习均提供表格或离线互动。文件恢复、实际执行函数、改写工具动作和独立程序复算需要 Python。只有[第 18 章框架选修](extras/harness18.md)需另装依赖。使用个人 CSV 时请看[实验操作指南](labs/README.md)。

## 第一次学习会带走什么

1. 一张能追溯到具体规则的逐题评分表。
2. 一份区分共同通过、改善、退步和共同失败的配对统计。
3. 一条附证据的版本建议，以及三道能改变判断的新题。

**[学习路线与组队方法](docs/paths/README.md)** · [术语小抄](docs/glossary/README.md) · [练习与自测](labs/00-start/exercises.md) · [交卷后核对答案](solutions/00-start/README.md)

## 课程进度

**已完成**　[00 试学与第一次评审](docs/00-start/README.md) · 30 分钟。练习使用原创模拟数据，读者可以在电脑和手机浏览器上离线完成打分。

**五篇教材与配套练习已完成**　01～04 共 10 小时，05～08 共 13 小时，09～12 共 11 小时，13～16 共 14 小时，17～20 共 18 小时。20 章合计 66 小时，含试学章建议 66.5 小时。另拟新题、框架安装和同伴等待时间另计。

[逐章路线图](ROADMAP.md) · [版本记录](CHANGELOG.md) · [逐章复核记录（含答案）](docs/course-review.md) · [实测方法](tests/README.md)

## 让别人也能复核

- **独学或组队**　可交换两套位置相反的盲评表。只看规则独立做题，先提交判断再讨论。参见[组队流程](docs/paths/README.md)和[作品说明](projects/README.md)。
- **查原始证据**　从 [BenchHub](https://benchhub.wiki/) 返回原始论文，核对任务和指标。[阅读卡](references/README.md)附延伸练习和逐章资料。
- **参与改进**　欢迎报告无法复现的计算、易误解的规则和有启发的反例。见[共创指南](CONTRIBUTING.md)、[数据说明](data/qinghe/README.md)和[署名与许可范围](LICENSES/README.md)。

Easy-Bench 是独立建设的中文学习项目。教学成绩只用来解释评测方法，不对应任何真实厂商、模型或线上系统。
