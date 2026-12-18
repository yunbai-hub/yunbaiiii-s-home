#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"
#include "TIM3_PWM.h"
#include "MOTOR.h"



/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/
int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	TIM3_PWM_Init(7199,1);   //定时器PWM模式初始化(5KHZ)，用于控制TB6612电机调速
	MOTOR_GPIO_Init();       //接TB6612引脚AIN1、AIN2、BIN1、BIN2，控制电机正反转
	LED_Init();              //LED灯初始化
	 
	while(1)
	{
		Set_Car_Speed(4500,4500); //直行
		//Set_Car_Speed(-5000,-5000); //后退
		//Set_Car_Speed(-5000,5000); //左转
		//Set_Car_Speed(5000,-5000); //右转
		//Set_Car_Speed(7200,7200); //全速直行
		//Set_Car_Speed(-7200,-7200); //全速后退
	}
}

