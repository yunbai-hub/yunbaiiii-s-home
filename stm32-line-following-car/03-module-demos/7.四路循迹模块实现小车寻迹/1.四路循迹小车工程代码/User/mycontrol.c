#include "stm32f10x.h"
#include "Delay.h"
#include "Trace.h"
#include "MOTOR.h"



//寻迹任务
void Trace_task(void)
{

	if(X1==0&&X3==0) Set_Car_Speed(2800,2800);
		
	if(X1==1&&X3==0) Set_Car_Speed(2500,0);   //右转
		
	if(X1==0&&X3==1) Set_Car_Speed(0,2500);
	
	if(X2==1&&X1==1&&X3==1&&X4==0) Set_Car_Speed(3000,0);
		
	if(X2==0&&X1==1&&X3==1&&X4==1) Set_Car_Speed(0,3000);
		
	
	//拐右直角
	if(X3==0&&X4==0)
	{
		Delay_ms(200);
		Set_Car_Speed(0,0);  //停车一下
		Delay_ms(500);
		do
		{
			Set_Car_Speed(3000,-3000);  //原地右转
		}while(X1==0);
	}
	
	//拐左直角
	if(X2==0&&X1==0)
	{
		Delay_ms(200);
		Set_Car_Speed(0,0);  //停车一下
		Delay_ms(500);
		do
		{
			Set_Car_Speed(-3000,3000);  //原地左转
		}while(X3==0);
	}
	
	
	//if(X2==1&&X1==1&&X3==1&&X4==1) Set_Car_Speed(4000,4000);

}


