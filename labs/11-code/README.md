# 实验 11 · 续借函数测试台

[理论教材](../../docs/11-code/README.md)　·　[互动页](../../labs/11-code/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先写用例

先按[第 11 章契约](../../docs/11-code/README.md)填写[工作纸](worksheet.csv)，选择「允许」或「不允许」。理由中写明改变了哪一项输入。也可以在[互动页](practice.html)完成。交卷后选「只测正常」，再按 T2、T3、T4 顺序加回测试。通过的候选集合在哪一步发生变化？

纸笔路线看[预录日志](../../data/fixtures/11-log.csv)，不必执行代码。表格的 F 到 J 列为五个候选。另建一列用 `=F2=$D2` 判断 P1 与预期是否一致，复制到其他行与候选。按每个候选统计不一致行，只有零条不一致才算完整通过。

## B　运行五个受信任的函数

[所有实现](../../src/easy_bench/part3/coding.py)都能直接读到。脚本只支持选择测试和 k，不接收任意候选脚本。

```bash
python labs/11-code/run.py --tests T1
python labs/11-code/run.py --tests T1 T2 T3 --k 1
python labs/11-code/run.py --demo --out work/full11
python labs/11-code/run.py --k 6
```

最后一条故意超出候选数量，应提示范围错误。其余命令按选中的用例计算。网页点「全选测试」，把滑块放回 2，下载矩阵和说明。

以下代码不调用组合公式，直接列举所有两两搭配。核对有几种组合全错，结果与公式能否对上。

```python
import sys
from itertools import combinations
sys.path.insert(0, "src")
from easy_bench.part3.coding import CANDIDATES, matrix, survivors, pass_k
good = set(survivors(matrix()))
groups = list(combinations(CANDIDATES, 2))
misses = [pair for pair in groups if good.isdisjoint(pair)]
print(sorted(good), misses)
assert 1 - len(misses)/len(groups) == pass_k(5, len(good), 2)
```

## C　扩充测试而不改原文件

先从允许输入的笛卡尔积中找出没测到的组合，按契约手写预期。用下面程序验证现有候选。

```python
import sys
from itertools import product
sys.path.insert(0, "src")
from easy_bench.part3.coding import CANDIDATES, matrix
seen = {(row["used"], row["booked"]) for row in matrix()}
for count, reserved in product([0, 1, None], [False, True, None]):
    key = ("" if count is None else str(count), "" if reserved is None else str(int(reserved)))
    if key not in seen:
        actual = {name: fn(count, reserved) for name, fn in CANDIDATES.items()}
        print(count, reserved, actual)
```

将你认为最重要的一条添加到[回归模板](../../templates/regression.md)。检查一次失败后是否影响已经通过的合法续借。

## 自测

1. T2 和 T6 都涉及预约，为何 T2 更有区分力？
2. 只允许加两条边界题，在已有 T1 上，如何暴露所有三份错误实现？这样的两题能否定位每一种错误？
3. P4 运行器启动失败，应当直接把五个候选里的正确数减 1 吗？
4. n=5、c=2 时，k 为 1、2、3、4、5 的结果分别如何？

[交卷后核对](../../solutions/11-code/README.md) · [进入第 12 章](../../docs/12-judges/README.md)
