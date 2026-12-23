"""从仓库内任意位置运行。python labs/00-start/run.py --help"""

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from easy_bench.lesson00 import REFERENCE, compare, load_ratings
from easy_bench.scoring import summarize


def main():
    parser = argparse.ArgumentParser(description="青禾图书馆 · 复算第 00 章的人工评审")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("worksheet", nargs="?", type=Path, help="你完成的 UTF-8 CSV 工作纸")
    source.add_argument("--demo", action="store_true", help="直接复算教学参考表，会显示答案")
    parser.add_argument("--compare", action="store_true", help="列出你的标签与参考的差异")
    args = parser.parse_args()
    if args.demo and args.compare:
        parser.error("请提供自己的工作纸再使用 --compare")
    try:
        pairs = load_ratings(REFERENCE if args.demo else args.worksheet)
        result = summarize(pairs).render()
        if args.compare:
            result += "\n\n" + compare(pairs)
    except UnicodeError:
        parser.error("请将工作纸另存为 UTF-8 CSV 后重试")
    except (OSError, csv.Error, ValueError) as err:
        parser.error(str(err))

    print("教学模拟 · 参考判分" if args.demo else "教学模拟 · 你的判分")
    print(result)


if __name__ == "__main__":
    main()
