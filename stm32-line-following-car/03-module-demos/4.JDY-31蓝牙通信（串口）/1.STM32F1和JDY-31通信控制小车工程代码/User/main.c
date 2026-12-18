#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"
#include "USART1.h"


extern u8 RxData;


/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/
int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
	
	LED_Init();              //LED灯初始化
	USART1_Init(9600); //初始化串口1，接JDY-31蓝牙模块
	
	
	while(1)
	{
		switch(RxData)
		{
			case 0x00:
				LED_Close();
				break;
			case 0x01:
				LED_Open();
				break;
		}
		
	
	}
}

