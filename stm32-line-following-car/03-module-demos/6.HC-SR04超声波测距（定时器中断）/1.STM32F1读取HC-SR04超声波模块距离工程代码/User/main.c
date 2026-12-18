#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"
#include "OLED.h"
#include "HCSR04.h"



uint16_t HCSR04_Distance=0;  //超声波测到的距离


/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/
int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	LED_Init();              //LED灯初始化
	
	OLED_Init();          //OLED初始化
	OLED_ColorTurn(0);    //0正常显示，1 反色显示
	OLED_DisplayTurn(0);  //0正常显示 1 屏幕翻转显示
	OLED_Clear();         //清屏
	OLED_Refresh();       //更新显存到OLED(即刷新刚写入的数据,刷新屏幕)
	//OLED静态显示字符
	OLED_ShowString(0,0,"chenjiayou!",16,1);
	OLED_ShowString(0,24,"SR04:",24,1); OLED_ShowString(96,24,"cm",24,1);   //超声波数据
	OLED_Refresh();             //更新显存到OLED(即刷新刚写入的数据,刷新屏幕)
	
	HCSR04_Init();
	
	while(1)
	{
		HCSR04_Distance = HCSR04_GetValue();    //单位厘米
		
		OLED_ShowNum(60,24,HCSR04_Distance,3,24,1);
		OLED_Refresh();       //更新显存到OLED(即刷新刚写入的数据,刷新屏幕)
		
	}
}

