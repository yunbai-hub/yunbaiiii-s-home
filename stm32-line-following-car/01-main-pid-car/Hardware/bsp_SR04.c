#include "tim.h"
#include "usart.h"
#include "gpio.h"
#include "bsp_SR04.h"


/*cubemx配置*/
//PC13为trig   PB8为Echo
//PB8设置定时器输出捕获模式，PSC 72-1 分辨率为1MHZ 1us 
//HC-SR04超声波模块的最大回波脉宽通常为 38ms，因此ccr为65535，切记不可低于回波的最大脉宽导致未收到回波但溢出的情况。
//输出捕获设置成一个直接捕获上升沿一个间接捕获下降沿，然后用ccr2-ccr1乘以分辨率算出时间


/******************************************************************************
 * 函  数： SR04_GETCM() 
 * 功  能： 超声波测量距离
 * 参  数： 无
 * 说  明： 功能针对PB8引脚采用输入捕获方式，一个进行间接捕获一个直接捕获，然后计算两个ccr的差乘以分辨率  
测量超声波传感器距离，返回结果（单位：米）。

使用步骤
发送10us触发信号

检测回波高电平时间

计算距离：距离 = (高电平时间 × 340m/s) / 2

返回值
成功：距离值（≥0）

失败：-1（超时）
 ******************************************************************************/
// 测量距离（主函数）
float SR04_GETCM() {
   
	
	
	// 1. 让计数器CNT归零
		__HAL_TIM_SET_COUNTER(&htim4, 0);
		
		// 2. 清除CC1\CC2标志位
		__HAL_TIM_CLEAR_FLAG(&htim4, TIM_FLAG_CC3);
		__HAL_TIM_CLEAR_FLAG(&htim4, TIM_FLAG_CC4);
		
		// 3. 启动输入捕获
		HAL_TIM_IC_Start(&htim4, TIM_CHANNEL_3);
		HAL_TIM_IC_Start(&htim4, TIM_CHANNEL_4);
    
    // 4. 发送10us Trig脉冲

		HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_SET);
		
		for(uint32_t i=0;i<10;i++);
		
		HAL_GPIO_WritePin(GPIOC, GPIO_PIN_13, GPIO_PIN_RESET);
    
    // 5. 等待回波（超时50ms）
    uint32_t timeout = HAL_GetTick() + 80;
    while (!(__HAL_TIM_GET_FLAG(&htim4, TIM_FLAG_CC3)) || 
           !(__HAL_TIM_GET_FLAG(&htim4, TIM_FLAG_CC4))) {
        if (HAL_GetTick() >= timeout) {
            HAL_TIM_IC_Stop(&htim4, TIM_CHANNEL_3);
            HAL_TIM_IC_Stop(&htim4, TIM_CHANNEL_4);
            return -1.0f; // 超时返回-1
        }
    }
    
    // 6. 停止捕获并计算距离
    HAL_TIM_IC_Stop(&htim4, TIM_CHANNEL_3);
    HAL_TIM_IC_Stop(&htim4, TIM_CHANNEL_4);
    
    uint16_t ccr1 = __HAL_TIM_GET_COMPARE(&htim4, TIM_CHANNEL_3);
    uint16_t ccr2 = __HAL_TIM_GET_COMPARE(&htim4, TIM_CHANNEL_4);
    return  ((ccr2 - ccr1) * 170.0f * 1e-6f)*100.0f;// 距离(cm) = （脉宽(us) * 声速(340m/s) / 2）*100
}

