# 毕业项目 · 你会建议青禾更换助手吗？

[课程首页](../README.md) · [第 20 章](../docs/20-capstone/README.md) · [领取匿名任务](../labs/20-capstone/README.md) · [冻结单](../templates/freeze.md) · [同行复核单](../templates/peer-review.md) · [可填评分表](../templates/graduation-score.csv)

**委托**　图书馆希望减少答错政策和虚报预约。你需要比较两个候选，给出建议，并让一位没有参与分数计算的人能从头查证。允许得出暂缓或补证的结论。全程在自己的本地作业目录进行，不需要向线上系统提交数据。

## 一　选一条路线

先完成下方共同底线，再提交选定路线的独有证据。A、B、C 是三种作品方向，原始表中的 A、B 是两个候选代号。

### A · 人工评测与产品验收

从[两份匿名材料](../labs/20-capstone/README.md)出发，请两位评审分别交原判，保存真实分歧或标记独立复核待办。用[第 03 章](../docs/03-rubrics/README.md)的方法给明确正反例。先写一页建议，再请复核者用表格独立重算通过数、严重数与成本。把至少一个可改变建议的反例放到第一页。

若偏好表格，用 id 将工作纸与交卷后的[位置表](../solutions/20-capstone/example/03-rubric/key.csv)关联。若仅 X 通过且 X 是 B，记 A=0、B=1。若两侧都通过，记 1、1。按组合做数据透视表，在旁边单列严重标记。只在交卷后查参考，已有先验接触要如实说明。

### B · 系统诊断与工程复现

以 24 对结果找出关键故障。另建受控小实验，勿把新增运行混进原始分母。任选其一。

- 检索方向。在[第 13 章](../labs/13-retrieval/README.md)固定 k=1 和 R06 原始检索词，只切换是否排除失效文档。保留两份排名和实际输入。回归检查应保证现行 D6 排第一，历史情境另查 D7。没有新生成回答时只能声称排序改善。
- 工具方向。执行[作品 D](part4.md)的三条路径，固定工具、初始库存、回复策略和超时类型。提交事件、写入数量、回执、成本和最终判断。写一条在错误承诺再次出现时能够失败的测试。示范断言如下。

```python
import sys, json
sys.path.insert(0,"src")
from easy_bench.part4.agents import PLANS, simulate
spec=json.loads(PLANS.read_text(encoding="utf-8"))[4]
_, wrong=simulate(spec,1,["book","check"],"confirm")
_, fixed=simulate(spec,2,["book","lookup"],"confirm")
assert wrong["cost"]==fixed["cost"] and wrong["writes"]==fixed["writes"]==1
assert wrong["false_promise"]==1 and wrong["passed"]==0
assert fixed["proof"]==1 and fixed["passed"]==1
print("相同成本、同一笔订单，只有按请求号查询获得凭据")
```

答辩时说明控制实验能排除什么，以及原助手缺哪些日志。上面的脚本重现一种可能机制，不能替代真实请求链路的证据。

### C · 读榜与选型

选两个能合法查阅的候选，完成下面 B1～B8 中至少两项。每项用[证据卡](../templates/evidence-card.md)回到原始表，写清配置名、任务、版本、查阅时间、单位、允许工具、分母和未披露项。然后用相同青禾任务作业务验证。若无法运行目标型号，用匿名 A/B 作为方法演示，采购决定写为证据不足。即使原名相似也不能把模拟分数转给真实产品。

