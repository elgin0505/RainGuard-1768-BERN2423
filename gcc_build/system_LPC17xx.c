/**
 * @file    system_LPC17xx.c
 * @brief   Clock & Flash Accelerator initialization for mbed NXP LPC1768
 *          (12 MHz main crystal -> PLL0 = 288 MHz -> CCLK = 96 MHz).
 */

#include "LPC17xx.h"

#define XTAL_FREQ_HZ        (12000000UL)
#define IRC_FREQ_HZ         (4000000UL)

uint32_t SystemCoreClock = 96000000UL;

static void pll0_feed(void)
{
    LPC_SC->PLL0FEED = 0xAAU;
    LPC_SC->PLL0FEED = 0x55U;
}

void SystemInit(void)
{
    /* 1. Flash access time: 5 CPU clocks (safe up to 100 MHz, UM10360 Table 49) */
    LPC_SC->FLASHCFG = (LPC_SC->FLASHCFG & ~0x0000F000UL) | 0x00004000UL;

    /* 2. Enable Main Oscillator (12 MHz on mbed LPC1768) and wait until ready */
    LPC_SC->SCS = (1UL << 5U); /* OSCEN = 1, OSCRANGE = 0 (1-20 MHz) */
    while ((LPC_SC->SCS & (1UL << 6U)) == 0UL) {
        /* Wait for OSCSTAT */
    }

    /* 3. Disconnect & disable PLL0 before reconfiguring */
    LPC_SC->PLL0CON = 0x00U;
    pll0_feed();

    /* 4. Select Main Oscillator as PLL0 clock source */
    LPC_SC->CLKSRCSEL = 0x01U;

    /* 5. Configure PLL0: M = 12 (MSEL = 11), N = 1 (NSEL = 0)
     *    FCCO = (2 * 12 * 12 MHz) / 1 = 288 MHz (valid 275..550 MHz) */
    LPC_SC->PLL0CFG = 11UL;
    pll0_feed();

    /* 6. Enable PLL0 and wait for lock (PLOCK0 = bit 26) */
    LPC_SC->PLL0CON = 0x01U;
    pll0_feed();
    while ((LPC_SC->PLL0STAT & (1UL << 26U)) == 0UL) {
        /* Wait for PLL0 lock */
    }

    /* 7. Divide PLL0 by 3 (CCLKSEL = 2) -> CCLK = 288 MHz / 3 = 96 MHz */
    LPC_SC->CCLKCFG = 2UL;

    /* 8. Connect PLL0 as CPU clock source */
    LPC_SC->PLL0CON = 0x03U;
    pll0_feed();
    while ((LPC_SC->PLL0STAT & ((1UL << 25U) | (1UL << 24U))) != ((1UL << 25U) | (1UL << 24U))) {
        /* Wait for PLLC0_STAT & PLLE0_STAT */
    }

    SystemCoreClockUpdate();
}

void SystemCoreClockUpdate(void)
{
    uint32_t pll0_stat = LPC_SC->PLL0STAT;
    uint32_t cclk_div  = (LPC_SC->CCLKCFG & 0xFFUL) + 1UL;
    uint32_t src_clk;

    switch (LPC_SC->CLKSRCSEL & 0x03UL) {
        case 1UL:
            src_clk = XTAL_FREQ_HZ;
            break;
        case 2UL:
            src_clk = 32768UL;
            break;
        default:
            src_clk = IRC_FREQ_HZ;
            break;
    }

    /* If PLL0 is enabled and connected (bits 24 & 25) */
    if ((pll0_stat & ((1UL << 25U) | (1UL << 24U))) == ((1UL << 25U) | (1UL << 24U))) {
        uint32_t m = (pll0_stat & 0x7FFFUL) + 1UL;
        uint32_t n = ((pll0_stat >> 16U) & 0xFFUL) + 1UL;
        uint64_t fcco = (2ULL * (uint64_t)m * (uint64_t)src_clk) / (uint64_t)n;
        SystemCoreClock = (uint32_t)(fcco / (uint64_t)cclk_div);
    } else {
        SystemCoreClock = src_clk / cclk_div;
    }
}
