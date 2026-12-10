/**
 * @file  startup_lpc1768.c
 * @brief Minimal ARM Cortex-M3 Vector Table & Reset Handler for NXP LPC1768.
 */

#include "LPC17xx.h"

extern uint32_t _estack;
extern uint32_t _sidata;
extern uint32_t _sdata;
extern uint32_t _edata;
extern uint32_t _sbss;
extern uint32_t _ebss;

extern int main(void);

uint32_t SystemCoreClock = 96000000U;

void SystemInit(void)
{
    SystemCoreClock = 96000000U;
}

void SystemCoreClockUpdate(void)
{
    SystemCoreClock = 96000000U;
}

void Default_Handler(void)
{
    for (;;) {
    }
}

void Reset_Handler(void)
{
    uint32_t *src = &_sidata;
    uint32_t *dst = &_sdata;

    while (dst < &_edata) {
        *dst++ = *src++;
    }

    dst = &_sbss;
    while (dst < &_ebss) {
        *dst++ = 0U;
    }

    SystemInit();
    (void)main();

    for (;;) {
    }
}

__attribute__((section(".isr_vector"), used))
const uint32_t g_pfnVectors[16] = {
    (uint32_t)&_estack,         /* 0x00: Initial Main Stack Pointer (0x10008000) */
    (uint32_t)Reset_Handler,    /* 0x04: Reset Handler */
    (uint32_t)Default_Handler,  /* 0x08: NMI */
    (uint32_t)Default_Handler,  /* 0x0C: HardFault */
    (uint32_t)Default_Handler,  /* 0x10: MemManage */
    (uint32_t)Default_Handler,  /* 0x14: BusFault */
    (uint32_t)Default_Handler,  /* 0x18: UsageFault */
    0U,                         /* 0x1C: NXP Vector Checksum slot */
    0U, 0U, 0U,
    (uint32_t)Default_Handler,  /* 0x2C: SVCall */
    (uint32_t)Default_Handler,  /* 0x30: DebugMon */
    0U,
    (uint32_t)Default_Handler,  /* 0x38: PendSV */
    (uint32_t)Default_Handler   /* 0x3C: SysTick */
};