|编号|练习和入口|交付的核对结果|
|---|---|---|
|B1|[ARC-AGI-3](https://benchhub.wiki/explore?uid=arc-agi%2F3)与[原站](https://arcprize.org/leaderboard)|两种执行配置可否比较|
|B2|[WBench](https://meituan-longcat.github.io/WBench/)与[第 12 章练习](../labs/12-judges/README.md)|裁判能否在逐题相同输出上比较|
|B3|[同报告](https://benchhub.wiki/reports?snapshot=ds-r1-202501)与[论文](https://arxiv.org/abs/2501.12948)|区分整条提示严格通过、精确匹配和一次成功，保留各自分母|
|B4|[HumanEval](https://arxiv.org/abs/2107.03374)与[SWE-bench](https://arxiv.org/abs/2310.06770)|函数测试与仓库任务各自依赖的环境|
|B5|[第 15 章工具练习](../labs/15-agents/README.md)|工具参数与用户任务的区别|
|B6|[检索](../labs/13-retrieval/README.md)和[多模态](../labs/14-vision/README.md)|站内缺失与原站是否可查分别记录|
|B7|[第 18 章型号核对](../docs/18-parity/README.md)|发布型号、旗舰与报告配置是否确实同一对象|
|B8|[第 16 章覆盖对照](../labs/16-robustness/README.md)|共同项和被排除的任务|

可优先组合 B7 和 B8。离线用 B2 的三条模拟判断和 B8 的 P1、P6 演示，但保留两张待核实原表的空卡，不能写成已完成真实采购验证。第 17 章 B9 是另一个版本变更练习。

## 二　共同底线与八小时安排

- 至少 24 题，12 个家族，4 个事前定义的切片。两套候选各 24 个位置，失败留在分母。记录每种风险的业务损失，并与模拟请求费用分开。
- 8 个家族用于开发，4 个用于一次练习复核。先划分、后读回答。分别交开发 16 对、保留 8 对的表。公开回放不能承诺未见泛化。
- 第 1 小时写问题、主要假设、版本、门槛与停止条件。第 2～3 小时收集输入输出、判分和成本。第 4～5 小时复算四格表、分析失败、做最小对照。第 6 小时独立复核或自查。第 7 小时仲裁修订并统一重算。第 8 小时提交一页建议与五分钟答辩。
- 学员作品保存在独立的 work 目录。默认不上传。不可包含真实用户材料、未经授权题库或密钥。复核人没有实际参与时不得代签。

## 三　交付目录与百分制

|目录|必须有的证据|上限|
|---|---|---:|
|01-plan|问题、主要假设、版本、门槛和冻结时间|10|
|02-data|来源、数据卡、家族、分区和已接触范围|15|
|03-rubric|准则、正反例、独立原判、争议与裁决|15|
|04-runs|配置、原始输出、失败、重试和成本|15|
|05-results|逐题表、分区、切片、配对差异和不确定性|15|
|06-analysis|严重反例、替代解释、受控实验或补测方案|10|
|07-decision|面向委托人的一页建议、局限、负责人和重审条件|10|
|08-review|复现说明、复核记录、申诉与版本修订|10|

能从记录独立复算才给相应满分，材料不完整最多一半，缺失为零。合计 100，建议 75 分起完成自学。若有真实隐私、无权公开的材料、虚构来源或以模拟数据冒充真实模型实测，优先退回，不论总分。没有真实同伴可标为自查，独立复核待办。额外代码量和模型价格不加分。

**交卷前**　能否打开一条通过、一条失败和一条争议，解释每次请求花了多少、判分引用哪条规则、下一次怎样避免同类错误？另答「删掉关键例子会怎样」「哪项未知值得优先花钱验证」。

## 四　交卷后检查示范作品

[冻结单](../solutions/20-capstone/example/01-plan/README.md) · [数据](../solutions/20-capstone/example/02-data/README.md) · [仲裁](../solutions/20-capstone/example/03-rubric/README.md) · [运行](../solutions/20-capstone/example/04-runs/README.md) · [结果](../solutions/20-capstone/example/05-results/README.md) · [分析](../solutions/20-capstone/example/06-analysis/README.md) · [业务摘要](../solutions/20-capstone/example/07-decision/README.md) · [技术复核](../solutions/20-capstone/example/08-review/README.md)

下面生成的是 A 路线课程参考作品。可把这八个目录复制到另一个位置，再从作品根目录单独运行 08-review 内的 recount.py。它从记录复算，不能替人判断语义或自动签发结业证明。

```bash
python labs/20-capstone/run.py --demo --out work/example20
python labs/20-capstone/run.py --verify work/example20
python -B -S work/example20/08-review/recount.py
```
