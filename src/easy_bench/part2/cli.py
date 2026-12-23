"""面向学习者的四个命令行入口。"""

import argparse
import csv
from pathlib import Path

from . import agreement, metrics, paired, replay
from .common import CASES, SPLIT, CONFIG, csv_text, export


def main(ch):
    parser = argparse.ArgumentParser(description=f"第 {ch:02d} 章 · 青禾教学实验")
    parser.add_argument("--out", type=Path, help="导出到一个新目录，已有目录不覆盖")
    parser.add_argument("--demo", action="store_true", help="使用本章参考输入")
    if ch == 5:
        parser.add_argument("reviews", nargs="*", type=Path, help="两份独立标注 CSV")
    elif ch == 6:
        parser.add_argument("--events", type=Path, help="自选事件记录")
        parser.add_argument("--weight", type=int, default=20, help="风险切片在流量中的整数百分比")
        parser.add_argument("--votes", type=int, nargs=3, default=(10, 6, 4), help="胜 负 平")
    elif ch == 7:
        parser.add_argument("--pairs", type=Path, help="自选配对 CSV")
        parser.add_argument("--seed", type=int, default=paired.SEED)
        parser.add_argument("--reps", type=int, default=paired.REPS)
    elif ch == 8:
        parser.add_argument("--cases", type=Path, default=CASES)
        parser.add_argument("--manifest", type=Path, default=SPLIT)
        parser.add_argument("--history", type=Path, default=replay.HISTORY)
        parser.add_argument("--config", type=Path, default=CONFIG)
        parser.add_argument("--policy", choices=replay.POLICIES, default="strict-v1")
        parser.add_argument("--fault", choices=["duplicate", "missing", "invalid", "config"])
        parser.add_argument("--stop-after", type=int)
        parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    try:
        if ch == 5:
            if (args.demo and args.reviews) or (not args.demo and len(args.reviews) != 2):
                parser.error("请选择 --demo 或提供两份评审文件")
            if args.reviews and args.reviews[0].samefile(args.reviews[1]):
                raise ValueError("不能把同一份文件当两份独立评审")
            rows = agreement.pair(*args.reviews)
            result = agreement.report(rows)
            docs = {"ratings.csv": csv_text(rows)}
        elif ch == 6:
            if args.demo and args.events:
                parser.error("请选择 --demo 或提供自己的事件文件")
            cells, sheet = metrics.evaluate(metrics.events(args.events))
            extra = metrics.extra(args.weight, *args.votes)
            if args.events:
                for row in extra:
                    row["metric"] = "独立练习 · " + row["metric"]
            sheet += extra
            result = "TP、FP、FN、TN　" + str(cells) + "\n"
            if args.events:
                result += "前八项来自自选事件。独立练习使用固定切片 9/10、1/2 和另设的偏好票。\n"
            result += "\n".join(f"{row['metric']}　{row['result']}" for row in sheet)
            docs = {"metrics-sheet.csv": csv_text(sheet)}
        elif ch == 7:
            if args.demo and args.pairs:
                parser.error("请选择 --demo 或提供自己的配对文件")
            result, trace = paired.report(paired.pairs(args.pairs), args.seed, args.reps)
            docs = {"paired-diff.md": result, "draws.csv": csv_text(trace)}
        else:
            source = replay.inputs(args.cases, args.manifest, args.history, args.config, args.fault)
            result = replay.run(source, args.policy, args.out, args.stop_after, args.resume)
            docs = {}
        if args.out and docs:
            export(args.out, docs)
        print(result)
    except FileExistsError:
        parser.error("输出目录或文件已存在。请另选新目录，恢复指定检查点时使用 --resume")
    except (ValueError, OSError, csv.Error) as err:
        parser.error(str(err))
