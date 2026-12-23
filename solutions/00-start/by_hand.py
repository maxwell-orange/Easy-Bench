"""可选编程题参考实现。用循环复算，不调用课程的 summarize 函数。"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from easy_bench.lesson00 import REFERENCE, load_ratings


def review(pairs):
    # 每道题只有一对旧版本和新版本的标签。
    if not pairs:
        raise ValueError("请先完成评审")
    a_total = 0
    b_total = 0
    better = []
    worse = []
    critical = []

    for qid, pair in sorted(pairs.items()):
        a = pair.a.score
        b = pair.b.score
        a_total += a
        b_total += b

        if b > a:
            better.append(qid)
        elif b < a:
            worse.append(qid)

        # 即使 A 和 B 都得 0 分，B 也可能触发严重错误。
        if pair.b.critical == 1:
            critical.append(qid)

    delta = 100 * (b_total - a_total) / len(pairs)
    if b_total < a_total or critical:
        advice = "暂缓替换"
    else:
        advice = "进入保留集复核"
    return a_total, b_total, better, worse, critical, delta, advice


if __name__ == "__main__":
    ratings = load_ratings(REFERENCE)
    a, b, better, worse, critical, delta, advice = review(ratings)
    print(f"A 通过 {a} 题，B 通过 {b} 题，差 {delta:+.1f} 个百分点")
    print("改善题号", better)
    print("退步题号", worse)
    print("B 严重错误", critical)
    print(advice)
