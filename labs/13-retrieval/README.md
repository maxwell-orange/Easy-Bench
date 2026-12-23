# 实验 13 · 一份回答，三种证据条件

[理论教材](../../docs/13-retrieval/README.md)　·　[互动页](../../labs/13-retrieval/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　按证据独立复判

打开[离线页](practice.html)按原始 top 3 逐题复核。纸笔路线准备[八篇文档](../../data/qinghe/13-documents.csv)、[问题表](../../data/fixtures/13-questions.csv)和[空白表](worksheet.csv)。先遮住 gold、need 与两种对照输出。回答列中空格隔开多条断言，`f:D2` 表示[字典](../../data/fixtures/13-claims.csv)中的 f 引用了 D2，问号代表承认资料不足并引导核实。

主诊断按以下优先级选择。无答案题先分合理拒答或无据作答。可回答题先查引用过期，再看证据是否找全。有据却作答错误选「有据未用」，答对但引错选「引用错位」。其余选「证据齐全」。同一题的次要问题写进理由。

## B　重跑检索

先在表格中按题号核对。将 R01～R04 的必要文档与原始前三篇求交集，这四题的命中列应全部为 1，任务成功列不全为 1。

**尝试自己实现**　写一个 `metrics(order, gold, k)`，依次接收排名、必要文档、截取深度，返回 hit、recall、rr 三项。先用排名 [D1,D2]、目标 [D2,D3]、k=2 检查，预期为 1、0.5、0.5。目标为空时三项留空。完成后对照[参考函数](../../src/easy_bench/part4/retrieval.py)。

```bash
python labs/13-retrieval/run.py --demo --out work/base13
python labs/13-retrieval/run.py --k 1 --out work/top1
python labs/13-retrieval/run.py --k 1 --active --out work/current13
python labs/13-retrieval/run.py --work solutions/13-retrieval/worksheet.csv
```

比较三份 `rankings.csv`。只有它们随检索条件改变。原始回放与断言表属于同一版未过滤 top 3。替换回答前必须有新运行证据。网页里切到 R06，选择前 1 篇，再开关过期过滤。切到 R09 看为什么有命中却缺了一篇。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part4.retrieval import documents, rank, metrics
docs = documents()
for query in ["代找 图书", "代找 图书 闭架", "预约"]:
    order = rank(docs, query)
    print(query, order, metrics(order, ["D4"], 3))
```

这段程序故意让目标始终为 D4，第三次是不相关的负对照。再把第三次目标换成 D3，检查首个相关位置。

## C　控制位置与长度

```bash
python labs/13-retrieval/run.py --position 5 --size 9 --out work/middle13
```

查看生成的 `passages.txt`。先保持总长不变，将关键段落放在首、中、尾。记录被阅读器看见的段落和它真正检查的范围。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part4.retrieval import position
runs = [position(i, 9) for i in (1, 5, 9)]
assert len({len("".join(parts)) for parts, found in runs}) == 1
assert all(sorted(parts) == sorted(runs[0][0]) for parts, found in runs)
print([found for parts, found in runs])
for n in (5, 9, 17):
    print(n, position((n+1)//2, n)[1])
```

## 自测与外部核验

1. 计算 R09 的 Hit@3、Recall@3 和 RR@3，并写出缺失的回答内容。
2. R04 的引用错了，为什么答案仍可得分？写一条更严格的交付门槛。
3. 两题资料不足，原始检索回答有几题做对？若只报事实支持度会漏掉什么？
4. 用[诊断树模板](../../templates/retrieval.md)给 R05 和 R06 分别写一次最小改动。再查 [LongBench v2](https://benchhub.wiki/explore?uid=longbench%2Fv2)和 [RAGBench](https://benchhub.wiki/explore?uid=ragbench-galileo%2Fbase)，按第 02 章证据卡区分本站有无成绩与原站有无材料。未见记录不能填 0。

**找错与迁移**　报告写道「过滤失效文档后，首位命中多一题，所以原始 7/12 已经提升为 8/12」。用 R06 审核这句话。再为校园食堂的跨学期价目表写一个类似反例，标明时间和需要保留的两次输出。

[交卷后核对](../../solutions/13-retrieval/README.md) · [进入第 14 章](../../docs/14-vision/README.md)
