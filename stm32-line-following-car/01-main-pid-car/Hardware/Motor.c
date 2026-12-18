#include "stm32f1xx_hal.h"  // 根据您的芯片型号选择正确的头文件
#include "Motor.h"
#include "servo.h"



/****************************打开直流电机端口的定时器************************************/
void motor_startTimer()
{
  /*电机*/
        HAL_TIM_PWM_Start(&motor_timer,Rmotor_ch1);
        HAL_TIM_PWM_Start(&motor_timer,Rmotor_ch2);
        HAL_TIM_PWM_Start(&motor_timer,Lmotor_ch1);
        HAL_TIM_PWM_Start(&motor_timer,Lmotor_ch2);
}


/****************************小车轮子转动驱动代码************************************/

void Forward(uint16_t speed)
	
{/* 前进 */

	 __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch1, 0);//电机1左轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch2, speed);
		__HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch1, speed);//电机2右轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch2, 0);	 
    
}

void Backward(uint16_t speed)
{/* 后退 */
	
    __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch1, speed);//电机1左轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch2, 0);
		__HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch1, 0);//电机2右轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch2, speed);	 
	
	
}

void Turn_Right(uint16_t speed)//
{/* 右转 */

	  __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch2, speed);//电机1左轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch1, 0);
		__HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch2, speed);//电机2右轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch1, 0);
	
}
void Turn_Left(uint16_t speed)
{/* 左转 */
	
	 __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch2, 0);//电机1左轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Lmotor_ch1, speed);
		__HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch2, 0);//电机2右轮
    __HAL_TIM_SET_COMPARE(&motor_timer, Rmotor_ch1, speed);
}
void Stopward(void)
{/* 停止 */
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, 0);
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, 0);
		__HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_3, 0);
    __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_4, 0);
}



