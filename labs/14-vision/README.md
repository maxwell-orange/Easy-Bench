# 实验 14 · 一次读图错误，三种解释

[理论教材](../../docs/14-vision/README.md)　·　[互动页](../../labs/14-vision/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## 先交原判

打开[互动页](practice.html)，按原图和可见摘录判断九题。需要时展开等价转写。以最早出现的可观察偏差为主标签。位置或单位记错选「读取偏差」，读对但计算或移动有误选「推理偏差」，仅违反交付格式选「格式偏差」，满足完整题面选「原图通过」。在理由里写清图版、区域和具体差异。纸笔路线使用[图版](../../data/visual/README.md)、[题目表](../../data/fixtures/14-visual.csv)和[空白表](worksheet.csv)，先遮住 expected、text、masked 和 reason。

交卷后在 V08 切换证据框，在 V02、V09 切换「原图」「等价文字」「去除证据」。对照去除证据后的回答，下载三份表。注意原判只评原图，无依据猜测另记。

## 在本地复算

先将图 A 的原图回答按题号逐一和参考比较，三题应只有一题完全相同。再给缺证组单设一列，只判是否回答「未知」。

**尝试自己实现**　从一行记录返回「原图命中、文字命中、缺证拒答、缺证仍猜、碰巧猜对」五个 0/1 值。V02 应为 (1,1,0,1,1)，V09 应为 (1,1,0,1,0)。先写自己的实现，再核对[参考矩阵代码](../../src/easy_bench/part4/vision.py)。

```bash
python labs/14-vision/run.py --demo --out work/visual14
python labs/14-vision/run.py --work solutions/14-vision/worksheet.csv
```

第二条用参考卷演示核对，用自己的 CSV 替换路径即可检查原判。打开输出的 `regions.csv`，核对 B2 的坐标。`visual-cases.csv` 留存三组回答，`error-matrix.csv` 每题一行。独立重算每张图的结果。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part4.vision import graphic, lesson, transcript
items, lab, summary, files = lesson()
for name in "ABC":
    rows = [r for r in lab["rows"] if r["asset"] == name]
    print(name, [sum(r[k] for r in rows)
                 for k in ("image_ok", "text_ok", "masked_abstain")])
print(graphic("A")[1]["B2"])
print(transcript("C"))
assert "百册" not in graphic("C", masked=True)[0]
```

读[图版生成代码](../../src/easy_bench/part4/vision.py)。试在纸上把图 C 的单位换成「十册」，柱高不变。先标出哪些题的目标答案要变，哪些不变。若实际修改素材，需同步变更题目参考、转写、模拟回答和理由，并单独编号。

## 选做　视频的抽样问题

这里用[带时间戳的事件描述](../../data/fixtures/14-frames.csv)模拟帧内容，未提供真实视频。先只看一个端点，再看两个端点，最后看完整序列。

```python
import csv
with open("data/fixtures/14-frames.csv", encoding="utf-8-sig") as stream:
    frames = list(csv.DictReader(stream))
for sample in [frames[:1], frames[::4], frames]:
    print([(f["time_s"], f["event"]) for f in sample])
```

## 复核题

1. 用 V03 和 V07 说明，为什么分数相同，修复方法却不同？
2. V06 改成只核对时刻语义，原图总分会怎样变？这个分数能直接替换旧成绩吗？
3. V02 与 V09 在缺证条件下各属于什么？把缺证组也按原答案比对会奖励什么行为？
4. 看完小车记录，给出各组允许的最强结论。另开 [MMMU 的 BenchHub 入口](https://benchhub.wiki/explore?uid=mmmu%2Fbase)，选一项配置，记录实际能查到的图像预处理和工具说明。未披露项保持未知。

**找错与迁移**　报告写道「转写后 9/9，因此原图组的五次失败都出在识字」。选择一项能推翻它的证据，再给公交时刻表设计一道区分读错与算错的题，按[图题模板](../../templates/visual.md)补一条证据记录。

[交卷后核对](../../solutions/14-vision/README.md) · [进入第 15 章](../../docs/15-agents/README.md)
