#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"
#include "OLED.h"
#include <math.h>     // sinf(), cosf()

/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/

u8 srt[10] = "JiaYou";

void PlayDotAnimation(uint16_t num_pts, uint16_t frame_delay);
void PlayLineAnimation(uint8_t num_lines, uint16_t frame_delay);
void PlayPatternLineAnimation(uint8_t num_lines, uint16_t frame_delay);
void DrawOlympicRings(void);
void PlayCircleExpandAnimation(uint8_t max_r, uint16_t frame_delay);


int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	LED_Init();              //LED灯初始化
	
	OLED_Init();          //OLED初始化
	OLED_ColorTurn(0);    //0正常显示，1 反色显示
	OLED_DisplayTurn(0);  //0正常显示 1 屏幕翻转显示
	OLED_Clear();         //清屏
	OLED_Refresh();       //更新显存到OLED(即刷新刚写入的数据,刷新屏幕)
	
	
	while(1)
	{

		//1.画点
		OLED_DrawPoint(64,32,1);
		OLED_Refresh(); 
		Delay_ms(1000); OLED_Clear();
		
		//2.画线1
		OLED_DrawLine(0,0,127,63,1);
		OLED_DrawLine(127,0,0,64,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();
		
			//2.画线2
		OLED_DrawLine(0,0,127,63,1);
		OLED_DrawLine(127,0,0,64,1);
		OLED_DrawLine(0,0,127,0,1);
		OLED_DrawLine(0,63,127,63,1);	
		OLED_DrawLine(0,0,0,63,1);
		OLED_DrawLine(127,0,127,63,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();

		//2.画线3
		OLED_DrawLine(0,0,127,0,1);
		OLED_DrawLine(0,16,127,16,1);
		OLED_DrawLine(0,32,127,32,1);
		OLED_DrawLine(0,48,127,48,1);
		OLED_DrawLine(0,63,127,63,1);
		OLED_DrawLine(0,0,0,63,1);
		OLED_DrawLine(127,0,127,63,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();
		
		//3.画圆
		OLED_DrawCircle(64,32,30);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();
		
		//4.显示字符
		OLED_ShowChar(0,0,'A',8,2); OLED_ShowChar(6,0,'A',8,2); OLED_ShowChar(12,0,'A',8,2);
		OLED_ShowChar(0,8,'A',12,2); OLED_ShowChar(6,8,'A',12,2); OLED_ShowChar(12,8,'A',12,2);
		OLED_ShowChar(0,20,'A',16,2); OLED_ShowChar(8,20,'A',16,2); OLED_ShowChar(8,20,'A',16,2); 
		OLED_ShowChar(0,36,'A',24,2); OLED_ShowChar(12,36,'A',24,2); OLED_ShowChar(24,36,'A',24,2);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();

		//5.显示字符串		
		OLED_ShowString(0,0,"JiaYou",8,1);
		OLED_ShowString(0,8,"JiaYou",12,1);
		OLED_ShowString(0,20,"JiaYou",16,1);
		OLED_ShowString(0,36,"JiaYou",24,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();

		//6.显示数字
		OLED_ShowNum(0,0,1314520,7,8,1);
		OLED_ShowNum(0,8,1314520,7,12,1);
		OLED_ShowNum(0,20,1314520,7,16,1);
		OLED_ShowNum(0,36,1314520,7,24,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();

		//7.显示浮点数（范围-999.99到+999.99）
		OLED_ShowFloat(0,0,-123.34,3,8,1);
		OLED_ShowFloat(0,8,+123.34,3,12,1);
		OLED_ShowFloat(0,20,-456.78,3,16,1);
		OLED_ShowFloat(0,36,+456.78,3,24,1);
		OLED_Refresh();
		Delay_ms(1000); OLED_Clear();


			//8.动画
			//!!!（注意：下面这些函数只能一个一个单独调用，函数为死循，进入无法跳出）
//   	PlayDotAnimation(100, 1);            //点动画
//		PlayLineAnimation(8,1);              //连续运行直线动画
//		PlayPatternLineAnimation(10,1);      //绘制多条线绕中心旋转的动画
//		DrawOlympicRings();                  //在 OLED 上绘制奥运五环
//		PlayCircleExpandAnimation(31,100);   //扩散水波圈圈

 
 
	}
}









/**
 * @brief  连续运行点点动画
 * @param  num_pts:      同时运动的点数（≤100）
 * @param  frame_delay:  帧间延时（ms）
 */
void PlayDotAnimation(uint16_t num_pts, uint16_t frame_delay)
{
    static uint8_t  xs[100], ys[100];
    static int8_t   dx[100], dy[100];
    static uint8_t  inited = 0;

    if (!inited) {
        inited = 1;
        /* 用 SysTick 当前计数为随机种子 */
        srand(SysTick->VAL & 0xFFFFFF);
        for (uint16_t i = 0; i < num_pts; i++) {
            xs[i] = rand() % 128;    // OLED_WIDTH = 128
            ys[i] = rand() % 64;   // OLED_HEIGHT = 64
            dx[i] = (rand() % 3) - 1;        // -1,0,+1
            dy[i] = (rand() % 3) - 1;
            if (dx[i] == 0 && dy[i] == 0) {
                dx[i] = 1;
            }
        }
    }

    while (1) {
        OLED_Clear();
        for (uint16_t i = 0; i < num_pts; i++) {
            /* 更新坐标 */
            xs[i] += dx[i];
            ys[i] += dy[i];
            /* 碰边反弹 */
            if (xs[i] == 0 || xs[i] >= 128  - 1) dx[i] = -dx[i];
            if (ys[i] == 0 || ys[i] >= 64 - 1) dy[i] = -dy[i];
            /* 画点 */
            OLED_DrawPoint(xs[i], ys[i], 1);
        }
        OLED_Refresh();
        Delay_ms(frame_delay);
    }
}

/**
 * @brief  连续运行直线动画
 * @param  num_lines:    同时运动的直线条数（≤20）
 * @param  frame_delay:  帧间延时（ms）
 */
void PlayLineAnimation(uint8_t num_lines, uint16_t frame_delay)
{
    // 最多支持 20 条直线
    if (num_lines > 20) num_lines = 20;

    // 局部静态数组，第一次进来才初始化
    static uint8_t  x1[20], y1[20], x2[20], y2[20];
    static int8_t   dx1[20], dy1[20], dx2[20], dy2[20];
    static uint8_t  inited = 0;

    if (!inited) {
        inited = 1;
        // 用 SysTick 当前计数做随机种子
        srand(SysTick->VAL & 0xFFFFFF);
        for (uint8_t i = 0; i < num_lines; i++) {
            x1[i] = rand() % 128;
            y1[i] = rand() % 64;
            x2[i] = rand() % 128;
            y2[i] = rand() % 64;
            dx1[i] = (rand() % 3) - 1;  // -1,0,+1
            dy1[i] = (rand() % 3) - 1;
            dx2[i] = (rand() % 3) - 1;
            dy2[i] = (rand() % 3) - 1;
            // 保证至少有一个端点在动
            if (dx1[i]==0 && dy1[i]==0 && dx2[i]==0 && dy2[i]==0) {
                dx2[i] = 1;
            }
        }
    }

    // 无限循环，直接动画
    while (1) {
        OLED_Clear();
        for (uint8_t i = 0; i < num_lines; i++) {
            // 更新端点1
            x1[i] = x1[i] + dx1[i];
            y1[i] = y1[i] + dy1[i];
            if (x1[i] == 0 || x1[i] >= 128  - 1) dx1[i] = -dx1[i];
            if (y1[i] == 0 || y1[i] >= 64 - 1) dy1[i] = -dy1[i];
            // 更新端点2
            x2[i] = x2[i] + dx2[i];
            y2[i] = y2[i] + dy2[i];
            if (x2[i] == 0 || x2[i] >= 128  - 1) dx2[i] = -dx2[i];
            if (y2[i] == 0 || y2[i] >= 64 - 1) dy2[i] = -dy2[i];

            // 画直线：mode=1 填充（亮线）
            OLED_DrawLine(x1[i], y1[i], x2[i], y2[i], 1);
        }
        OLED_Refresh();
        Delay_ms(frame_delay);
    }
}

/**
 * @brief  绘制多条线绕中心旋转的动画
 * @param  num_lines:    线条数量（建议 4～16）
 * @param  frame_delay:  每帧延时（ms）
 */
void PlayPatternLineAnimation(uint8_t num_lines, uint16_t frame_delay)
{
    static uint8_t  inited = 0;
    // 局部静态：中心、半径、基础角度和每帧增量
    static float    cx, cy, radius;
    static float    base_angle, delta_angle;

    if (!inited) {
        inited      = 1;
        // 计算中心和最大半径（留一点边距）
        cx          = (float)128  / 2.0f;
        cy          = (float)64 / 2.0f;
        radius      = (64 < 128 ? 64 : 128) * 0.45f;
        base_angle  = 0.0f;
        delta_angle = 0.05f;            // 每帧旋转 0.05 弧度，大约 3°
        // 限制线条数量
        if (num_lines < 1)   num_lines = 1;
        if (num_lines > 32)  num_lines = 32;
    }

    while (1) {
        OLED_Clear();

        // 对每条线，计算它的角度偏移并绘制
        for (uint8_t i = 0; i < num_lines; i++) {
            // 当前线的角度 = 基础角 + 均匀分布偏移
            float angle = base_angle + (2.0f * 3.1415926f * i) / (float)num_lines;
            // 起点固定在中心
            uint8_t x1 = (uint8_t)cx;
            uint8_t y1 = (uint8_t)cy;
            // 终点按极坐标计算
            uint8_t x2 = (uint8_t)(cx + cosf(angle) * radius);
            uint8_t y2 = (uint8_t)(cy + sinf(angle) * radius);
            // 绘制实线（mode=1）
            OLED_DrawLine(x1, y1, x2, y2, 1);
        }

        OLED_Refresh();
        Delay_ms(frame_delay);

        // 更新基础角度，使所有线条同步旋转
        base_angle += delta_angle;
        // 保持 base_angle 在 0～2π 之间，避免 float 溢出
        if (base_angle >= 2.0f * 3.1415926f) {
            base_angle -= 2.0f * 3.1415926f;
        }
    }
}

/**
 * @brief  在 OLED 上绘制奥运五环
 * @note   单色屏只能用描边，按国际五环排列比例来布局
 */
void DrawOlympicRings(void)
{
    const uint8_t r         = 10;                             // 半径
    const uint8_t h_gap     = r * 2 + 5;                      // 同行环间水平间距
    const uint8_t v_gap     = r + 5;                          // 行间垂直间距
    // 计算三环行的起点 X，使其水平居中
    const uint8_t start_x   = (128 - (3 * (2*r) + 2 * 5)) / 2 + r;
    const uint8_t top_y     = 20;                             // 上行 Y 坐标
    const uint8_t bottom_y  = top_y + v_gap;                  // 下行 Y 坐标

    // 上排三环
    OLED_DrawCircle(start_x                , top_y,    r);
    OLED_DrawCircle(start_x + h_gap        , top_y,    r);
    OLED_DrawCircle(start_x + 2 * h_gap    , top_y,    r);
    // 下排两环：水平在上排环的间隙中间
    OLED_DrawCircle(start_x + h_gap / 2    , bottom_y, r);
    OLED_DrawCircle(start_x + 3 * h_gap / 2, bottom_y, r);

    OLED_Refresh();
}

/**
 * @brief 动画：扩散水波圈圈
 * @param max_r       最大半径（建议 ≤ 屏幕高度 / 2）
 * @param frame_delay 每帧延时(ms)
 */
void PlayCircleExpandAnimation(uint8_t max_r, uint16_t frame_delay)
{
    const uint8_t cx = 128 / 2;
    const uint8_t cy = 64 / 2;

    while (1) {
        OLED_Clear();

        for (uint8_t r = 1; r <= max_r; r += 5) { // 每次增加5像素间隔
            OLED_DrawCircle(cx, cy, r);
            OLED_Refresh();
            Delay_ms(frame_delay);
        }

        // 停顿一下再开始下一轮
        Delay_ms(300);
    }
}
