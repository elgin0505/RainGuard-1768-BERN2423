/**
 * @file  LPC17xx.h (Real NXP LPC1768 MMIO Register Map for Arm GNU Toolchain)
 * @brief Byte-exact NXP LPC1768 peripheral memory map per UM10360 Rev. 4.1.
 */

#ifndef ARM_GCC_LPC17XX_H
#define ARM_GCC_LPC17XX_H

#include <stdint.h>

#define __I  volatile const
#define __O  volatile
#define __IO volatile

typedef struct {
    __IO uint32_t FLASHCFG;
         uint32_t RESERVED0[31];
    __IO uint32_t PLL0CON;
    __IO uint32_t PLL0CFG;
    __I  uint32_t PLL0STAT;
    __O  uint32_t PLL0FEED;
         uint32_t RESERVED1[4];
    __IO uint32_t PLL1CON;
    __IO uint32_t PLL1CFG;
    __I  uint32_t PLL1STAT;
    __O  uint32_t PLL1FEED;
         uint32_t RESERVED2[4];
    __IO uint32_t PCON;
    __IO uint32_t PCONP;        /* Offset 0x0C4 -> 0x400FC0C4 */
         uint32_t RESERVED3[15];
    __IO uint32_t CCLKCFG;
    __IO uint32_t USBCLKCFG;
    __IO uint32_t CLKSRCSEL;
    __IO uint32_t CANSLEEPCLR;
    __IO uint32_t CANWAKEFLAGS;
         uint32_t RESERVED4[10];
    __IO uint32_t EXTINT;
         uint32_t RESERVED5;
    __IO uint32_t EXTMODE;
    __IO uint32_t EXTPOLAR;
         uint32_t RESERVED6[12];
    __IO uint32_t RSID;
         uint32_t RESERVED7[7];
    __IO uint32_t SCS;
    __IO uint32_t IRCTRIM;
    __IO uint32_t PCLKSEL0;     /* Offset 0x1A8 -> 0x400FC1A8 */
    __IO uint32_t PCLKSEL1;
} LPC_SC_TypeDef;

typedef struct {
    __IO uint32_t PINSEL0;      /* 0x4002C000 */
    __IO uint32_t PINSEL1;      /* 0x4002C004 */
    __IO uint32_t PINSEL2;      /* 0x4002C008 */
    __IO uint32_t PINSEL3;      /* 0x4002C00C */
    __IO uint32_t PINSEL4;
    __IO uint32_t PINSEL5;
    __IO uint32_t PINSEL6;
    __IO uint32_t PINSEL7;
    __IO uint32_t PINSEL8;
    __IO uint32_t PINSEL9;
    __IO uint32_t PINSEL10;
         uint32_t RESERVED0[5];
    __IO uint32_t PINMODE0;     /* 0x4002C040 */
    __IO uint32_t PINMODE1;     /* 0x4002C044 */
    __IO uint32_t PINMODE2;     /* 0x4002C048 */
    __IO uint32_t PINMODE3;     /* 0x4002C04C */
    __IO uint32_t PINMODE4;
} LPC_PINCON_TypeDef;

typedef struct {
    __IO uint32_t FIODIR;       /* +0x00 */
         uint32_t RESERVED0[3];
    __IO uint32_t FIOMASK;      /* +0x10 */
    __IO uint32_t FIOPIN;       /* +0x14 */
    __IO uint32_t FIOSET;       /* +0x18 */
    __O  uint32_t FIOCLR;       /* +0x1C */
} LPC_GPIO_TypeDef;

typedef struct {
    __IO uint32_t ADCR;         /* 0x40034000 (AD0CR) */
    __IO uint32_t ADGDR;        /* 0x40034004 (AD0GDR) */
         uint32_t RESERVED0;
    __IO uint32_t ADINTEN;      /* 0x4003400C */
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
    __IO uint32_t CTRL;         /* 0xE000E010 */
    __IO uint32_t LOAD;         /* 0xE000E014 */
    __IO uint32_t VAL;          /* 0xE000E018 */
    __I  uint32_t CALIB;        /* 0xE000E01C */
} SysTick_Type;

#define LPC_SC_BASE       (0x400FC000UL)
#define LPC_PINCON_BASE   (0x4002C000UL)
#define LPC_ADC_BASE      (0x40034000UL)
#define LPC_GPIO0_BASE    (0x2009C000UL)
#define LPC_GPIO1_BASE    (0x2009C020UL)
#define SYSTICK_BASE      (0xE000E010UL)

#define LPC_SC            ((LPC_SC_TypeDef     *) LPC_SC_BASE)
#define LPC_PINCON        ((LPC_PINCON_TypeDef *) LPC_PINCON_BASE)
#define LPC_ADC           ((LPC_ADC_TypeDef    *) LPC_ADC_BASE)
#define LPC_GPIO0         ((LPC_GPIO_TypeDef   *) LPC_GPIO0_BASE)
#define LPC_GPIO1         ((LPC_GPIO_TypeDef   *) LPC_GPIO1_BASE)
#define SysTick           ((SysTick_Type       *) SYSTICK_BASE)

extern uint32_t SystemCoreClock;
void SystemInit(void);
void SystemCoreClockUpdate(void);

#endif /* ARM_GCC_LPC17XX_H */
