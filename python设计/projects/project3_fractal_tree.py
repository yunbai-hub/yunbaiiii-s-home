import turtle
import random
import colorsys
import time
from collections import deque


class FractalTree:
    def __init__(self):
        # 初始化海龟画布
        self.screen = turtle.Screen()
        self.screen.title("分形树生成器 - 深度遍历与广度遍历结合")
        self.screen.bgcolor("#1a1a2e")
        self.screen.setup(width=1000, height=800)
        self.screen.tracer(0)  # 关闭自动刷新，手动控制刷新

        # 初始化画笔
        self.pen = turtle.Turtle()
        self.pen.speed(0)  # 最快速度
        self.pen.hideturtle()

        # 默认参数
        self.depth = 8  # 递归深度
        self.angle = 35  # 分支角度
        self.length_factor = 0.75  # 长度缩减因子
        self.initial_length = 120  # 初始长度
        self.base_thickness = 10  # 基础粗细
        self.color_change = 0.6  # 颜色变化因子
        self.leaf_count = 80  # 树叶数量

        # 颜色设置
        self.trunk_color = (139 / 255, 69 / 255, 19 / 255)  # 树干颜色 (RGB)
        self.leaf_color = (34 / 255, 139 / 255, 34 / 255)  # 树叶颜色

        # 遍历方式 (DFS, BFS 或 Combined)
        self.traversal_mode = "combined"

        # 绘制控制
        self.animation_speed = 5  # 动画速度 (1-10)

        # 树的位置偏移量（使树在画布中央）
        self.tree_center_x = 0
        self.tree_center_y = -150  # 使树在垂直方向略微偏下，为树枝生长留出空间

        # 初始化UI元素
        self.setup_ui()

    def setup_ui(self):
        """设置简单的UI元素（文本提示）"""
        # 创建信息显示的海龟
        self.info_pen = turtle.Turtle()
        self.info_pen.hideturtle()
        self.info_pen.penup()
        self.info_pen.color("white")
        self.info_pen.goto(-450, 350)

        # 显示当前参数
        self.update_info()

    def update_info(self):
        """更新显示的信息"""
        self.info_pen.clear()
        self.info_pen.write(
            f"深度: {self.depth} | 角度: {self.angle}° | 长度因子: {self.length_factor}\n"
            f"遍历方式: {self.traversal_mode.upper()} | 树叶数量: {self.leaf_count}\n"
            f"按空格键重新生成 | 按'+'增加深度（最大深度为12） | 按'-'减少深度（最小深度为3） | 按'c'切换遍历方式 | 按'r'随机初始化参数",
            font=("Arial", 12, "normal")
        )

    def hsv_to_rgb(self, h, s, v):
        """将HSV颜色转换为RGB颜色"""
        rgb = colorsys.hsv_to_rgb(h, s, v)
        return rgb

    def get_branch_color(self, level):
        """根据层级获取树枝颜色"""
        # 使用HSV颜色模型，根据层级改变色调
        hue = 0.1 + (level / self.depth) * self.color_change  # 从棕色到绿色的渐变
        saturation = 0.5
        value = 0.6 + (level / self.depth) * 0.3

        # 如果是第一级（树干），使用指定的树干颜色
        if level == 0:
            return self.trunk_color

        # 其他层级使用HSV转换的颜色
        return self.hsv_to_rgb(hue, saturation, value)

    def draw_branch(self, start_x, start_y, length, angle, thickness, level):
        """绘制单个树枝"""
        self.pen.penup()
        # 应用中心偏移
        self.pen.goto(start_x + self.tree_center_x, start_y + self.tree_center_y)
        self.pen.setheading(angle)
        self.pen.pendown()

        # 设置颜色和粗细
        color = self.get_branch_color(level)
        self.pen.pencolor(color)
        self.pen.pensize(thickness)

        # 绘制树枝
        self.pen.forward(length)

        # 返回终点坐标（不包含中心偏移，用于后续计算）
        end_x = self.pen.xcor() - self.tree_center_x
        end_y = self.pen.ycor() - self.tree_center_y

        return end_x, end_y

    def dfs_draw(self, start_x, start_y, length, angle, thickness, level):
        """深度优先遍历绘制分形树"""
        if level > self.depth:
            return []

        # 绘制当前树枝
        end_x, end_y = self.draw_branch(start_x, start_y, length, angle, thickness, level)

        # 记录当前树枝的端点（用于后续绘制树叶）
        endpoints = [(end_x, end_y, level)]

        # 递归绘制左右分支
        if level < self.depth:
            # 计算子分支的粗细
            child_thickness = max(1, thickness * 0.7)

            # 计算子分支的长度
            child_length = length * self.length_factor

            # 更新屏幕（用于动画效果）
            if self.animation_speed > 0:
                self.screen.update()
                time.sleep(0.1 / self.animation_speed)

            # 递归绘制左分支
            left_endpoints = self.dfs_draw(
                end_x, end_y,
                child_length,
                angle + self.angle,
                child_thickness,
                level + 1
            )

            # 递归绘制右分支
            right_endpoints = self.dfs_draw(
                end_x, end_y,
                child_length,
                angle - self.angle,
                child_thickness,
                level + 1
            )

            # 合并端点
            endpoints.extend(left_endpoints)
            endpoints.extend(right_endpoints)

        return endpoints

    def bfs_draw(self):
        """广度优先遍历绘制分形树"""
        # 使用队列实现BFS
        queue = deque()
        endpoints = []

        # 初始节点 (树干) - 起点在(0, 0)但会被偏移到中央
        queue.append((0, 0, self.initial_length, 90, self.base_thickness, 0))

        while queue:
            start_x, start_y, length, angle, thickness, level = queue.popleft()

            if level > self.depth:
                continue

            # 绘制当前树枝
            end_x, end_y = self.draw_branch(start_x, start_y, length, angle, thickness, level)

            # 记录端点
            endpoints.append((end_x, end_y, level))

            # 添加子分支到队列
            if level < self.depth:
                # 计算子分支参数
                child_thickness = max(1, thickness * 0.7)
                child_length = length * self.length_factor

                # 左分支
                queue.append((
                    end_x, end_y,
                    child_length,
                    angle + self.angle,
                    child_thickness,
                    level + 1
                ))

                # 右分支
                queue.append((
                    end_x, end_y,
                    child_length,
                    angle - self.angle,
                    child_thickness,
                    level + 1
                ))

            # 更新屏幕（用于动画效果）
            if self.animation_speed > 0:
                self.screen.update()
                time.sleep(0.03 / self.animation_speed)

        return endpoints

    def combined_draw(self):
        """结合DFS和BFS的绘制方法"""
        # 使用队列存储待绘制的分支
        queue = deque()
        endpoints = []

        # 初始节点
        queue.append((0, 0, self.initial_length, 90, self.base_thickness, 0))

        # 先绘制前几层使用BFS（为了看到整体结构）
        bfs_depth = min(3, self.depth // 2)

        # BFS阶段
        for current_level in range(bfs_depth + 1):
            level_nodes = []

            # 收集当前层的所有节点
            while queue and queue[0][5] == current_level:
                level_nodes.append(queue.popleft())

            # 打乱当前层节点顺序（为了更自然的绘制效果）
            random.shuffle(level_nodes)

            # 绘制当前层的所有节点
            for node in level_nodes:
                start_x, start_y, length, angle, thickness, level = node

                # 绘制当前树枝
                end_x, end_y = self.draw_branch(start_x, start_y, length, angle, thickness, level)
                endpoints.append((end_x, end_y, level))

                # 如果还有下一层，添加子节点到队列
                if level < self.depth:
                    child_thickness = max(1, thickness * 0.7)
                    child_length = length * self.length_factor

                    # 左分支
                    queue.append((
                        end_x, end_y,
                        child_length,
                        angle + self.angle,
                        child_thickness,
                        level + 1
                    ))

                    # 右分支
                    queue.append((
                        end_x, end_y,
                        child_length,
                        angle - self.angle,
                        child_thickness,
                        level + 1
                    ))

                # 更新屏幕
                if self.animation_speed > 0:
                    self.screen.update()
                    time.sleep(0.04 / self.animation_speed)

        # DFS阶段：绘制剩余深度的分支
        while queue:
            start_x, start_y, length, angle, thickness, level = queue.popleft()

            # 使用DFS绘制该分支及其所有子分支
            dfs_endpoints = self.dfs_draw(start_x, start_y, length, angle, thickness, level)
            endpoints.extend(dfs_endpoints)

        return endpoints

    def draw_leaves(self, endpoints):
        """在树枝端点随机绘制树叶"""
        if self.leaf_count <= 0:
            return

        # 筛选合适的端点（通常是最后几层的端点）
        leaf_endpoints = []
        for x, y, level in endpoints:
            # 只在高层级（较小的树枝）上绘制树叶
            if level >= max(2, self.depth - 2):
                leaf_endpoints.append((x, y, level))

        if not leaf_endpoints:
            return

        # 随机选择一些端点绘制树叶
        leaf_samples = random.sample(
            leaf_endpoints,
            min(self.leaf_count, len(leaf_endpoints))
        )

        # 绘制树叶
        self.pen.penup()
        for x, y, level in leaf_samples:
            # 设置树叶颜色（根据层级略有变化）
            hue = 0.3 + (level / self.depth) * 0.2
            leaf_color = self.hsv_to_rgb(hue, 0.8, 0.7)
            self.pen.pencolor(leaf_color)

            # 随机决定树叶大小和形状
            leaf_size = random.uniform(3, 8)

            # 移动到位置（应用中心偏移）
            self.pen.goto(x + self.tree_center_x, y + self.tree_center_y)
            self.pen.pendown()

            # 绘制简单的树叶形状（小圆或三角形）
            leaf_type = random.choice(["circle", "triangle"])

            if leaf_type == "circle":
                self.pen.fillcolor(leaf_color)
                self.pen.begin_fill()
                self.pen.circle(leaf_size)
                self.pen.end_fill()
            else:  # triangle
                self.pen.fillcolor(leaf_color)
                self.pen.begin_fill()
                for _ in range(3):
                    self.pen.forward(leaf_size * 1.5)
                    self.pen.left(120)
                self.pen.end_fill()

            self.pen.penup()

        # 更新屏幕
        self.screen.update()

    def draw_tree(self):
        """绘制完整的分形树"""
        # 清除画布
        self.pen.clear()

        # 根据遍历方式绘制树枝
        if self.traversal_mode == "dfs":
            endpoints = self.dfs_draw(0, 0, self.initial_length, 90, self.base_thickness, 0)
        elif self.traversal_mode == "bfs":
            endpoints = self.bfs_draw()
        else:  # combined
            endpoints = self.combined_draw()

        # 绘制树叶
        self.draw_leaves(endpoints)

        # 更新信息显示
        self.update_info()

        # 完成绘制
        self.screen.update()

    def increase_depth(self):
        """增加递归深度"""
        if self.depth < 12:
            self.depth += 1
            self.draw_tree()

    def decrease_depth(self):
        """减少递归深度"""
        if self.depth > 3:
            self.depth -= 1
            self.draw_tree()

    def change_traversal_mode(self):
        """切换遍历方式"""
        modes = ["dfs", "bfs", "combined"]
        current_index = modes.index(self.traversal_mode)
        self.traversal_mode = modes[(current_index + 1) % len(modes)]
        self.draw_tree()

    def randomize_params(self):
        """随机化参数"""
        self.depth = random.randint(5, 10)
        self.angle = random.randint(20, 50)
        self.length_factor = random.uniform(0.65, 0.85)
        self.base_thickness = random.randint(6, 15)
        self.color_change = random.uniform(0.4, 0.8)
        self.leaf_count = random.randint(30, 150)

        # 随机颜色
        hue = random.random()
        self.trunk_color = self.hsv_to_rgb(hue, 0.7, 0.5)

        self.draw_tree()

    def adjust_center(self):
        """调整树的位置到画布中央"""
        # 可以根据树的尺寸动态调整中心位置
        # 这里使用固定偏移，也可以根据树的高度动态计算
        tree_height = self.initial_length * (1 + self.length_factor * 2)  # 粗略估计树的高度
        self.tree_center_y = -tree_height / 2  # 使树的底部在中央偏下

    def run(self):
        """运行程序"""
        # 调整树的位置到中央
        self.adjust_center()

        # 绑定键盘事件
        self.screen.listen()
        self.screen.onkey(self.draw_tree, "space")  # 空格键重新生成
        self.screen.onkey(self.increase_depth, "plus")  # +键增加深度
        self.screen.onkey(self.increase_depth, "equal")  # =键增加深度
        self.screen.onkey(self.decrease_depth, "minus")  # -键减少深度
        self.screen.onkey(self.change_traversal_mode, "c")  # C键切换遍历方式
        self.screen.onkey(self.randomize_params, "r")  # R键随机化参数

        # 初始绘制
        self.draw_tree()

        # 显示操作提示
        print("=" * 60)
        print("分形树生成器 - 操作说明")
        print("=" * 60)
        print("空格键: 重新生成树")
        print("+ 或 = 键: 增加递归深度")
        print("- 键: 减少递归深度")
        print("C 键: 切换遍历方式 (DFS/BFS/Combined)")
        print("R 键: 随机化参数")
        print("=" * 60)

        # 进入主循环
        turtle.done()


# 创建并运行分形树程序
if __name__ == "__main__":
    tree = FractalTree()
    tree.run()