<h1 align="center">
  <img src="docs/assets/easy-bench.svg" width="100%" alt="Easy-Bench · 从零开始学习大模型评测">
</h1>

<p align="center">
  从 <strong>8 道盲评题</strong> 开始，学会读榜、设计题目，独立写出一份<strong>模型评测报告</strong>。
</p>

<p align="center">
  <a href="https://maxwell-orange.github.io/Easy-Bench/docs/00-start/"><img src="docs/assets/start.svg" alt="开始学习" width="124"></a>&nbsp;&nbsp;
  <a href="https://github.com/maxwell-orange/Easy-Bench/archive/refs/heads/main.zip"><img src="docs/assets/download.svg" alt="下载课程 ZIP" width="124"></a>
</p>

<p align="center">
  <a href="https://maxwell-orange.github.io/Easy-Bench/">在线课程</a>　·　<a href="https://maxwell-orange.github.io/Easy-Bench/labs/00-start/practice.html">直接做第 00 章练习</a>　·　<a href="docs/start-here.md">新手指南</a>
</p>

## 课程地图

**5 篇 · 21 章 · 66.5 小时**　教材和互动练习全部免费，无需显卡或模型接口。

> **[00　多答对一题，能上线吗？](docs/00-start/README.md)**<br>
> 用 30 分钟给青禾图书馆的两位助手打分，决定是否换用新版本。<br>
> [实验](labs/00-start/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/00-start/practice.html) · [工作纸](labs/00-start/worksheet.csv) · [自测](labs/00-start/exercises.md) · [解析](solutions/00-start/README.md)

<details>
<summary><code>01–04</code>&ensp;<strong>评测设计</strong>&ensp;榜单与评分量表</summary>

**第一篇 · 10 小时**　先看懂一张榜单，把「回答得好」改写成可检查的要求，再从 27 条候选中挑出 12 个题目家族。

| 章节 | 练习与解答 |
|---|---|
| [01 定义评测任务](docs/01-foundations/README.md) | [实验](labs/01-foundations/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/01-foundations/practice.html) · [解析](solutions/01-foundations/README.md) |
| [02 读懂基准榜单](docs/02-leaderboards/README.md) | [实验](labs/02-leaderboards/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/02-leaderboards/practice.html) · [解析](solutions/02-leaderboards/README.md) |
| [03 设计评分量表](docs/03-rubrics/README.md) | [实验](labs/03-rubrics/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/03-rubrics/practice.html) · [解析](solutions/03-rubrics/README.md) |
| [04 构建评测集](docs/04-datasets/README.md) | [实验](labs/04-datasets/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/04-datasets/practice.html) · [解析](solutions/04-datasets/README.md) |

[作品 A · 交付评测集与四道校准题](projects/part1.md)

</details>

<details>
<summary><code>05–08</code>&ensp;<strong>结果分析</strong>&ensp;盲评与统计推断</summary>

**第二篇 · 13 小时**　两个人给同一批回答打分，为什么得出不同结论？先查标注分歧，再查分母、抽样和程序。第 07 章的 60 对模拟结果中，前 24 对可在第 08 章逐题回放。

| 章节 | 练习与解答 |
|---|---|
| [05 盲评与仲裁](docs/05-agreement/README.md) | [实验](labs/05-agreement/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/05-agreement/practice.html) · [解析](solutions/05-agreement/README.md) |
| [06 指标与分母](docs/06-metrics/README.md) | [实验](labs/06-metrics/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/06-metrics/practice.html) · [解析](solutions/06-metrics/README.md) |
| [07 抽样与不确定性](docs/07-uncertainty/README.md) | [实验](labs/07-uncertainty/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/07-uncertainty/practice.html) · [解析](solutions/07-uncertainty/README.md) |
| [08 编写评测程序](docs/08-runner/README.md) | [实验](labs/08-runner/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/08-runner/practice.html) · [解析](solutions/08-runner/README.md) |

[作品 B · 复算 A/B 结论](projects/part2.md)

</details>

<details>
<summary><code>09–12</code>&ensp;<strong>能力评测</strong>&ensp;推理与模型裁判</summary>

**第三篇 · 11 小时**　先用格式、数学和代码题检查评分器，再交换开放题的回答顺序。第 12 章先判 8 对校准题，保存原判并冻结规则后再看 4 对复核题。

| 章节 | 练习与解答 |
|---|---|
| [09 指令遵循](docs/09-constraints/README.md) | [实验](labs/09-constraints/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/09-constraints/practice.html) · [解析](solutions/09-constraints/README.md) |
| [10 知识与推理](docs/10-reasoning/README.md) | [实验](labs/10-reasoning/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/10-reasoning/practice.html) · [解析](solutions/10-reasoning/README.md) |
| [11 代码生成](docs/11-code/README.md) | [实验](labs/11-code/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/11-code/practice.html) · [解析](solutions/11-code/README.md) |
| [12 偏好与模型裁判](docs/12-judges/README.md) | [实验](labs/12-judges/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/12-judges/practice.html) · [解析](solutions/12-judges/README.md) |

[作品 C · 评分器审查](projects/part3.md) · [审查模板](templates/scorer-audit.md)

</details>

<details>
<summary><code>13–16</code>&ensp;<strong>系统诊断</strong>&ensp;检索与工具调用</summary>

**第四篇 · 14 小时**　读者没收到预约编号，库存却少了一间。沿着原文、图片、工具轨迹和最终状态，查清问题出在哪里。所有预约动作都在本机模拟。

