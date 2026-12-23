"""第 10 章本地实验。运行 --help 查看可用选项。"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from easy_bench.part3.cli import main

if __name__ == "__main__":
    main(10)
