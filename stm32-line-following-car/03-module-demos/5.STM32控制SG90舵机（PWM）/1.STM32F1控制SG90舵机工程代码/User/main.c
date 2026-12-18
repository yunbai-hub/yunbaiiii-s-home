#include "stm32f10x.h"                  // Device header
#include "Delay.h"
#include "LED.h"
#include "Servo.h"


extern u8 RxData;


/**** main 主函数代码 ***

*** 作者：陈加油嗯 ***

***关注微信公众号学习更多单片机知识：微信搜索“陈加油嗯” ***

*/
int main(void)
{
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);

	LED_Init();              //LED灯初始化
	myServo_Init(1999,719);        //定时器2，产生PWM波，周期20ms，50HZ，控制舵机

	Servo_SetAngle(90);  //初始化舵机的角度，转到90°（正对前方）
	
	while(1)
	{
		Servo_SetAngle(45);
		Servo_SetAngle(90);
		Servo_SetAngle(135);
		Servo_SetAngle(90);
	
	}
}

