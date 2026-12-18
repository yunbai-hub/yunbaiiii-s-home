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
#include "Motor.h"
#include "OLED.h"
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */
typedef enum {
    STATE_STANDBY,      /* Power-on standby: LEDs blink, wait for key1 */
    STATE_TRACKING,     /* Actively following the line */
    STATE_PIVOT_LEFT,   /* Non-blocking pivot turn left */
    STATE_PIVOT_RIGHT,  /* Non-blocking pivot turn right */
    STATE_LOST_LINE,    /* Non-blocking lost line recovery */
    STATE_FINISHED      /* All 4 sensors on black; stop and signal */
} LineFollow_State_t;
/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */
#define LineL HAL_GPIO_ReadPin(left_line_GPIO_Port,left_line_Pin)
#define LineML HAL_GPIO_ReadPin(middle_left_GPIO_Port,middle_left_Pin)
#define LineMR HAL_GPIO_ReadPin(middle_right_GPIO_Port,middle_right_Pin)
#define LineR HAL_GPIO_ReadPin(right_line_GPIO_Port,right_line_Pin)

/* ---- PID tuning constants ---- */
#define PID_KP           6.0f    /* Proportional gain (stronger turning) */
#define PID_KI           0.12f   /* Integral gain */
#define PID_KD           3.0f    /* Derivative gain */
#define PID_INTEGRAL_MAX 60.0f   /* Anti-windup limit */

/* ---- Speed constants ---- */
#define BASE_SPEED        65     /* Cruise speed (lower = stronger differential) */
#define MAX_SPEED          99    /* Maximum motor PWM */
#define CORNER_PIVOT      90     /* Corner pivot speed */
#define CORNER_SEEK        55     /* Corner line-seek speed */
#define REVERSE_SPEED      50     /* Lost-line reverse speed */

/* ---- Non-linear turn boost: amplifies correction when line is far off-center ---- */
/*      error>2.0 → boost=2.2x  (hard turn, push one motor toward reverse)          */
/*      error>1.0 → boost=1.5x  (moderate turn)                                     */
/*      error<1.0 → boost=1.0x  (fine PID control)                                  */
#define TURN_BOOST_HIGH   2.2f
#define TURN_BOOST_MID    1.5f
#define TURN_BOOST_NONE   1.0f

/* ---- Non-blocking timer constants (ms) ---- */
#define MIN_PIVOT_TIME      300   /* Min time to pivot to clear old line */
#define MAX_PIVOT_TIME     3000   /* Max time to pivot before timeout */
#define MAX_LOST_TIME      2000   /* Max time to reverse before timeout */

/* ---- Corner confirmation time (ms) ---- */
/* PID runs first; pivot only triggers if the corner pattern persists this long */
/* S-curves resolve within this window; true 90° corners do not */
#define CORNER_CONFIRM_TIME  120

/* ---- Finish debounce: all-4-black must sustain this many cycles (~1ms each) ---- */
#define FINISH_DEBOUNCE_COUNT  30

/* ---- Sensor weights: L=-3, ML=-1, MR=+1, R=+3 ---- */
/* ---- Error range: -3.0 (far left) to +3.0 (far right) ---- */
/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */
LineFollow_State_t state = STATE_STANDBY;  /* State machine current state */
uint8_t  finish_debounce     = 0;          /* Consecutive all-black readings */
float    pid_integral        = 0.0f;       /* PID integral accumulator */
float    pid_prev_error      = 0.0f;       /* PID previous error */
uint32_t state_timer         = 0;          /* Non-blocking timer tracking */
float    last_non_zero_error = 0.0f;       /* Last known line error */
uint32_t left_corner_timer   = 0;          /* Time left corner pattern sustained */
uint32_t right_corner_timer  = 0;          /* Time right corner pattern sustained */
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */
void Buzzer_Beep(uint16_t duration_ms);
void FinishSignal(void);
void PID_Reset(void);
void SetMotorDifferential(int16_t left_speed, int16_t right_speed);
float CalcSensorError(uint8_t L, uint8_t ML, uint8_t MR, uint8_t R);
void LineFollowing_Tracking(LineFollow_State_t *p_state);
void LineFollowing_PivotLeft(LineFollow_State_t *p_state);
void LineFollowing_PivotRight(LineFollow_State_t *p_state);
void LineFollowing_LostLine(LineFollow_State_t *p_state);
/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */

