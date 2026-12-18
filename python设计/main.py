import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECTS_DIR = os.path.join(BASE_DIR, "projects")

PROJECTS = {
    "1": ("分形艺术绘制 (Turtle Fractal Art)", "project1_fractal_art.py"),
    "2": ("旅行商问题求解与可视化 (TSP + 2-opt)", "project2_tsp_visualizer.py"),
    "3": ("交互式分形树生成器 (DFS / BFS / Combined)", "project3_fractal_tree.py"),
    "4": ("身份证号解析、筛选与排序系统", "project4_id_sorter.py"),
}


def main():
    while True:
        print("\n" + "=" * 50)
        print("Python 设计综合项目启动器 (213张铮扬 - 215刘宇凯)")
        print("=" * 50)
        for key, (title, _) in PROJECTS.items():
            print(f"  [{key}] {title}")
        print("  [0] 退出")
        print("=" * 50)

        choice = input("请选择要运行的项目编号 (0-4): ").strip()
        if choice == "0":
            print("已退出。")
            break

        if choice not in PROJECTS:
            print("无效选项，请输入 0-4。")
            continue

        title, filename = PROJECTS[choice]
        script_path = os.path.join(PROJECTS_DIR, filename)
        print(f"\n正在启动：{title} ...\n")
        subprocess.run([sys.executable, script_path], check=False)


if __name__ == "__main__":
    main()
