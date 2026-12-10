/**
 * @file    LPC17xx.h
 * @brief   Bare-metal CMSIS-compatible register definitions for NXP LPC1768
 *          (ARM Cortex-M3) for native macOS/Linux arm-none-eabi-gcc builds.
 *          All base addresses and offsets follow NXP UM10360.
 */

#ifndef GCC_LPC17XX_H
#define GCC_LPC17XX_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define __I  volatile const
#define __O  volatile
#define __IO volatile

/* ============================================================================
 * 1. CORTEX-M3 SYSTICK (ARMv7-M System Control Space: 0xE000 E010)
 * ========================================================================== */

typedef struct {
    __IO uint32_t CTRL;
    __IO uint32_t LOAD;
    __IO uint32_t VAL;
    __I  uint32_t CALIB;
} SysTick_Type;

#define SysTick_BASE        (0xE000E010UL)
#define SysTick             ((SysTick_Type *)SysTick_BASE)

/* ============================================================================
 * 2. SYSTEM CONTROL BLOCK (LPC_SC: 0x400F C000, UM10360 Ch. 3 & Ch. 4)
 * ========================================================================== */

typedef struct {
    __IO uint32_t FLASHCFG;             /* 0x000: Flash Accelerator Config */
         uint32_t RESERVED0[31];
    __IO uint32_t PLL0CON;              /* 0x080: PLL0 Control */
    __IO uint32_t PLL0CFG;              /* 0x084: PLL0 Configuration */
    __I  uint32_t PLL0STAT;             /* 0x088: PLL0 Status */
    __O  uint32_t PLL0FEED;             /* 0x08C: PLL0 Feed */
         uint32_t RESERVED1[4];
    __IO uint32_t PLL1CON;              /* 0x0A0 */
    __IO uint32_t PLL1CFG;              /* 0x0A4 */
    __I  uint32_t PLL1STAT;             /* 0x0A8 */
    __O  uint32_t PLL1FEED;             /* 0x0AC */
         uint32_t RESERVED2[4];
    __IO uint32_t PCON;                 /* 0x0C0 */
    __IO uint32_t PCONP;                /* 0x0C4: Power Control for Peripherals */
         uint32_t RESERVED3[15];
    __IO uint32_t CCLKCFG;              /* 0x104: CPU Clock Divider */
    __IO uint32_t USBCLKCFG;            /* 0x108 */
    __IO uint32_t CLKSRCSEL;            /* 0x10C: Clock Source Select */
         uint32_t RESERVED4[36];
    __IO uint32_t SCS;                  /* 0x1A0: System Control & Status */
         uint32_t RESERVED5;
    __IO uint32_t PCLKSEL0;             /* 0x1A8: Peripheral Clock Selection 0 */
    __IO uint32_t PCLKSEL1;             /* 0x1AC: Peripheral Clock Selection 1 */
} LPC_SC_TypeDef;

#define LPC_SC_BASE         (0x400FC000UL)
#define LPC_SC              ((LPC_SC_TypeDef *)LPC_SC_BASE)

/* ============================================================================
 * 3. PIN CONNECT BLOCK (LPC_PINCON: 0x4002 C000, UM10360 Ch. 8)
 * ========================================================================== */

typedef struct {
    __IO uint32_t PINSEL0;              /* 0x00 */
    __IO uint32_t PINSEL1;              /* 0x04 */
    __IO uint32_t PINSEL2;              /* 0x08 */
    __IO uint32_t PINSEL3;              /* 0x0C */
    __IO uint32_t PINSEL4;              /* 0x10 */
         uint32_t RESERVED0[11];
    __IO uint32_t PINMODE0;             /* 0x40 */
    __IO uint32_t PINMODE1;             /* 0x44 */
    __IO uint32_t PINMODE2;             /* 0x48 */
    __IO uint32_t PINMODE3;             /* 0x4C */
    __IO uint32_t PINMODE4;             /* 0x50 */
} LPC_PINCON_TypeDef;

#define LPC_PINCON_BASE     (0x4002C000UL)
#define LPC_PINCON          ((LPC_PINCON_TypeDef *)LPC_PINCON_BASE)

/* ============================================================================
 * 4. FAST GENERAL PURPOSE I/O (LPC_GPIO0/1: 0x2009 C000 / 0x2009 C020)
 * ========================================================================== */

typedef struct {
    __IO uint32_t FIODIR;               /* 0x00 */
         uint32_t RESERVED0[3];
    __IO uint32_t FIOMASK;              /* 0x10 */
    __IO uint32_t FIOPIN;               /* 0x14 */
    __IO uint32_t FIOSET;               /* 0x18 */
    __O  uint32_t FIOCLR;               /* 0x1C */
} LPC_GPIO_TypeDef;

#define LPC_GPIO0_BASE      (0x2009C000UL)
#define LPC_GPIO1_BASE      (0x2009C020UL)
#define LPC_GPIO0           ((LPC_GPIO_TypeDef *)LPC_GPIO0_BASE)
#define LPC_GPIO1           ((LPC_GPIO_TypeDef *)LPC_GPIO1_BASE)

/* ============================================================================
 * 5. 12-BIT ADC (LPC_ADC: 0x4003 4000, UM10360 Ch. 29)
 * ========================================================================== */

typedef struct {
    __IO uint32_t ADCR;                 /* 0x00: A/D Control Register */
    __IO uint32_t ADGDR;                /* 0x04: A/D Global Data Register */
         uint32_t RESERVED0;
    __IO uint32_t ADINTEN;              /* 0x0C */
    __I  uint32_t ADDR0;                /* 0x10 */
    __I  uint32_t ADDR1;                /* 0x14 */
    __I  uint32_t ADDR2;                /* 0x18 */
    __I  uint32_t ADDR3;                /* 0x1C */
    __I  uint32_t ADDR4;                /* 0x20 */
    __I  uint32_t ADDR5;                /* 0x24 */
    __I  uint32_t ADDR6;                /* 0x28 */
    __I  uint32_t ADDR7;                /* 0x2C */
    __I  uint32_t ADSTAT;               /* 0x30 */
    __IO uint32_t ADTRM;                /* 0x34 */
} LPC_ADC_TypeDef;

#define LPC_ADC_BASE        (0x40034000UL)
#define LPC_ADC             ((LPC_ADC_TypeDef *)LPC_ADC_BASE)

/* ============================================================================
 * 6. SYSTEM CLOCK API
 * ========================================================================== */

extern uint32_t SystemCoreClock;

void SystemInit(void);
void SystemCoreClockUpdate(void);

#ifdef __cplusplus
}
#endif

#endif /* GCC_LPC17XX_H */
