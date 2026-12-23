"""第 01 章离线实验。使用 --help 查看入口。"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from easy_bench.part1 import main

if __name__ == "__main__":
    main(1)
