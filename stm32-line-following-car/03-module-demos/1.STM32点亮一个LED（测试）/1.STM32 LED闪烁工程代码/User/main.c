#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"


/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/
int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	LED_Init();              //LED灯初始化
	 
	while(1)
	{
		LED_Flash();
		
	}
}

