/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "tim.h"
#include "gpio.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include "Motor.h"  //里边包含了电机库函数的说明
#include "OLED.h"
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
//宏定义
#define LineL HAL_GPIO_ReadPin(left_line_GPIO_Port,left_line_Pin)
#define LineML HAL_GPIO_ReadPin(middle_left_GPIO_Port,middle_left_Pin)
#define LineMR HAL_GPIO_ReadPin(middle_right_GPIO_Port,middle_right_Pin)
#define LineR HAL_GPIO_ReadPin(right_line_GPIO_Port,right_line_Pin)

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */
int count=0;
//uint8_t allBlackCount = 0;  // 全黑计数器

char linel=0;
char liner=0;
char lineml=0;
char linemr=0;
#define STATE_STRAIGHT  0
#define STATE_TURN_LEFT 1
#define STATE_TURN_RIGHT 2

uint8_t lastState = STATE_STRAIGHT;     // 上一次的状态
uint8_t isAllBlack = 0;                 // 是否在全黑状态
uint32_t allBlackStartTime = 0;         // 进入全黑的时刻
uint8_t hasOuterTriggered = 0;          // 进入全黑前是否有外侧传感器压线
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
void LineFollowing()
{
    uint8_t l = LineL;
    uint8_t ml = LineML;
    uint8_t mr = LineMR;
    uint8_t r = LineR;
    
    // ===== 第一步：检测外侧传感器是否压线（用于辅助判断） =====
    // 如果外侧传感器压线，说明可能正在进入弯道
    if (l == 0 || r == 0)
    {
        hasOuterTriggered = 1;
    }
    
    // ===== 第二步：全黑处理 =====
    if (l == 0 && ml == 0 && mr == 0 && r == 0)
    {
        if (!isAllBlack)
        {
            // 刚进入全黑，记录时间
            isAllBlack = 1;
            allBlackStartTime = HAL_GetTick();
        }
        
        // 计算全黑持续时间
        uint32_t duration = HAL_GetTick() - allBlackStartTime;
        
        // 如果之前是直行状态，且全黑持续时间超过阈值，判定为终点
        if (lastState == STATE_STRAIGHT && duration > 150)
        {
            Stopward();
            while(1)
            {
                HAL_Delay(100);
            }
        }
        
        // 如果之前是转弯状态，继续转弯
        if (lastState == STATE_TURN_RIGHT)
        {
            Turn_Right(speed_Trun_HIGH);
            return;
        }
        else if (lastState == STATE_TURN_LEFT)
        {
            Turn_Left(speed_Trun_HIGH);
            return;
        }
        
        // 如果之前是直行但持续时间还短，继续直行（可能是入弯瞬间）
        Forward(speed_High);
        return;
    }
    else
    {
        // 退出全黑状态
        isAllBlack = 0;
        // 如果离开了全黑，重置外侧触发标志（但保留一小段时间，避免误判）
        // 这里我们延迟重置，在下面的转弯判断中会用到
    }
    // ===== 第三步：大转弯判断 =====
    // 右大转弯：右外侧压线 且 中间有压线
    // 或者：之前就在右转，且现在左外侧压线（继续右转完成弯道）
    if ((r == 0 && (ml == 0 || mr == 0)) ||
        (lastState == STATE_TURN_RIGHT && l == 0))
    {
        Turn_Right(speed_Trun_HIGH);
        HAL_Delay(60);
        lastState = STATE_TURN_RIGHT;
        return;
    }
    
    // 左大转弯：左外侧压线 且 中间有压线
    // 或者：之前就在左转，且现在右外侧压线（继续左转完成弯道）
    if ((l == 0 && (ml == 0 || mr == 0)) ||
        (lastState == STATE_TURN_LEFT && r == 0))
    {
        Turn_Left(speed_Trun_HIGH);
        HAL_Delay(60);
        lastState = STATE_TURN_LEFT;
        return;
    }
    
    // ===== 第四步：外侧微调 =====
    if (l == 0)
    {
        Turn_Left(70);
        HAL_Delay(10);
        lastState = STATE_TURN_LEFT;
        return;
    }
    if (r == 0)
    {
        Turn_Right(70);
        HAL_Delay(10);
        lastState = STATE_TURN_RIGHT;
        return;
    }
    
    // ===== 第五步：中间微调 =====
    if (ml == 0 && mr == 1)
    {
        Turn_Left(speed_Trun_LOW);
        HAL_Delay(10);
        lastState = STATE_TURN_LEFT;
        return;
    }
    if (ml == 1 && mr == 0)
    {
        Turn_Right(speed_Trun_LOW);
        HAL_Delay(10);
        lastState = STATE_TURN_RIGHT;
        return;
    }
    
    // ===== 第六步：直行 =====
    if (ml == 0 && mr == 0)
    {
        Forward(speed_High);
        lastState = STATE_STRAIGHT;
        // 直行时重置外侧触发标志
        hasOuterTriggered = 0;
    }
    else
    {
        // 全白或其他情况，默认直行
        Forward(speed_High);
        lastState = STATE_STRAIGHT;
        hasOuterTriggered = 0;
    }
}

	

