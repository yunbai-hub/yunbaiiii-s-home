import turtle
import random
import math

# ---------- 配置 ----------
NUM_CITIES = 20
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 600

# ---------- 工具函数 ----------
def distance(p1, p2):
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def generate_cities(n):
    cities = []
    for i in range(n):
        x = random.randint(-CANVAS_WIDTH//2 + 50, CANVAS_WIDTH//2 - 50)
        y = random.randint(-CANVAS_HEIGHT//2 + 50, CANVAS_HEIGHT//2 - 50)
        cities.append((x, y))
    return cities

# ---------- 最近插入法 ----------
def nearest_insertion_tsp(cities):
    n = len(cities)
    if n <= 1:
        return [0, 0] if n == 1 else []

    tour = [0, 0]
    visited = [False] * n
    visited[0] = True

    for _ in range(n - 1):
        # 找离当前 tour 最近的未访问城市
        best_u = -1
        min_dist = float('inf')
        for u in range(n):
            if not visited[u]:
                d = min(distance(cities[u], cities[v]) for v in tour[:-1])
                if d < min_dist:
                    min_dist = d
                    best_u = u

        # 找最佳插入位置
        best_delta = float('inf')
        best_pos = 1
        for i in range(1, len(tour)):
            a, b = tour[i-1], tour[i]
            delta = (distance(cities[a], cities[best_u]) +
                     distance(cities[best_u], cities[b]) -
                     distance(cities[a], cities[b]))
            if delta < best_delta:
                best_delta = delta
                best_pos = i

        tour.insert(best_pos, best_u)
        visited[best_u] = True

    return tour

# ---------- 2-opt 优化 ----------
def two_opt(cities, route):
    """
    对给定的 route 进行 2-opt 优化，直到无法改进为止。
    route 是一个闭环路径，如 [0, 2, 3, 1, 0]
    """
    # 去掉末尾的重复起点，变成开环（便于操作）
    path = route[:-1]
    n = len(path)
    improved = True
    total_improvements = 0

    while improved:
        improved = False
        for i in range(1, n - 1):  # i: 第一条边的起始点（不能是0，因为0是起点）
            for j in range(i + 1, n):  # j: 第二条边的终点
                # 跳过相邻边（交换无意义）
                if j == i + 1:
                    continue

                # 当前两段：(i-1 -> i) 和 (j -> j+1 % n)
                # 新方案：反转 i 到 j 之间的路径
                new_path = path[:i] + path[i:j+1][::-1] + path[j+1:]

                # 计算旧距离 vs 新距离（只算变化部分）
                old_dist = (distance(cities[path[i-1]], cities[path[i]]) +
                            distance(cities[path[j]], cities[path[(j+1) % n]]))
                new_dist = (distance(cities[new_path[i-1]], cities[new_path[i]]) +
                            distance(cities[new_path[j]], cities[new_path[(j+1) % n]]))

                if new_dist < old_dist - 1e-9:  # 有显著改进
                    path = new_path
                    improved = True
                    total_improvements += 1
                    break  # 重启搜索（贪心策略）
            if improved:
                break

    # 重新加上起点形成闭环
    optimized_route = path + [path[0]]
    return optimized_route, total_improvements

# ---------- 海龟绘图 ----------
def draw_cities(cities):
    t = turtle.Turtle()
    t.hideturtle()
    t.penup()
    for i, (x, y) in enumerate(cities):
        t.goto(x, y)
        t.dot(15, "blue")
        t.write(str(i), align="center", font=("Arial", 12, "normal"))

def draw_route(cities, route, color="red", offset=(0, 0)):
    t = turtle.Turtle()
    t.hideturtle()
    t.pensize(2)
    t.color(color)
    t.penup()
    start_x, start_y = cities[route[0]]
    t.goto(start_x + offset[0], start_y + offset[1])
    t.pendown()
    total_dist = 0
    for i in range(1, len(route)):
        x, y = cities[route[i]]
        t.goto(x + offset[0], y + offset[1])
        total_dist += distance(cities[route[i-1]], cities[route[i]])
    # 显示总长度
    end_x, end_y = cities[route[-1]]
    t.penup()
    t.goto(end_x + offset[0] + 20, end_y + offset[1] + 20)
    t.write(f"Total: {total_dist:.1f}", align="left", font=("Arial", 10, "bold"))
    return total_dist

# ---------- 主程序 ----------
if __name__ == "__main__":
    turtle.setup(CANVAS_WIDTH, CANVAS_HEIGHT)
    turtle.title("TSP with Nearest Insertion + 2-opt Optimization")
    turtle.bgcolor("white")

    # 生成城市
    cities = generate_cities(NUM_CITIES)
    cities[0] = (0, 0)  # 充电站固定在原点

    # 绘制城市点
    draw_cities(cities)

    # 1. 用最近插入法得到初始路径
    initial_route = nearest_insertion_tsp(cities)
    print("Initial route (Nearest Insertion):", initial_route)
    init_dist = draw_route(cities, initial_route, color="orange")  # 橙色表示初始解

    # 2. 用 2-opt 优化
    optimized_route, improvements = two_opt(cities, initial_route)
    print("Optimized route (2-opt):", optimized_route)
    print(f"2-opt made {improvements} improvement(s).")
    opt_dist = draw_route(cities, optimized_route, color="red", offset=(10, 10))  # 红色偏移显示优化后路径

    print(f"\nInitial total distance: {init_dist:.2f}")
    print(f"Optimized total distance: {opt_dist:.2f}")
    print(f"Improvement: {init_dist - opt_dist:.2f} ({(1 - opt_dist/init_dist)*100:.1f}%)")

    turtle.done()