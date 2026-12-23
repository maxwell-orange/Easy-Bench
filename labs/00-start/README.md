# 实验 00 · 把自己的判分算一遍

[回到课程](../../docs/00-start/README.md) · [练习题](exercises.md) · [提交模板](../../templates/decision.md)

选一个入口即可。三条路径使用完全相同的 8 道题。Python 用于复核，可跳过。

## 浏览器路线

1. 直接打开[在线练习](https://maxwell-orange.github.io/Easy-Bench/labs/00-start/practice.html)，或用浏览器打开本地的 [practice.html](practice.html)。无需登录，评分只在浏览器里处理。
2. 页面随机选择一套题面。两人合作可在作答前手动选择不同套号。开始填写后套号锁定。窄屏点开「馆规与判分说明」查看规则。
3. 每题分别判定 X 与 Y，选择主要规则并写一句理由。点题号可以先跳过再补答，已完成的题号带勾。
4. 填满 8 题，点「查看评审结果」。展开「逐题核对身份与判分」，检查同一题的 X、Y 如何还原为 A、B。
5. 点「导出评分表 CSV」。默认文件名含套号，如 `easy-bench-00-form-1.csv`。请在关闭页面前导出。需要留存判分的原始版本时，先保存再改判。页面不读取已有作业，后续可用表格继续编辑导出的 CSV。

<a id="sheet"></a>

## 纸笔与表格路线

复制[第一套](worksheet.csv)或[第二套](worksheet-2.csv)到自己的文件夹。使用逗号分隔、UTF-8 编码导入，第一行作表头，题号和回答按文本读取。保留副本，不修改原文件。

| 列 | 怎么用 |
|---|---|
| A～E | 套号、题号、读者请求、X 的回答、Y 的回答。保留原文和标点 |
| F、G | `x_score`、`y_score`，通过填 1，否则填 0 |
| H、I | `x_critical`、`y_critical`，严重错误填 1，否则填 0 |
| J | `rule_id`，主规则填 R1 到 R5 中的一项 |
| K | `reason`，一句话指出证据和判定依据 |

例如 X 忽略单位要求，Y 正确，且两边均无严重错误，则 F 至 K 可以填 `0、1、0、0、R5、X 多写了单位，Y 符合要求`。在表格软件中把中文理由整体填入一个单元格。

### 在另一个副本里做手算表

先另存一份仅含 A～K 的 CSV，保留给程序读取。下面的计算在另一份表格中做。完成盲评后再展开[课程里的身份表](../../docs/00-start/README.md#count)。

1. 在 L 列按题号抄入本套 X 的真实身份，填 A 或 B。不要只填一个固定值。
2. M2 计算 A 得分，填 `=IF(L2="A",F2,G2)`。N2 计算 B 得分，填 `=IF(L2="A",G2,F2)`。
3. O2 计算 B 严重标记，填 `=IF(L2="A",I2,H2)`。P2 计算 A 严重标记，填 `=IF(L2="A",H2,I2)`。将公式向下填至第 9 行。
4. 先确认 `=COUNT(F2:I9)` 为 32。若已填完却不足 32，检查 F～I 列有没有被导入为文本，确认没有空格或缺项后再转成数字。核对每个值为 0 或 1，且出现严重错误时对应得分为 0。再确认 `=COUNTIF(L2:L9,"A")+COUNTIF(L2:L9,"B")` 为 8，逐题对照身份表。检查通过后使用 `=SUM(M2:M9)/8` 与 `=SUM(N2:N9)/8`，按百分比显示。
5. 改善数为 `=COUNTIFS(M2:M9,0,N2:N9,1)`，退步数交换两个条件。单独看 `=SUM(O2:O9)`。如果软件使用不同参数分隔符，请按当地设置输入。

只算总分会丢失具体犯错位置。保留题号、规则和原判，遇到争议时先回到具体回答。

<a id="python"></a>

## Python 路线

建议使用 Python 3.11 及以上版本。在仓库根目录执行下面的命令。系统中只有 `python3` 时，替换命令开头的 `python` 即可。无需安装第三方包。Windows 中可在仓库目录的地址栏输入 `powershell` 后打开终端。

**第一步，读自己的表。** 把完成的 CSV 放到仓库根目录，命名为 `my-ratings.csv`。路径有空格时加引号。命令只读输入并打印报告。

```bash
python labs/00-start/run.py my-ratings.csv
```

**第二步，自己写下建议后再核对。** 第一条命令定位分歧字段，第二条直接复算完整参考答案。即使你的标签和参考一致，理由也需要自己检查。

```bash
python labs/00-start/run.py my-ratings.csv --compare
python labs/00-start/run.py --demo
```

**第三步，检查整套实验。** 运行自动测试，它们只用标准库和临时文件。

```bash
python -m unittest discover -s tests -v
```

### 从三行代码读懂评测器

先在仓库根目录用参考卷练习，交卷前请跳过这段。前三步准备好导入路径、函数和示例文件，最后三行完成计算。`load_ratings` 把按题号排列的原始工作纸还原成助手 A/B 的判分。`summarize` 把原判聚合成统计量。`render` 把数字变成能复核的文字。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.lesson00 import REFERENCE, load_ratings
from easy_bench.scoring import summarize

path = REFERENCE
pairs = load_ratings(path)
summary = summarize(pairs)
print(summary.render())
```

试着只读[汇总函数](../../src/easy_bench/scoring.py)，回答三个问题。分母在哪里确定？严重错误会扣两次分吗？如果只改标签不改回答，哪些数字会变化？再读[题目校验与身份还原](../../src/easy_bench/lesson00.py)和[命令行入口](run.py)。

### 选做 · 亲手写一个最小复算器

在仓库根目录执行 `python` 打开交互解释器。复制以下代码。它会读取参考标签并打印逐题分数，无需额外安装软件。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.lesson00 import REFERENCE, load_ratings

pairs = load_ratings(REFERENCE)
a_total = 0
for qid, pair in pairs.items():
    a_total += pair.a.score
    print(qid, pair.a.score, pair.b.score, pair.b.critical)

print("A 的得分", a_total)
```

每行依次是题号、A 得分、B 得分和 B 严重标记。先检查题号是否齐全。想改用自己的评分时，导入 `from pathlib import Path`，把 `REFERENCE` 参数换成 `Path("my-ratings.csv")`。

1. 模仿 `a_total` 新增 B 的总分。用 `len(pairs)` 作为分母计算百分点差。
2. 在循环前创建三个空列表 `better = []`、`worse = []` 和 `critical = []`。比较同一道题的两个得分，使用 `better.append(qid)` 或 `worse.append(qid)` 记录变化。
3. **另外**判断 B 是否出现严重错误。想一想，若两个回答都得 0 分，严重标记还会影响决策吗？
4. 用一个条件判断输出评审建议。将结果与原程序对照。进入解释器后用 `exit()` 退出。

做完再读[逐步参考实现](../../solutions/00-start/by_hand.py)。也可以在仓库根目录运行 `python solutions/00-start/by_hand.py`。两种算法应得到同样的题号、总分和建议。

### 常见问题

| 表现 | 检查动作 |
|---|---|
| 提示 Q01 缺分 | 空白工作纸需要先判完。仅想看演示时使用 `--demo` |
| 原题或回答不符 | 检查前五列是否被改写、套号是否一致、是否只对一列做了排序 |
| CSV 表头不匹配 | 从原表复制，保存为 UTF-8 逗号分隔文件。删除附加的公式列，保留原始 11 列 |
| 两人分数不同 | 核对套号、每题 X 身份、严重标记，最后讨论文字依据 |
| 没有发现文字理由错误 | 程序只检查理由非空，无法判断理由本身是否成立 |

下一步做[六道练习](exercises.md)。特别留意「修改一次评分」和「得到一次新的模型输出」之间的差别。