/* =================================================================== */
/*  Buzzer control                                                     */
/* =================================================================== */

/**
  * @brief  Sound buzzer for specified duration (active LOW)
  */
void Buzzer_Beep(uint16_t duration_ms)
{
    HAL_GPIO_WritePin(buzzer_GPIO_Port, buzzer_Pin, GPIO_PIN_RESET);
    HAL_Delay(duration_ms);
    HAL_GPIO_WritePin(buzzer_GPIO_Port, buzzer_Pin, GPIO_PIN_SET);
    HAL_Delay(100);
}

/**
  * @brief  Finish signal: 3 short beeps + 1 long beep
  */
void FinishSignal(void)
{
    int i;
    for (i = 0; i < 3; i++)
    {
        Buzzer_Beep(100);
    }
    HAL_GPIO_WritePin(buzzer_GPIO_Port, buzzer_Pin, GPIO_PIN_RESET);
    HAL_Delay(500);
    HAL_GPIO_WritePin(buzzer_GPIO_Port, buzzer_Pin, GPIO_PIN_SET);
}

/* =================================================================== */
/*  Motor differential drive (direct PWM, no Motor.c dependency)        */
/* =================================================================== */

/**
  * @brief  Set left/right motor speeds independently via TIM1 PWM.
  *         Positive = forward, negative = reverse.
  *         Range: -MAX_SPEED to +MAX_SPEED.
  */
void SetMotorDifferential(int16_t left_speed, int16_t right_speed)
{
    /* Clamp */
    if (left_speed  >  MAX_SPEED) left_speed  =  MAX_SPEED;
    if (left_speed  < -MAX_SPEED) left_speed  = -MAX_SPEED;
    if (right_speed >  MAX_SPEED) right_speed =  MAX_SPEED;
    if (right_speed < -MAX_SPEED) right_speed = -MAX_SPEED;

    /* Left motor: CH1=reverse, CH2=forward */
    if (left_speed >= 0)
    {
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, 0);
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, left_speed);
    }
    else
    {
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_1, (uint16_t)(-left_speed));
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_2, 0);
    }

    /* Right motor: CH3=forward, CH4=reverse */
    if (right_speed >= 0)
    {
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_3, right_speed);
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_4, 0);
    }
    else
    {
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_3, 0);
        __HAL_TIM_SET_COMPARE(&htim1, TIM_CHANNEL_4, (uint16_t)(-right_speed));
    }
}

/* =================================================================== */
/*  Weighted sensor error calculation                                  */
/* =================================================================== */

/**
  * @brief  Calculate continuous position error from 4 binary sensors.
  *         Sensors active-LOW (0 = black line detected).
  *         Weights: L=-3, ML=-1, MR=+1, R=+3.
  *         Returns: -3.0 (line far left) ... 0 (centered) ... +3.0 (far right)
  */
float CalcSensorError(uint8_t L, uint8_t ML, uint8_t MR, uint8_t R)
{
    /* Invert: 1 = sensor sees black, 0 = sees white */
    int8_t sL  = (L  == 0) ? 1 : 0;
    int8_t sML = (ML == 0) ? 1 : 0;
    int8_t sMR = (MR == 0) ? 1 : 0;
    int8_t sR  = (R  == 0) ? 1 : 0;

    float error = (float)(sL * (-3) + sML * (-1) + sMR * 1 + sR * 3);
    int   sum   = sL + sML + sMR + sR;

    if (sum > 0)
        error /= (float)sum;   /* Normalize by active sensor count */

    return error;
}

/* =================================================================== */
/*  PID controller                                                     */
/* =================================================================== */

/**
  * @brief  Reset PID state (call when entering TRACKING)
  */
void PID_Reset(void)
{
    pid_integral   = 0.0f;
    pid_prev_error = 0.0f;
}

