import turtle
import math
import random


class FractalArt:
    def __init__(self):
        # 创建画布和海龟对象
        self.screen = turtle.Screen()
        self.screen.title("张铮扬刘宇凯海龟项目")
        self.screen.setup(width=1000, height=800)
        self.screen.bgcolor("#000000")

        self.t = turtle.Turtle()
        self.t.speed(0)  # 最快速度
        self.t.hideturtle()
        self.t.penup()
        self.t.goto(0, -200)  # 起始位置
        self.t.pendown()

        # 颜色配置
        self.colors = ["#e63946", "#457b9d", "#00456b",
                       "#f1faee", "#a8dadc", "#8ecae6",
                       "#219ebc", "#FF0000",  "#ffb703",
                       "#0000FF"   ]

    def draw_polygon(self, sides, length, color):
        """绘制指定边数、长度和颜色的多边形"""
        self.t.color(color)
        angle = 360 / sides
        for _ in range(sides):
            self.t.forward(length)
            self.t.left(angle)

    def draw_rotating_polygons(self, start_sides, end_sides, start_length,
                               rotations, scale_factor):
        """绘制旋转的多边形系列"""
        current_sides = start_sides
        current_length = start_length

        for i in range(rotations):
            # 选择颜色
            color_idx = i % len(self.colors)
            self.t.color(self.colors[color_idx])

            # 绘制多边形
            self.draw_polygon(current_sides, current_length, self.colors[color_idx])

            # 旋转并调整参数
            self.t.right(360 / rotations)
            current_sides = max(end_sides, current_sides - 1)
            current_length *= scale_factor

    def draw_spiral(self, turns, step_size, color_change_rate, growth_factor):
        """绘制彩色螺旋线"""
        current_step = step_size
        for i in range(int(turns * 360)):
            # 颜色渐变
            color_idx = int(i / color_change_rate) % len(self.colors)
            self.t.color(self.colors[color_idx])

            # 移动并转向
            self.t.forward(current_step)
            self.t.left(1)
            current_step *= growth_factor

    def draw_fractal_branches(self, length, level):
        """绘制分形树枝"""
        if level == 0:
            return

        # 绘制主枝
        self.t.forward(length)

        # 右分支
        self.t.right(30)
        self.draw_fractal_branches(length * 0.7, level - 1)

        # 左分支
        self.t.left(60)
        self.draw_fractal_branches(length * 0.7, level - 1)

        # 返回原位
        self.t.right(30)
        self.t.backward(length)

    def create_art(self):
        """创建完整的分形艺术作品"""
        # 绘制中心旋转多边形
        self.t.penup()
        self.t.goto(0, 0)
        self.t.pendown()
        self.t.pensize(2)
        self.draw_rotating_polygons(12, 3, 100, 36, 0.97)

        # 绘制外层螺旋
        self.t.penup()
        self.t.goto(0, 0)
        self.t.setheading(0)
        self.t.pendown()
        self.t.pensize(1)
        self.draw_spiral(turns=3, step_size=0.5, color_change_rate=30, growth_factor=1.003)

        # 绘制四个方向的分形树枝
        branch_length = 80
        branch_level = 5

        for angle in [0, 90, 180, 270]:
            self.t.penup()
            self.t.goto(0, 0)
            self.t.setheading(angle)
            self.t.pendown()
            self.t.pensize(3)
            self.draw_fractal_branches(branch_length, branch_level)

        # 绘制装饰性小圆点
        self.t.penup()
        self.t.pensize(5)
        for _ in range(50):
            x = random.randint(-400, 400)
            y = random.randint(-300, 300)
            self.t.goto(x, y)
            color_idx = random.randint(0, len(self.colors) - 1)
            self.t.color(self.colors[color_idx])
            self.t.pendown()
            self.t.dot()
            self.t.penup()

        # 添加标题
        self.t.penup()
        self.t.goto(0, 350)
        self.t.color("#ffffff")
        self.t.write("张铮扬刘宇凯海龟项目", align="center", font=("SimHei", 24, "bold"))

        # 完成绘制
        self.screen.update()


if __name__ == "__main__":
    art = FractalArt()
    art.create_art()
    turtle.done()