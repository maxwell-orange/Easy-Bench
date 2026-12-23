"""四个实验的统一离线入口。不会连接外部服务。"""

import argparse
import csv
from pathlib import Path

from . import retrieval, vision, agents, robustness
from .common import export, review

LESSONS = {13: retrieval.lesson, 14: vision.lesson, 15: agents.lesson, 16: robustness.lesson}


def main(ch):
    p = argparse.ArgumentParser(description=f"第 {ch} 章 · 青禾系统实验")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="运行固定材料")
    mode.add_argument("--work", type=Path, help="核对个人原判表")
    p.add_argument("--out", type=Path, help="导出到一个新目录")
    if ch == 13:
        p.add_argument("-k", "--k", type=int, default=3, help="只改变检索深度")
        p.add_argument("--active", action="store_true", help="检索时排除失效条款")
        p.add_argument("--position", type=int, help="把证据放在第几段（从 1 开始）")
        p.add_argument("--size", type=int, help="搭配 --position 使用，默认 9 段")
    if ch == 15:
        p.add_argument("--trace", help="展开一条轨迹，例如 S5-1")
    if ch == 16:
        p.add_argument("--threshold", type=float, default=0.8, help="跨集文本复核线")
    a = p.parse_args()
    if ch == 13 and a.size is not None and a.position is None:
        p.error("指定总段数时请同时用 --position 指定证据位置")
    try:
        args = ()
        if ch == 13:
            args = (a.k, a.active)
        if ch == 16:
            args = (a.threshold,)
        items, data, summary, files = LESSONS[ch](*args)
        if a.work:
            print(review(a.work, items))
        if ch == 13 and a.position is not None:
            size = 9 if a.size is None else a.size
            parts, hit = retrieval.position(a.position, size)
            summary += f"\n边缘阅读器　{a.position}/{size}　" + (
                "看到编号条款" if hit else "漏掉条款"
            )
            files["passages.txt"] = "\n".join(parts) + "\n"
        if ch == 15 and a.trace:
            event = next((t for t in data["traces"] if t["id"] == a.trace), None)
            if event is None:
                raise ValueError("未知轨迹编号")
            summary += "\n" + str(event)
        if a.out:
            export(a.out, files)
        print(summary)
    except FileExistsError:
        p.error("输出目录已存在，请为本轮选用新目录")
    except (ValueError, OSError, csv.Error) as err:
        p.error(str(err))
