#ifndef __MOTOR_H
#define __MOTOR_H
/*电机对应定时器以及通道宏定义*/
extern TIM_HandleTypeDef htim1;  // 添加到文件顶部变量声明区

#define motor_timer htim1
//通道
#define Lmotor_ch1 TIM_CHANNEL_1
#define Lmotor_ch2 TIM_CHANNEL_2
#define Rmotor_ch1 TIM_CHANNEL_3
#define Rmotor_ch2 TIM_CHANNEL_4

/*电机速度相关控制*/
#define speed_Trun_HIGH 75 // 高速转向
#define speed_Trun_LOW 72 // 低速转向
#define speed_High 60     // 高速前进
#define speed_Low 50      // 低速前进


/*相关控制函数声明*/
void motor_startTimer(void);
void Forward(uint16_t speed);
void Backward(uint16_t speed);
void Turn_Right(uint16_t speed);
void Turn_Left(uint16_t speed);
void Stopward(void);


#endif