/**
  * @brief  Compute PID output from sensor error.
  *         Returns differential adjustment for motor speeds.
  */
float PID_Compute(float error)
{
    float derivative;

    pid_integral += error;

    /* Anti-windup clamp */
    if (pid_integral >  PID_INTEGRAL_MAX) pid_integral =  PID_INTEGRAL_MAX;
    if (pid_integral < -PID_INTEGRAL_MAX) pid_integral = -PID_INTEGRAL_MAX;

    derivative = error - pid_prev_error;
    pid_prev_error = error;

    return PID_KP * error + PID_KI * pid_integral + PID_KD * derivative;
}

/* =================================================================== */
/*  Main line-following logic                                          */
/* =================================================================== */

/**
  * @brief  Core tracking: corner detection → PID → differential drive.
  *         Called every ~1ms from STATE_TRACKING.
  */
void LineFollowing_Tracking(LineFollow_State_t *p_state)
{
    uint8_t L  = LineL;
    uint8_t ML = LineML;
    uint8_t MR = LineMR;
    uint8_t R  = LineR;

    /* ================================================================ */
    /*  P0: Finish detection (all 4 sensors on black)                    */
    /*      Debounced FINISH_DEBOUNCE_COUNT cycles to avoid T-junction   */
    /* ================================================================ */
    if (L == 0 && ML == 0 && MR == 0 && R == 0)
    {
        finish_debounce++;
        if (finish_debounce >= FINISH_DEBOUNCE_COUNT)
        {
            Stopward();
            *p_state = STATE_FINISHED;
            return;
        }
    }
    else
    {
        finish_debounce = 0;
    }

    /* ================================================================ */
    /*  P1: Lost line (all 4 sensors white) → slow reverse to recover   */
    /* ================================================================ */
    if (L == 1 && ML == 1 && MR == 1 && R == 1)
    {
        left_corner_timer  = 0;
        right_corner_timer = 0;
        state_timer = HAL_GetTick();
        SetMotorDifferential(-REVERSE_SPEED, -REVERSE_SPEED);
        *p_state = STATE_LOST_LINE;
        return;
    }

    /* ================================================================ */
    /*  P2: PID normal tracking with non-linear turn boost               */
    /* ================================================================ */
    {
        float error     = CalcSensorError(L, ML, MR, R);
        float abs_error = (error > 0.0f) ? error : -error;
        float boost;
        float pid_out;
        int16_t left_speed;
        int16_t right_speed;

        /* Non-linear boost: bigger error → bigger motor differential */
        if      (abs_error > 2.0f) boost = TURN_BOOST_HIGH;
        else if (abs_error > 1.0f) boost = TURN_BOOST_MID;
        else                       boost = TURN_BOOST_NONE;

        if (error != 0.0f) last_non_zero_error = error;

        pid_out     = PID_Compute(error) * boost;
        left_speed  = (int16_t)(BASE_SPEED - pid_out);
        right_speed = (int16_t)(BASE_SPEED + pid_out);

        SetMotorDifferential(left_speed, right_speed);
    }

    /* ================================================================ */
    /*  P3: 90° corner detection with time confirmation                  */
    /*                                                                    */
    /*  KEY IDEA: PID already ran above.                                  */
    /*  If the sharp-corner pattern (L+ML black, MR+R white) persists    */
    /*  for CORNER_CONFIRM_TIME ms, PID has FAILED to resolve it →       */
    /*  it is a true 90° corner, not an S-curve. Trigger pivot.          */
    /*                                                                    */
    /*  S-curves: PID resolves the deviation within the window → no pivot*/
    /*  90° corners: pattern persists past the window → pivot triggered  */
    /* ================================================================ */

    /* Left 90° corner: L+ML black, MR+R white */
    if (L == 0 && ML == 0 && MR == 1 && R == 1)
    {
        right_corner_timer = 0;  /* reset opposite-side timer */
        if (left_corner_timer == 0)
            left_corner_timer = HAL_GetTick();

        if (HAL_GetTick() - left_corner_timer >= CORNER_CONFIRM_TIME)
        {
            /* Corner confirmed: PID failed for 120ms → pivot left */
            left_corner_timer = 0;
            PID_Reset();
            state_timer = HAL_GetTick();
            SetMotorDifferential(-CORNER_PIVOT, CORNER_PIVOT);
            *p_state = STATE_PIVOT_LEFT;
        }
    }
    /* Right 90° corner: MR+R black, L+ML white */
    else if (L == 1 && ML == 1 && MR == 0 && R == 0)
    {
        left_corner_timer = 0;  /* reset opposite-side timer */
        if (right_corner_timer == 0)
            right_corner_timer = HAL_GetTick();

        if (HAL_GetTick() - right_corner_timer >= CORNER_CONFIRM_TIME)
        {
            /* Corner confirmed: PID failed for 120ms → pivot right */
            right_corner_timer = 0;
            PID_Reset();
            state_timer = HAL_GetTick();
            SetMotorDifferential(CORNER_PIVOT, -CORNER_PIVOT);
            *p_state = STATE_PIVOT_RIGHT;
        }
    }
    else
    {
        /* Pattern not a sharp corner: reset both timers */
        left_corner_timer  = 0;
        right_corner_timer = 0;
    }
}

