# Python 设计综合项目

整合了课程设计中的四个 Python 项目（作者：2529010213 张铮扬、2529010215 刘宇凯），通过统一入口 `main.py` 调度运行，各子项目也可独立运行。

## 目录结构

```text
python设计/
├── main.py                              # 统一项目启动菜单
├── requirements.txt                     # 第三方依赖 (pypinyin)
├── data/
│   └── id_numbers.txt                   # 项目四使用的身份证号测试数据
└── projects/
    ├── project1_fractal_art.py          # 项目一：Turtle 分形艺术绘制
    ├── project2_tsp_visualizer.py       # 项目二：TSP 最近插入法 + 2-opt 可视化
    ├── project3_fractal_tree.py         # 项目三：交互式分形树生成器 (DFS/BFS/Combined)
    └── project4_id_sorter.py            # 项目四：身份证号解析、筛选与排序系统
```

## 项目简介

1. **项目一：Turtle 分形艺术绘制**（`projects/project1_fractal_art.py`）
   - 使用 `turtle` 绘制旋转多边形系列、彩色螺旋线、四向递归分形树枝与随机装饰圆点。
2. **项目二：旅行商问题求解与可视化**（`projects/project2_tsp_visualizer.py`）
   - 使用最近插入法（Nearest Insertion）构造初始闭环路径，并通过 `2-opt` 局部搜索优化总距离，对比绘制优化前后路径。
3. **项目三：交互式分形树生成器**（`projects/project3_fractal_tree.py`）
   - 支持 `DFS`、`BFS` 与 `Combined` 三种遍历方式绘制分形树与树叶，支持键盘交互（`Space` 重新生成、`+`/`-` 调整深度、`C` 切换遍历方式、`R` 随机参数）。
4. **项目四：身份证号解析、筛选与排序系统**（`projects/project4_id_sorter.py`）
   - 读取 `data/id_numbers.txt`，校验长度与出生年份（1920–2026），提取省份拼音首字母（`pypinyin`）、性别、出生日期与年龄，按地区拼音、出生日期、后四位排序并输出整体及分性别结果到 `data/sorted_id_numbers.txt`。

## 运行方式

```bash
pip install -r requirements.txt
python main.py
```
