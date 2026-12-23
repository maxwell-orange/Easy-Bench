# 实验 09 · 用 18 个例子审查评分器

[理论教材](../../docs/09-constraints/README.md)　·　[互动页](../../labs/09-constraints/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先按原要求独立判断

打开[互动页](practice.html)，为每条回答选择「通过」或「未通过」并写一句依据。原文用 JSON 字符串展示，最外面的引号用于展示，`\n` 代表实际换行。双引号前的反斜线用于转义。做完再点「交卷与实验」，保存个人表。

纸笔路线可用[六份约束](../../data/fixtures/09-tasks.csv)、[18 条回答](../../data/fixtures/09-outputs.csv)和[工作纸](worksheet.csv)。按题号找对应要求，换行单元格用 CSV 阅读器打开。记录内容、格式、整答三列，最后一列等于前两列的乘积。

## B　固定回答，切换评分器

在网页切换严格与宽松。先选 C1b，再选 C4b、C5c。预测变化，分别导出两张表。比较各列总和和 FP 的编号。终端从仓库根目录执行。

```bash
python labs/09-constraints/run.py --demo --out work/check09
python labs/09-constraints/run.py --probe C1 "14。"
python labs/09-constraints/run.py --probe C6 "#6"
python labs/09-constraints/run.py --work solutions/09-constraints/worksheet.csv
```

最后一行是文件格式演示。将路径换成个人导出的 CSV 即可核对原判。命令行不会评价理由是否成立。单条探查返回内容、格式与整答三个值。

## C　给旧规则写反例

先预测下面四行输出，再运行。你能否仅修改 `old` 使四条与严格判法相同？再提供一条没有参与调试的新输入。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part3.constraints import check

def old(s):
    return int(s.strip().removesuffix("。") == "14")

for text in ["14", "14。", "41", "14 天"]:
    print(repr(text), old(text), int(all(check("C1", text))))
```

**复习第 08 章**　以下片段直接读取上章请求，逐条验证 F08 四个回答。把宽松规则改成严格再对比。原始输出不得重写。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2 import replay
from easy_bench.part3.constraints import check
for task in replay.plan(*replay.inputs()):
    case, split, attempts = task
    if case["family_id"] == "F08":
        raw = attempts[-1]["output"]
        for relaxed, policy in enumerate(replay.POLICIES):
            actual = int(all(check("C1", raw, relaxed)))
            assert actual == replay.judge(task, policy)["score"]
        print(case["case_id"], attempts[-1]["candidate"], repr(raw))
```

## 自测

1. 十个请求各有两条规则，前五条只过内容，后五条只过格式。逐约束与整条通过率分别多少？
2. C3 允许空格分隔后，哪些原来的错误无法再被发现？
3. 输入 `{"days":14,"note":"ok"}` 是否可直接交付？先写判断，再用程序验证。
4. 如果两版总通过数相同，如何判断有没有倒退？

[交卷后核对](../../solutions/09-constraints/README.md) · [进入第 10 章](../../docs/10-reasoning/README.md)