/**
  * @brief  Non-blocking pivot turn left until middle sensors find the line.
  */
void LineFollowing_PivotLeft(LineFollow_State_t *p_state)
{
    uint32_t elapsed = HAL_GetTick() - state_timer;

    /* Timeout: pivot too long → enter lost-line recovery instead of halting */
    if (elapsed >= MAX_PIVOT_TIME)
    {
        state_timer = HAL_GetTick();
        SetMotorDifferential(-REVERSE_SPEED, -REVERSE_SPEED);
        *p_state = STATE_LOST_LINE;
        return;
    }

    /* Keep pivoting left */
    SetMotorDifferential(-CORNER_PIVOT, CORNER_PIVOT);

    /* Only start seeking the new line after minimum pivot time has elapsed */
    if (elapsed >= MIN_PIVOT_TIME)
    {
        if (LineML == 0 || LineMR == 0)
        {
            Stopward();
            PID_Reset();
            *p_state = STATE_TRACKING;
        }
    }
}

/**
  * @brief  Non-blocking pivot turn right until middle sensors find the line.
  */
void LineFollowing_PivotRight(LineFollow_State_t *p_state)
{
    uint32_t elapsed = HAL_GetTick() - state_timer;

    /* Timeout: pivot too long → enter lost-line recovery instead of halting */
    if (elapsed >= MAX_PIVOT_TIME)
    {
        state_timer = HAL_GetTick();
        SetMotorDifferential(-REVERSE_SPEED, -REVERSE_SPEED);
        *p_state = STATE_LOST_LINE;
        return;
    }

    /* Keep pivoting right */
    SetMotorDifferential(CORNER_PIVOT, -CORNER_PIVOT);

    /* Only start seeking the new line after minimum pivot time has elapsed */
    if (elapsed >= MIN_PIVOT_TIME)
    {
        if (LineML == 0 || LineMR == 0)
        {
            Stopward();
            PID_Reset();
            *p_state = STATE_TRACKING;
        }
    }
}

/**
  * @brief  Non-blocking lost line recovery: slow reverse until any sensor finds the line.
  */
