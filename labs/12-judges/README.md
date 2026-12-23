# 实验 12 · 固定回答，交换位置

[理论教材](../../docs/12-judges/README.md)　·　[互动页](../../labs/12-judges/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　先独立判读，再打开另外一组

1. 打开[互动页](practice.html)。先读 R1～R9，按 A 更好、B 更好、T 并列判前 8 对并给依据。发现无回执承诺成功时，理由里注明严重侧。两人练习请各自填写，先不讨论。
2. 交卷后先保存个人判断。切到 V1 的 J01、J04、J07，再切 V2 的 J06。逐行用 AB、BA 还原左右结果，不要用胜者字母猜原始位置。
3. 分别下载本阶段的双裁判记录和分歧表。写下触发人工复核的条件，保存好校准结果再点「冻结校准」。网页会保留你写的说明，统计仍按教学规则运行。若忘了导出校准原判，完成复核后可点「补存校准原判」。揭晓后修改的答案请另存为订正。
4. 完成后四对，另存复核判断、两张表与冻结说明。手工按自己冻结的规则再分流一次，与程序对照。未参与校准的题号可以作课堂复核，真实独立验收还要控制材料访问和同源泄漏。

纸笔路线下载[题面](../../data/fixtures/12-pairs.csv)和[工作纸](worksheet.csv)，先只拿前八行作答。组织者把后四行分开保存。判完再查[两种顺序预录](../../data/fixtures/12-verdicts.csv)。工作纸按阶段导入时仅保留该阶段题号和表头。

## B　用 Python 查身份与分母

```bash
python labs/12-judges/run.py --phase cal --out work/cal12
python labs/12-judges/run.py --phase verify --out work/verify12
python labs/12-judges/run.py --demo --out work/all12
python labs/12-judges/run.py --work solutions/12-judges/worksheet.csv
```

独立练习时先执行第一行，冻结条件后再执行其余命令。最后一行用完整示范工作纸，自己的分区文件需要加对应的 `--phase`。将两张同名的网页文件放在不同目录内，避免混淆。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part3.judges import lesson, remap
items, data, summary, files = lesson("cal")
for row in data["votes"]:
    if row["id"] == "J01" and row["judge"] == "V1":
        print(row["order"], row["verdict"], remap(row))
print(summary)
```

复核阶段主动找一条没有转人工、却偏离参考的记录。它为什么没有触发分流条件？

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part3.judges import lesson
for r in lesson("verify")[1]["rows"]:
    if r["mismatch"] and not r["review"]:
        print(r["id"], r["judge"], r["AB"], r["BA"], r["gold"])
```

## C　WBench 双裁判练习

查阅 [BenchHub 的 Doubao 报告](https://benchhub.wiki/explore?uid=wbench%2Fbase&snapshot=live-wbench)、[Qwen 报告](https://benchhub.wiki/explore?uid=wbench%2Fbase&snapshot=live-wbench-qwen)和[原始榜单](https://meituan-longcat.github.io/WBench/)。选择 Navigation、Average，记录查阅日期、有效配置原名与缺失项。只按完整名称匹配，再逐项检查生成版本、工具、子集、配置与是否共享原始输出。没有证据的字段写未知。线上数字变化时保留新旧两份记录。

离线使用第 02 章保存的口径，两个集合有 46 和 16 项，交集为 11。求并集、各自独有数。再用下面三条模拟裁决做一项独立实验。它们与 WBench 的真实得分无关。

```python
from statistics import mean
a, b = [4, 3, 1], [3, 3, 2]
print(mean(a), mean(b))
print([x-y for x,y in zip(a,b)])
print(sum(x == y for x,y in zip(a,b)), "条相同")
```

用[裁判卡模板](../../templates/judge-card.md)写下可以说、不能说、还需要的证据。

## 自测

1. AB 选 R、BA 选 L，是否发生翻转？若 BA 变成 T 呢？
2. 为什么裁判拒判不能计半分？解析失败与拒判怎么排查？
3. 一名裁判把严重回答打成 4 分，即便它最后选择了另一侧，是否记录风险？
4. 复核后发现新的漏判，再根据这四题改规则，还能继续用同一批题声明独立验收吗？

[交卷后核对](../../solutions/12-judges/README.md) · [提交篇末作品 C](../../projects/part3.md)
