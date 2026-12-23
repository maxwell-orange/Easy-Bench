# 实验 02 · 做一次读榜复核

[读正文](../../docs/02-leaderboards/README.md) · [打开离线练习](practice.html) · [空白工作纸](worksheet.csv) · [完成后看解析](../../solutions/02-leaderboards/README.md)

## 任务 A　两张可追溯的证据卡

跟随正文 B1、B2。每张卡定位一个条目，标明日期、原表标签、实际行名和列名。可以直接记录「预算未知」。报告值无法复核时不补数。把限制写进主张，例如「仅比较同一套运行框架下的报告值」。

断网时使用以下替代材料。模拟榜「纸桥」在统一接口下记录系统春和秋各 10 题，一次作答分别成功 6 次和 7 次。另一表允许各自工具，春成功 9 次，秋未披露。模拟榜「纸舟」由两个裁判分别覆盖 8 个与 6 个系统，只有 3 个系统同名，未保存逐例输出。对这两份材料分别建卡。来源写本段标题和材料名，标明模拟。

## 任务 B　六组成绩能否直接相减

打开[模拟记录](../../data/fixtures/02-reports.csv)或互动页。表内每组都是 0～100 的通过率，均按题等权。除题面列出的差异外，运行环境、输入模板、示例数、工具和预算约定一致。评价目标是「相同协议下比较候选系统」。选择「可直接比较」「仅作背景」或「需要补证」。在理由中指出变化的具体条件，允许比较的才计算左减右。将文件另存为 `work/02.csv`。

```bash
python labs/02-leaderboards/run.py work/02.csv --compare
python labs/02-leaderboards/run.py --demo
```

程序只在你的判断与字段检查都允许时计算差值。试试下面的假设，观察什么条件能改变判定。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part1 import lesson
from easy_bench.scenarios import comparability
pair = dict(lesson(2)["tasks"][5]["record"])
print(comparability(pair))
pair["judge_a"] = "规则甲"
print(comparability(pair))
```

这是内存里的假设，不得将新填的裁判名作为原始证据。

## 自测

1. 给两个系统的平均分分别减一次，发现结果为 0，能否断言每道题评分一样？用三个样本举反例。
2. 对 B1 和 B2 分别解释一种可回答的问题和一种目前无法回答的问题。计算正文覆盖集合及离线替代例的并集。
3. 读 [HELM](https://arxiv.org/abs/2211.09110) 的多维评价思路。为图书馆选三个无法互相替代的指标，分别写出恶化时应采取的行动。

[对照答案与逐题解析](../../solutions/02-leaderboards/README.md) · [离线操作与 CSV 说明](../README.md)