| 章节 | 练习与解答 |
|---|---|
| [13 检索与长文本](docs/13-retrieval/README.md) | [实验](labs/13-retrieval/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/13-retrieval/practice.html) · [解析](solutions/13-retrieval/README.md) |
| [14 多模态证据](docs/14-vision/README.md) | [实验](labs/14-vision/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/14-vision/practice.html) · [解析](solutions/14-vision/README.md) |
| [15 工具与智能体](docs/15-agents/README.md) | [实验](labs/15-agents/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/15-agents/practice.html) · [解析](solutions/15-agents/README.md) |
| [16 鲁棒性与污染](docs/16-robustness/README.md) | [实验](labs/16-robustness/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/16-robustness/practice.html) · [解析](solutions/16-robustness/README.md) |

[作品 D · 系统复盘](projects/part4.md) · [复盘模板](templates/system-review.md)

</details>

<details>
<summary><code>17–20</code>&ensp;<strong>项目实战</strong>&ensp;选型与上线验收</summary>

**第五篇 · 18 小时**　用三个基线试测自己的基准，核对两份运行日志，再主持三场模拟评审。写下哪些风险足以暂缓上线，邀请同伴复查。

| 章节 | 练习与解答 |
|---|---|
| [17 自建基准](docs/17-benchmark/README.md) | [实验](labs/17-benchmark/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/17-benchmark/practice.html) · [解析](solutions/17-benchmark/README.md) |
| [18 框架复现与成本](docs/18-parity/README.md) | [实验](labs/18-parity/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/18-parity/practice.html) · [解析](solutions/18-parity/README.md) |
| [19 产品验收](docs/19-acceptance/README.md) | [实验](labs/19-acceptance/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/19-acceptance/practice.html) · [解析](solutions/19-acceptance/README.md) |
| [20 毕业答辩](docs/20-capstone/README.md) | [实验](labs/20-capstone/README.md) · [互动](https://maxwell-orange.github.io/Easy-Bench/labs/20-capstone/practice.html) · [解析](solutions/20-capstone/README.md) |

[毕业项目 · 领取任务书与评分标准](projects/part5.md)

</details>

## 学习指南

1. **先判题**　读完[五条馆规](docs/00-start/README.md#rules)，用纸笔或浏览器给两位助手独立打分。记下每次扣分的依据。
2. **再复盘**　统计改善与退步，保存原判后再看解析。组队时先各自交卷，再讨论分歧。
3. **选路线**　[人工评测](docs/paths/README.md) · [读榜选型](references/README.md) · [Python 实验](labs/README.md) · [查术语](docs/glossary/README.md)

<details>
<summary><strong>打开离线互动页</strong>　浏览器与表格操作</summary>

在线学习请点各章的「互动」，无需下载。离线时，点页首「下载课程」并解压，打开 `labs` → `00-start` → `practice.html`。刷新会清空作答，记得先导出 CSV。手机预览无法操作时，可改用[纸笔题面](docs/00-start/README.md#blind)。

</details>

<details>
<summary><strong>用 Python 复算</strong>　环境与逐章命令</summary>

建议使用 Python 3.11 或更新版本。核心实验只需标准库，只有[第 18 章框架选修](extras/harness18.md)需要另装依赖。先在仓库根目录运行 `python labs/00-start/run.py --help`，看到说明后再跟随实验手册操作。

下列命令会显示参考结果，建议交卷后再用。每次只复制当前章节的一行。第 12 章先做校准，冻结规则后再用 `--phase verify` 查看复核结果。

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

## 毕业项目

从**人工验收、系统诊断、读榜选型**中选一个方向。先交一页[版本建议](templates/decision.md)，再请同伴从你的原始材料复算结论。见过第 08 章的同一批回答时，请在报告里注明。

1. [领取任务书](projects/part5.md)，填写[规则冻结单](templates/freeze.md)，用[匿名工作纸](labs/20-capstone/README.md)记录判断。
2. 按[评分表](templates/graduation-score.csv)自查，交换[复核单](templates/peer-review.md)后再看[示范作品](solutions/20-capstone/README.md)。

## 资料与共创

- **材料**　[数据卡](data/qinghe/README.md) · [图版](data/visual/README.md) · [作品](projects/README.md) · [任务卡](templates/task-card.md)
- **维护**　[路线图](ROADMAP.md) · [更新](CHANGELOG.md) · [复核报告](docs/course-review.md) · [测试](tests/README.md)
- **共创**　[贡献指南](CONTRIBUTING.md) · [许可](LICENSES/README.md) · [问题反馈](https://github.com/maxwell-orange/Easy-Bench/issues)

Easy-Bench 是独立建设的中文学习项目。青禾图书馆及其评测结果均为教学模拟，查阅真实榜单与原始资料可前往 [BenchHub](https://benchhub.wiki/)。

## 署名与许可

全 21 章教材和互动练习免费开放。转载课程、改编题目或复用程序时，请按材料类型查看许可。

- **原创教材与教学数据**采用 [CC BY-NC-SA 4.0](LICENSES/CC-BY-NC-SA-4.0.txt)。可用于非商业分享和改编，请保留署名、来源和许可，标明改动，分享改编作品时按相同方式共享。
- **原创代码**采用 [MIT](LICENSES/MIT.txt)。可用于商业项目，分发代码副本或实质性部分时请保留版权和许可声明。

练习页内的题目与程序分别适用上述许可。第三方资料遵循各自条款。详见[适用范围与署名示例](LICENSES/README.md)。
