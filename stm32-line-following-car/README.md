# STM32 四路寻迹小车项目整理

基于 **STM32F103C8T6** 的四路红外寻迹小车工程代码、外设模块例程及 PCB 设计文件整理。

## 目录结构

```text
stm32-line-following-car/
├── 01-main-pid-car/        # 主控寻迹小车工程（HAL 库 + PID 控制 + 非阻塞状态机）
├── 02-reference-car/       # 参考寻迹小车工程（HAL 库，2529010219car）
├── 03-module-demos/        # 外设模块独立例程（标准库 SPL + 文档/工具）
└── 04-pcb-design/          # 小车 PCB 与原理图工程文件（PCB_Project小车1）
```

## 各模块说明

### 1. `01-main-pid-car/`（主控寻迹小车）
- **主控芯片**：STM32F103C8T6（STM32CubeMX + Keil MDK-ARM，HAL 库）
- **核心功能**（见 `Core/Src/main.c`）：
  - 四路红外寻迹（`LineL` / `LineML` / `LineMR` / `LineR`），传感器加权误差计算（`-3.0` ~ `+3.0`）
  - PID 差速控制（带积分限幅与非线性弯道转向增益 `TURN_BOOST`）
  - 非阻塞状态机：`STATE_STANDBY`、`STATE_TRACKING`、`STATE_PIVOT_LEFT`、`STATE_PIVOT_RIGHT`、`STATE_LOST_LINE`、`STATE_FINISHED`
  - 外设驱动（`Hardware/`）：TB6612 电机（`Motor.c/h`）、0.96 寸 OLED（`OLED.c/h`）、HC-SR04 超声波（`bsp_SR04.c/h`）、SG90 舵机（`servo.c/h`）、蜂鸣器提示

### 2. `02-reference-car/`（参考寻迹工程）
- **主控芯片**：STM32F103C8T6（HAL 库）
- 包含基础四路循迹状态判断逻辑（直行、左转、右转、全黑检测）及与主工程相同的外设驱动框架，可用于对比测试。

### 3. `03-module-demos/`（外设模块例程）
基于 STM32F10x 标准库（SPL）的 7 个独立测试工程及配套资料：
1. `1.STM32点亮一个LED（测试）`
2. `2.STM32控制TB6612驱动电机（PWM）`
3. `3.0.96寸OLED显示（软件IIC）`
4. `4.JDY-31蓝牙通信（串口）`（含底板资料、串口调试助手、手机蓝牙遥控 APP）
5. `5.STM32控制SG90舵机（PWM）`
6. `6.HC-SR04超声波测距（定时器中断）`（含 HC-SR04 芯片手册）
7. `7.四路循迹模块实现小车寻迹`

### 4. `04-pcb-design/`（硬件 PCB 设计）
- `PCB_Project小车1.elibz`：立创 EDA / 工程归档文件
- `PCB_Project小车1.schdoc`：原理图文件（ASCII）
- `PCB_Project小车1.pcbdoc`：PCB 布局布线文件（ASCII）
