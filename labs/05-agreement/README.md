# 实验 05 · 从两份原判到一轮仲裁

[理论教材](../../docs/05-agreement/README.md)　·　[互动页](../../labs/05-agreement/practice.html)　·　[实验代码](run.py)　·　[共用操作说明](../README.md)

## A　纸笔与离线页

1. 完成[作品 A 四题](../../projects/part1.md)，核对后冻结「只有完整满足才通过」的口径。用[馆规 R1～R5](../../docs/00-start/README.md#rules)。本次不涉及新政策。
2. 两位评审各自打开 [practice.html](practice.html) 或打印[12 道新题](../../data/fixtures/05-blind.csv)。题目次序随机，别透露其他人打了几分。表格用户各复制一份[空白表](worksheet.csv)，填 `label` 为 1 或 0，`reason` 写证据。
3. 交卷后离线页自动对照**模拟乙**。两人实验请各自先导出「我的原判」，保存为 `work/left.csv` 和 `work/right.csv`，互不讨论，最后由组织者合并。首次提交后页面会揭盲。单人模式可再点「查看固定示例」核对公式。
4. 在纸上画 2 × 2 表。计算 Po、Pe、κ，列出左右意见不一致的行。额外抽取一条两人都认可和一条两人都否决的回答复查。

## B　程序合并与复算

```bash
python labs/05-agreement/run.py --demo
python labs/05-agreement/run.py work/left.csv work/right.csv --out work/review05
```

第二条使用自己的两张表并生成 `ratings.csv`。独学时右表可用 `solutions/05-agreement/reviewer-b.csv`。演示读取固定双人模拟记录。命令不修改输入，也不能识别两份复制件背后是不是同一个人。

```python
import sys
sys.path.insert(0, "src")
from easy_bench.part2.agreement import kappa
for cells in [(6,1,2,3), (45,5,5,45), (90,10,0,0), (12,0,0,0)]:
    print(cells, kappa(cells))
```

先手算再运行。[实现](../../src/easy_bench/part2/agreement.py)保留整数分子与分母，避免先把期望一致率四舍五入。`None` 在这里表示未定义。

## C　仲裁与自测

复制[仲裁模板](../../templates/adjudication.md)。先只看原始意见，再核对证据，写出受影响范围。另存一份 v2 规则。

1. 两人一致判错一条高风险回答，κ 能自动发现吗？设计一个抽检动作。
2. 若从结果里删掉三条分歧，再计算一致率，发生了什么？
3. 交换甲乙会改变 κ 吗？会改变哪一项诊断？
4. 复核新题「只给四位数字写周二开馆时间」，回答「上午九点」。再次把输入改成「周二几点开馆？」。说明判定改变的原因。

[交卷后核对](../../solutions/05-agreement/README.md) · [进入第 06 章](../../docs/06-metrics/README.md)
