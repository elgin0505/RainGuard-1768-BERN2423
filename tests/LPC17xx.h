/**
 * @file  LPC17xx.h (Test & Cross-Check Shim)
 * @brief CMSIS-compatible NXP LPC1768 peripheral register struct definitions
 *        used for local Arm Compiler 6 (Clang) syntax checking and register
 *        unit tests. On Keil uVision5, Keil.LPC1700_DFP provides the real
 *        Device\Include\LPC17xx.h automatically.
 */

#ifndef TEST_MOCK_LPC17XX_H
#define TEST_MOCK_LPC17XX_H

#include <stdint.h>

#define __I  volatile const
#define __O  volatile
#define __IO volatile

typedef struct {
    __IO uint32_t PCONP;
    __IO uint32_t PCLKSEL0;
    __IO uint32_t PCLKSEL1;
} LPC_SC_TypeDef;

typedef struct {
    __IO uint32_t PINSEL0;
    __IO uint32_t PINSEL1;
    __IO uint32_t PINSEL2;
    __IO uint32_t PINSEL3;
    __IO uint32_t PINSEL4;
    __IO uint32_t PINMODE0;
    __IO uint32_t PINMODE1;
    __IO uint32_t PINMODE2;
    __IO uint32_t PINMODE3;
    __IO uint32_t PINMODE4;
} LPC_PINCON_TypeDef;

typedef struct {
    __IO uint32_t FIODIR;
    __IO uint32_t FIOMASK;
    __IO uint32_t FIOPIN;
    __IO uint32_t FIOSET;
    __O  uint32_t FIOCLR;
} LPC_GPIO_TypeDef;

typedef struct {
    __IO uint32_t ADCR;
    __IO uint32_t ADGDR;
         uint32_t RESERVED0;
    __IO uint32_t ADINTEN;
    __I  uint32_t ADDR0;
    __I  uint32_t ADDR1;
    __I  uint32_t ADDR2;
    __I  uint32_t ADDR3;
    __I  uint32_t ADDR4;
    __I  uint32_t ADDR5;
    __I  uint32_t ADDR6;
    __I  uint32_t ADDR7;
    __I  uint32_t ADSTAT;
    __IO uint32_t ADTRM;
} LPC_ADC_TypeDef;

typedef struct {
    __IO uint32_t CTRL;
    __IO uint32_t LOAD;
    __IO uint32_t VAL;
    __I  uint32_t CALIB;
} SysTick_Type;

extern uint32_t           SystemCoreClock;
extern LPC_SC_TypeDef     mock_sc;
extern LPC_PINCON_TypeDef mock_pincon;
extern LPC_GPIO_TypeDef   mock_gpio0;
extern LPC_GPIO_TypeDef   mock_gpio1;
extern LPC_ADC_TypeDef    mock_adc;
extern SysTick_Type       mock_systick;

void SystemCoreClockUpdate(void);

#define LPC_SC      (&mock_sc)
#define LPC_PINCON  (&mock_pincon)
#define LPC_GPIO0   (&mock_gpio0)
#define LPC_GPIO1   (&mock_gpio1)
#define LPC_ADC     (&mock_adc)
#define SysTick     (&mock_systick)

#endif /* TEST_MOCK_LPC17XX_H */
