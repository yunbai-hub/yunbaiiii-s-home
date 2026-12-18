#ifndef __SERVO_H
#define __SERVO_H

extern TIM_HandleTypeDef htim2;  // 添加到文件顶部变量声明区

/*变量定义部分*/
/*舵机角度定义避障*/
#define trunL 130  //左转舵机旋转角度
#define trunR 70  //右转舵机旋转角度
#define trunF 100  //向前朝向

/*函数声明部分*/
void SG90_SetAngle(uint8_t angle);


#endif
