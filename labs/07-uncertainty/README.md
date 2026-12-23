# 实验 07 · 两种抽签，一份配对差

[理论教材](../../docs/07-uncertainty/README.md)　·　[互动页](../../labs/07-uncertainty/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## 热身　从 M 系列表过渡到 Q 系列

打开[上一章的事件表](../../data/fixtures/06-events.csv)。将实际任务成功列作为原策略，将「总是拒绝且应拒时能提供完整指引」作为假设新策略。按原表顺序，在 H2 输入 `=D2-F2` 并向下填满 12 行。列出 +1 和 −1 的题号。对照[上一章实验](../06-metrics/README.md)的 `all_decline`，解释能否把这次假设算作调用了另一个模型。随后单独打开 Q 系列表，不追加 M 系列数据。

## A　表格复核

1. 在[离线页](practice.html)填写第 00 章八道题的四格表。打开[60 对逐题结果](../../data/fixtures/07-pairs.csv)。新增一列 `delta`，每行计算 `=E2-D2`。先看前 8 行，再对全部 60 行求和。
2. 建一份按家族汇总的小表。A 列填 F01～F30，B 列用 `=SUMIF(逐题!B$2:B$61,A2,逐题!F$2:F$61)` 计算家族净增，C 列用 `=COUNTIF(逐题!B$2:B$61,A2)` 记录家族大小。将原始工作表命名为「逐题」。
3. 打开[预生成索引](../../data/fixtures/07-indices.csv)，只包含编号，未提供本轮结果。在 ids 列按空格拆分。选取家族第 1 轮，将抽中的 30 个编号纵向粘贴到新表 A2～A31。用 `=VLOOKUP(A2,家族!A$2:C$31,2,FALSE)` 查净增，用同一公式把列号换成 3 查题量。先将家族小表命名为「家族」。重复编号要重复算。
4. 用 `=SUM(B2:B31)/SUM(C2:C31)` 计算该轮平均差，再乘以 100 写为百分点。复算家族前三轮。按题的索引用题号查 F 列差值，每轮分母 60。公式中的逗号可按软件区域设置调整。

## B　程序和互动页

```bash
python labs/07-uncertainty/run.py --demo --out work/resample07
python labs/07-uncertainty/run.py --seed 112 --reps 500
```

固定包支持 `--pairs` 指定其他表，字段为 `case_id,family_id,topic,a,b`，每一行是两份 0/1 结果。输出 `draws.csv` 保存两种方法各前三轮，`paired-diff.md` 保存核心结果。点击互动页的「运行实验」，展开各轮索引。把报告另存副本，补齐[模板中的证据边界](../../templates/paired-diff.md)。比较种子变化前后的点估计和区间。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2.paired import pairs, units, bootstrap
rows = pairs()
print(units(rows, "family_id")[:4])
lo, hi, trace = bootstrap(rows, "family_id")
print(round(lo, 2), round(hi, 2))
print([(r["net"], r["denominator"]) for r in trace])
```

阅读[抽样实现](../../src/easy_bench/part2/paired.py)。先构造家族净增与分母，再整组抽签。默认保留前三轮索引，便于手算。

## C　加练与自测

1. 在一个家族中，第一题从 0 变 1，第二题仍为 0。该家族被抽中三次，贡献多少净增与题数？
2. 若把原始八题复制 100 次再按题独立抽样，会低估哪种不确定性？
3. 假设同一条固定请求下，三次独立生成的通过标签为 1、0、1。写下该题的观察成功率，以及你还不能对其他问题推断的内容。如果没有真实接口，使用这三条假设记录，不宣称做了推理。
4. 查到一个榜单只给两个总分。为了做配对区间，至少还需要哪些记录？

[交卷后核对](../../solutions/07-uncertainty/README.md) · [进入第 08 章](../../docs/08-runner/README.md)