void LineFollowing_LostLine(LineFollow_State_t *p_state)
{
    uint32_t elapsed = HAL_GetTick() - state_timer;

    /* Timeout safety check */
    if (elapsed >= MAX_LOST_TIME)
    {
        Stopward();
        *p_state = STATE_FINISHED;
        return;
    }

    /* Keep reversing slowly */
    SetMotorDifferential(-REVERSE_SPEED, -REVERSE_SPEED);

    /* Check if any sensor reacquires the line */
    if (LineL == 0 || LineML == 0 || LineMR == 0 || LineR == 0)
    {
        Stopward();
        PID_Reset();
        *p_state = STATE_TRACKING;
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
		OLED_Init();
		OLED_Clear();
		OLED_ShowString(0, 0, "27", OLED_8X16);
		OLED_ShowString(0, 22, "2529010215", OLED_8X16);
		OLED_ShowString(0, 44, "2529010219", OLED_8X16);
		OLED_Update();

		motor_startTimer();
  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    switch (state)
    {
      /* ================================================================ */
      /*  STATE_STANDBY: LEDs blink, wait for key1 press                  */
      /* ================================================================ */
      case STATE_STANDBY:
      {
        /* Check key1 (PB7, active LOW, with debounce) */
        if (HAL_GPIO_ReadPin(key1_GPIO_Port, key1_Pin) == GPIO_PIN_RESET)
        {
          HAL_Delay(20);
          if (HAL_GPIO_ReadPin(key1_GPIO_Port, key1_Pin) == GPIO_PIN_RESET)
          {
            /* Wait for key release */
            while (HAL_GPIO_ReadPin(key1_GPIO_Port, key1_Pin) == GPIO_PIN_RESET);
            /* Turn off LEDs */
            HAL_GPIO_WritePin(left_led_GPIO_Port, left_led_Pin, GPIO_PIN_SET);
            HAL_GPIO_WritePin(right_led_GPIO_Port, right_led_Pin, GPIO_PIN_SET);
            
            PID_Reset();
            state = STATE_TRACKING;
            break;
          }
        }

        /* Non-blocking LED blink every 300ms */
        static uint32_t blink_timer = 0;
        static uint8_t led_state = 0;
        if (HAL_GetTick() - blink_timer >= 300)
        {
          blink_timer = HAL_GetTick();
          led_state = !led_state;
          if (led_state)
          {
            HAL_GPIO_WritePin(left_led_GPIO_Port, left_led_Pin, GPIO_PIN_RESET);
            HAL_GPIO_WritePin(right_led_GPIO_Port, right_led_Pin, GPIO_PIN_RESET);
          }
          else
          {
            HAL_GPIO_WritePin(left_led_GPIO_Port, left_led_Pin, GPIO_PIN_SET);
            HAL_GPIO_WritePin(right_led_GPIO_Port, right_led_Pin, GPIO_PIN_SET);
          }
        }
        HAL_Delay(1);
        break;
      }

      /* ================================================================ */
      /*  STATE_TRACKING: follow the line                                 */
      /* ================================================================ */
      case STATE_TRACKING:
      {
        LineFollowing_Tracking(&state);
        HAL_Delay(1);  /* ~1ms control cycle */
        break;
      }

      /* ================================================================ */
      /*  STATE_PIVOT_LEFT: non-blocking left pivot turn                  */
      /* ================================================================ */
      case STATE_PIVOT_LEFT:
      {
        LineFollowing_PivotLeft(&state);
        HAL_Delay(1);  /* ~1ms control cycle */
        break;
      }

      /* ================================================================ */
      /*  STATE_PIVOT_RIGHT: non-blocking right pivot turn                 */
      /* ================================================================ */
      case STATE_PIVOT_RIGHT:
      {
        LineFollowing_PivotRight(&state);
        HAL_Delay(1);  /* ~1ms control cycle */
        break;
      }

      /* ================================================================ */
      /*  STATE_LOST_LINE: non-blocking lost line recovery                */
      /* ================================================================ */
      case STATE_LOST_LINE:
      {
        LineFollowing_LostLine(&state);
        HAL_Delay(1);  /* ~1ms control cycle */
        break;
      }

      /* ================================================================ */
      /*  STATE_FINISHED: stop, signal, halt forever                      */
      /* ================================================================ */
      case STATE_FINISHED:
      {
        /* Turn on both LEDs as visual finish indicator */
        HAL_GPIO_WritePin(left_led_GPIO_Port, left_led_Pin, GPIO_PIN_RESET);
        HAL_GPIO_WritePin(right_led_GPIO_Port, right_led_Pin, GPIO_PIN_RESET);

        /* Play 3-short + 1-long buzzer pattern */
        FinishSignal();

        /* Ensure buzzer is off */
        HAL_GPIO_WritePin(buzzer_GPIO_Port, buzzer_Pin, GPIO_PIN_SET);

        /* Permanent halt */
        while (1)
        {
        }
      }
    }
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

#ifdef  USE_FULL_ASSERT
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
