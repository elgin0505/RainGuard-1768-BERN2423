/**
 * @file    startup_LPC17xx.c
 * @brief   ARM Cortex-M3 startup code and vector table for NXP LPC1768.
 */

#include <stdint.h>

extern void     _estack(void);
extern uint32_t _sidata;
extern uint32_t _sdata;
extern uint32_t _edata;
extern uint32_t _sbss;
extern uint32_t _ebss;

extern void SystemInit(void);
extern int  main(void);

void Reset_Handler(void);
void Default_Handler(void);

void NMI_Handler(void)        __attribute__((weak, alias("Default_Handler")));
void HardFault_Handler(void)  __attribute__((weak, alias("Default_Handler")));
void MemManage_Handler(void)  __attribute__((weak, alias("Default_Handler")));
void BusFault_Handler(void)   __attribute__((weak, alias("Default_Handler")));
void UsageFault_Handler(void) __attribute__((weak, alias("Default_Handler")));
void SVC_Handler(void)        __attribute__((weak, alias("Default_Handler")));
void DebugMon_Handler(void)   __attribute__((weak, alias("Default_Handler")));
void PendSV_Handler(void)     __attribute__((weak, alias("Default_Handler")));
void SysTick_Handler(void)    __attribute__((weak, alias("Default_Handler")));

typedef void (*irq_handler_t)(void);

__attribute__((section(".isr_vector"), used))
const irq_handler_t g_pfnVectors[] = {
    _estack,                    /* 0: Initial Stack Pointer */
    Reset_Handler,              /* 1: Reset */
    NMI_Handler,                /* 2: NMI */
    HardFault_Handler,          /* 3: Hard Fault */
    MemManage_Handler,          /* 4: MPU Fault */
    BusFault_Handler,           /* 5: Bus Fault */
    UsageFault_Handler,         /* 6: Usage Fault */
    0,                          /* 7: Reserved (Boot ROM checksum patched in .bin) */
    0,                          /* 8: Reserved */
    0,                          /* 9: Reserved */
    0,                          /* 10: Reserved */
    SVC_Handler,                /* 11: SVCall */
    DebugMon_Handler,           /* 12: Debug Monitor */
    0,                          /* 13: Reserved */
    PendSV_Handler,             /* 14: PendSV */
    SysTick_Handler,            /* 15: SysTick */
    /* LPC17xx External Interrupts (IRQ 0..34) */
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler, Default_Handler,
    Default_Handler, Default_Handler, Default_Handler
};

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
        __asm volatile ("wfi");
    }
}

void Default_Handler(void)
{
    for (;;) {
        __asm volatile ("nop");
    }
}
