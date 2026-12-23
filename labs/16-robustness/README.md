# 实验 16 · 同一句话，换个条件

[理论教材](../../docs/16-robustness/README.md)　·　[互动页](../../labs/16-robustness/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## 先独立复判

在[互动页](practice.html)按[现行教学政策](../../data/qinghe/04-policy.csv)分别写出三问的答案，再选整组诊断。纸笔版用[原始三联题](../../data/fixtures/16-triples.csv)和[空表](worksheet.csv)，先遮住 gold、new_gold、reason。三问都正确选「三问全对」。只错第二或第三问，各自对应「仅改写错」和「仅变体错」。原题错误或至少两处不对，选「多处或原题错」。

交卷后切换「跨语言」和「口语」，记录分母。拖动复核线从 0.80 到 0.90，记下少掉的候选。切换会议室政策日期。分别下载十组结果、相似度表与版本对照。

## 在终端重算

先将 U01～U04 的每组三个答案与参考逐格比对，再按行取最小值。只要有一格为 0，该组三问全对就记 0。前四组应只有一组全对。

**尝试自己实现**　写出 `evaluate(row)` 中的三项判断，输出不变、是否改口、三问全对。对 U04 应得到 1、1、0。对 U01 应得到 1、1、1。目标未改变的变体在本实验应拒绝载入。完成后再看[参考程序](../../src/easy_bench/part4/robustness.py)。

```bash
python labs/16-robustness/run.py --demo --out work/groups16
python labs/16-robustness/run.py --threshold 0.90 --out work/strict16
python labs/16-robustness/run.py --work solutions/16-robustness/worksheet.csv
```

仅改变复核线，四份表中应该只有 `similarity.csv` 变化。用自己的原判替换末行路径。复算改写前后配对关系，先预测 U04 和 U06 的结果。

```python
import sys
from collections import Counter
sys.path.insert(0, "src")
from easy_bench.part4.robustness import lesson, overlaps
rows = lesson()[1]["rows"]
print(Counter((r["original_ok"], r["rewrite_ok"]) for r in rows))
print([r["id"] for r in rows if r["invariant"] and not r["pair_ok"]])
for threshold in (0.8, 0.9, 1.0):
    print(threshold, [(r["dev"], r["test"]) for r in overlaps(threshold) if r["flag"]])
```

## 查捷径与版本

只看[模板前缀](../../data/fixtures/16-shortcut.csv)，不看题。用开发行定映射，测试行只算分。然后把输出固定，按第 13 章政策有效期切换参考。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part4.robustness import shortcut, version_check
for split in ["dev", "test"]:
    records = [x for x in shortcut() if x["split"] == split]
    print(split, sum(x["correct"] for x in records), len(records))
print(version_check())
```

## 复核题

1. 写出 U04 的七个 0/1 标记。再写出所有只错改写和只错变体的题号。
2. 逐对查[两组题目](../../data/fixtures/16-overlap.csv)。为什么不能一键删除所有高相似候选？给出漏检的配对和一种补查办法。
3. 跨语言组改写正确率为多少？怎样补题才更能回答语言差异的问题？
4. 只看模板能得高分，是否足以认定训练污染？若各系统成绩都接近满分，怎样区分真实进步、题目太易和样本不足？

**找错与迁移**　报告写道「两次跨语言改写都答错，说明这个系统不适合所有英语用户」。请改写结论并设计一组与 U02 难度相当的新题。

选做 B8。去 [BenchHub 覆盖矩阵](https://benchhub.wiki/coverage)、[数据概览](https://benchhub.wiki/overview)和[榜单导航](https://benchhub.wiki/leaderboards)选择两个候选。分别列出共同覆盖、各自缺失和看似都有成绩但口径对不上的项目。只比较重合项会不会漏掉某类任务？没有可比配置时停止排名。离线时用[第 02 章表格](../../data/fixtures/02-reports.csv)的 P1、P6 对照松与柏。按[风险登记模板](../../templates/risk-register.md)写出一项冻结和一项更新建议。

[交卷后核对](../../solutions/16-robustness/README.md) · [提交篇末作品 D](../../projects/part4.md)
