"""第 05 章离线实验，用 --help 查看全部选项。"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from easy_bench.part2.cli import main

if __name__ == "__main__":
    main(5)