/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_TIM1_Init();
  /* USER CODE BEGIN 2 */
	/*使能对应的定时器通道*/
//	HAL_TIM_PWM_Start(&htim1,TIM_CHANNEL_1);
//	HAL_TIM_PWM_Start(&htim1,TIM_CHANNEL_2);
//	HAL_TIM_PWM_Start(&htim1,TIM_CHANNEL_3);
//	HAL_TIM_PWM_Start(&htim1,TIM_CHANNEL_4);

//	motor_startTimer();
	
		OLED_Init();
		OLED_Clear();
		OLED_ShowString(0, 0, "27", OLED_8X16);
		OLED_ShowString(0, 22, "2529010215", OLED_8X16);
		OLED_ShowString(0, 44, "2529010219", OLED_8X16);
		OLED_Update();

  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
		motor_startTimer();
		LineFollowing();
//		HAL_GPIO_WritePin(right_led_GPIO_Port,right_led_Pin,GPIO_PIN_RESET);   //参数：端口，引脚，电平
//		HAL_GPIO_WritePin(left_led_GPIO_Port,left_led_Pin,GPIO_PIN_SET);
//		HAL_Delay(1500);
//		HAL_GPIO_WritePin(right_led_GPIO_Port,right_led_Pin,GPIO_PIN_SET);
//		HAL_GPIO_WritePin(left_led_GPIO_Port,left_led_Pin,GPIO_PIN_RESET);
//		HAL_Delay(1500);
//		if(HAL_GPIO_ReadPin(key1_GPIO_Port,key1_Pin)==0)  //key1(接地)按下 or 电源波动
//		{
//			HAL_Delay(100);   //间隔0.1秒后检测
//		//		  if(HAL_GPIO_ReadPin(key1_GPIO_Port,key1_Pin)==0)  //确定为key1按下，按键消抖
//				{
//					HAL_GPIO_WritePin(right_led_GPIO_Port,right_led_Pin,GPIO_PIN_SET); //右灯灭 //互锁
//					HAL_GPIO_WritePin(left_led_GPIO_Port,left_led_Pin,GPIO_PIN_RESET);  //左灯亮
//				}
//		}
//		/*//修改timx的通道y的pwm比较值为CCR,即修改占空比*/
//		__HAL_TIM_SET_COMPARE(&htim1,TIM_CHANNEL_1,80);
//		__HAL_TIM_SET_COMPARE(&htim1,TIM_CHANNEL_2,0);
//		
//		__HAL_TIM_SET_COMPARE(&htim1,TIM_CHANNEL_3,80);
//		__HAL_TIM_SET_COMPARE(&htim1,TIM_CHANNEL_4,0);//都是设置CCR值
		/*蜂鸣器*/
//		HAL_GPIO_WritePin(buzzer_GPIO_Port,buzzer_Pin,GPIO_PIN_SET); //1
//		HAL_Delay(1000);
//		HAL_GPIO_WritePin(buzzer_GPIO_Port,buzzer_Pin,GPIO_PIN_RESET); //0
//		HAL_Delay(1000);
//		if(HAL_GPIO_ReadPin(key1_GPIO_Port,key1_Pin)==0)  //key1(接地)按下 or 电源波动
//				{
//					HAL_Delay(100);   //间隔0.1秒后检测	
//			    if(HAL_GPIO_ReadPin(key1_GPIO_Port,key1_Pin)==0)  //确定为key1按下，按键消抖
//						{
//							while(HAL_GPIO_ReadPin(key1_GPIO_Port,key1_Pin)==0){
//								count++;};
//						}
//				}

    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.HSEPredivValue = RCC_HSE_PREDIV_DIV1;
  RCC_OscInitStruct.HSIState = RCC_HSI_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLMUL = RCC_PLL_MUL9;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV2;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV1;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_2) != HAL_OK)
  {
    Error_Handler();
  }
}

/* USER CODE BEGIN 4 */

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}
#ifdef USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
