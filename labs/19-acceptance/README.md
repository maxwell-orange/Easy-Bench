# 实验 19 · 三场评审会与五项指标看板

[理论教材](../../docs/19-acceptance/README.md)　·　[互动页](../../labs/19-acceptance/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先写规则，再开会

把[验收模板](../../templates/eval-prd.md)另存。确定判断顺序与责任角色，再看[合成事件](../../data/fixtures/19-operations.csv)。每场独立，共三场各 24 条。按 scenario 与 id 联合定位，before 和 after 为旧新完成情况，severe 仅指新版，无真实用户信息。题号到切片的映射见[样本表](../../solutions/17-benchmark/samples.csv)。

用[互动页](practice.html)判断九个提案，或在[空表](worksheet.csv)按[题面](../../data/fixtures/19-review.csv)作答，先隐藏 choice 与 reason。手算第一场预约的旧新分子，列出一条改善和一条退步。按最近秩复核 24 个时长中第 23 个值。

## B　运行门槛检查

先写一个接收完成数、严重数、预约数、总费用和 P95 的判定函数。已知严重错误同时缺延迟应暂缓，仅缺延迟应补证。再查[参考函数](../../src/easy_bench/part5/acceptance.py)。

```bash
python labs/19-acceptance/run.py --demo --out work/review19
python labs/19-acceptance/run.py --missing --out work/missing19
python labs/19-acceptance/run.py --work solutions/19-acceptance/worksheet.csv
```

在第二场勾选拿掉延迟记录，核对 missing.csv。再取消勾选，将成本上限临时滑到 9 点。这个假设只用于敏感性分析，正式评审仍按冻结的 14 点。个人原判和结果表分开下载。

```python
import sys
sys.path.insert(0,"src")
from easy_bench.part5.acceptance import observations, assess, LIMITS
batch=[r for r in observations() if r["scenario"]=="二"]
for limit in (9,10,14):
    print(limit, assess(batch,dict(LIMITS,cost=limit))["decision"])
print(assess(batch,missing=True)["decision"])
```

## C　写一份真正能交接的决定

1. 找错。「第一场预约切片持平，因此这部分可以免查」。给出逐题证据。
2. 为什么第三场只有 3 条预约退步，却有 4 条失败？与第 06 章的分母怎样对应？
3. 第二场若旧版 21/24、新版 20/24，其他条件都好，应该怎样决定？
4. 画五项指标的看板草图，每项写一个响应动作。把本实验迁移到校园时刻查询，定义一条新的严重错误与退出条件。

[交卷后核对](../../solutions/19-acceptance/README.md) · [进入第 20 章](../../docs/20-capstone/README.md)
