# -*- coding: utf-8 -*-
"""一键运行中国人口中长期预测模型与可视化图表生成。"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main() -> None:
    scripts = [
        ROOT / "code" / "model.py",
        ROOT / "code" / "figures.py",
    ]
    for script in scripts:
        print(f"=== Running {script.relative_to(ROOT)} ===")
        subprocess.run([sys.executable, str(script)], check=True)
    print("\nAll models, outputs, and figures generated successfully.")


if __name__ == "__main__":
    main()
