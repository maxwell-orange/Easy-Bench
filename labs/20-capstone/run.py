"""第 20 章。用 --help 查看离线实验选项。"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from easy_bench.part5.cli import main

if __name__ == "__main__":
    main(20)
