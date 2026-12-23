"""提供四章统一的模拟、工作纸核对和导出入口。"""
import argparse
import csv
from pathlib import Path
from . import constraints, reasoning, coding, judges
from .common import csv_text, export, review

LESSONS = {9:constraints.lesson, 10:reasoning.lesson, 11:coding.lesson, 12:judges.lesson}


def main(ch):
    p = argparse.ArgumentParser(description=f"第 {ch:02d} 章 · 离线评分实验")
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--demo",action="store_true", help="使用内置教学数据")
    mode.add_argument("--work",type=Path,help="核对个人工作纸，列出意见不同的题号")
    p.add_argument("--out",type=Path,help="把参考实验结果保存到新目录")
    if ch==9:
        mode.add_argument("--check-set",action="store_true", help="单独打开作品 C 的留出题")
        mode.add_argument("--probe",nargs=2,metavar=("TASK","OUTPUT"),help="检查一条自写回答")
    if ch==10:
        p.add_argument("--atol",default="0.005",help="N4 绝对容差，单位小时")
        p.add_argument("--rtol",default="0.001",help="N4 相对容差比例")
    if ch==11:
        p.add_argument("-k","--k",type=int,default=2)
        p.add_argument("--tests",nargs="+",help="选择测试，例如 T1 T2")
    if ch==12:
        p.add_argument("--phase",choices=("cal","verify","all"), default="all")
    a = p.parse_args()
    try:
        if ch==9 and a.probe:
            if a.out:
                p.error("单题探查不生成文件")
            for loose in (False, True):
                content,fmt = constraints.check(*a.probe,loose=loose)
                print("宽松" if loose else "严格", f"内容 {content}，格式 {fmt}，通过 {content*fmt}")
            return
        if ch==9 and a.check_set:
            results = constraints.challenge()
            files = {"check-results.csv":csv_text(results)}
            message = "\n".join(r["id"]+"　"+r["before"]+" → "+r["after"] for r in results)
        else:
            args = ()
            if ch == 10:
                args = (a.atol,a.rtol)
            elif ch == 11:
                args = (a.k,a.tests)
            elif ch == 12:
                args = (a.phase,)
            items, _, message, files = LESSONS[ch](*args)
            if a.work:
                print(review(a.work,items))
        if a.out:
            export(a.out,files)
        print(message)
    except FileExistsError:
        p.error("请换一个尚未使用的目录")
    except (OSError, ValueError, csv.Error) as err:
        p.error(str(err))
