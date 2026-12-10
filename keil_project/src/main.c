/**
 * @file    main.c
 * @brief   RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and
 *          Multi-Stage Early Warning System (Bare-Metal C for mbed NXP LPC1768).
 *
 * @course  BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)
 * @school  Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK),
 *          Universiti Teknikal Malaysia Melaka (UTeM)
 * @mcu     NXP LPC1768 (ARM Cortex-M3, 3.3V logic)
 * @ide     Keil uVision5 + Arm Compiler for Embedded 6 (armclang, C11)
 *
 * Hardware Connections (3.3V Safe):
 *   - MH-RD LM393 VCC -> mbed VOUT (Pin 40, +3.3V regulated; NEVER use 5V VU)
 *   - MH-RD LM393 GND -> mbed GND  (Pin 1)
 *   - MH-RD LM393 AO  -> mbed p20  (P1.31 / AD0.5, 12-bit Analog Input)
 *   - MH-RD LM393 DO  -> mbed p5   (P0.9,  Digital Input, Active-LOW)
 *   - Buzzer '+'      -> mbed p6   (P0.8,  Digital Output, Active-HIGH)
 *   - Buzzer '-'      -> mbed GND  (Pin 1)
 *   - Onboard LEDs    -> LED1 (P1.18), LED2 (P1.20), LED3 (P1.21), LED4 (P1.23)
 *
 * Flashing to mbed LPC1768:
 *   Configure Keil uVision5 Options for Target -> User -> After Build:
 *     fromelf --bin --output=@L.bin !L
 *   Copy the generated .bin file onto the MBED USB mass-storage drive and
 *   press the onboard RESET button.
 */

#include "LPC17xx.h"
#include "rain_config.h"

#include <stdbool.h>
#include <stdint.h>

/* ============================================================================
 * GLOBAL DIAGNOSTIC VARIABLES (Inspectable in Keil uVision5 Watch Window)
 * ========================================================================== */

volatile uint16_t    g_adc_raw     = 4095U;          /* Latest single 12-bit sample */
volatile uint16_t    g_adc_avg     = 4095U;          /* 8-sample averaged ADC value */
volatile uint8_t     g_rain_do_wet = 0U;             /* 1 = LM393 DO LOW (wet), 0 = dry */
volatile RainLevel_t g_rain_level  = RAIN_LEVEL_DRY; /* Active rainfall alert level */

/* ============================================================================
 * FUNCTION PROTOTYPES (Strict C11 / Arm Compiler 6 -Wstrict-prototypes clean)
 * ========================================================================== */

static uint32_t    get_core_clock_hz(void);
static void        delay_us(uint32_t us);
static void        delay_ms(uint32_t ms);

static void        gpio_init(void);
static void        adc0_ch5_init(void);
static uint16_t    adc0_ch5_read_raw(void);
static uint16_t    adc0_ch5_read_averaged(uint8_t samples);
static bool        rain_do_is_wet(void);

static RainLevel_t rain_classify_level(RainLevel_t current_level,
                                       uint16_t adc_value,
                                       bool do_wet);
static void        leds_update(RainLevel_t level);
static void        buzzer_off(void);
static void        buzzer_sound_ms(uint32_t duration_ms, uint32_t freq_hz);
static void        run_alert_cycle(RainLevel_t level);

/* ============================================================================
 * TIMING UTILITIES (ARM Cortex-M3 SysTick Hardware Polling)
 *
 * Using SysTick instead of empty software for-loops ensures exact delays that
 * Arm Compiler 6 (-O1/-O2/-Os) can never optimize away.
 * ========================================================================== */

static uint32_t get_core_clock_hz(void)
{
    uint32_t clk = SystemCoreClock;
    if (clk < 1000000U) {
        clk = 100000000U; /* Fallback to nominal 100 MHz LPC1768 clock */
    }
    return clk;
}

static void delay_us(uint32_t us)
{
    uint32_t ticks_per_us;
    uint32_t max_chunk_us;

    if (us == 0U) {
        return;
    }

    ticks_per_us = get_core_clock_hz() / 1000000U;
    if (ticks_per_us == 0U) {
        ticks_per_us = 1U;
    }

    /* SysTick->LOAD is 24-bit (max 0x00FFFFFF); chunk large delays safely */
    max_chunk_us = 0x00FFFFFFU / ticks_per_us;

    while (us > 0U) {
        uint32_t chunk = (us > max_chunk_us) ? max_chunk_us : us;
        uint32_t reload = (chunk * ticks_per_us);

        if (reload > 0U) {
            reload -= 1U;
        }

        SysTick->CTRL = 0U;
        SysTick->LOAD = reload;
        SysTick->VAL  = 0U;
        SysTick->CTRL = (1U << 2U) | (1U << 0U); /* CLKSOURCE = CCLK, ENABLE = 1 */

#ifdef RAINGUARD_UNIT_TEST
        /* In host unit tests, simulate immediate hardware timer completion */
        SysTick->CTRL |= (1U << 16U);
        unit_test_on_delay_us(chunk);
#endif

        while ((SysTick->CTRL & (1U << 16U)) == 0U) {
            /* Poll COUNTFLAG until SysTick counts down to zero */
        }

        SysTick->CTRL = 0U;
        us -= chunk;
    }
}

static void delay_ms(uint32_t ms)
{
    while (ms > 0U) {
        delay_us(1000U);
        ms--;
    }
}

/* ============================================================================
 * GPIO INITIALIZATION (UM10360 Chapter 8 & Chapter 9)
 * ========================================================================== */

static void gpio_init(void)
{
    /* 1. Select GPIO function (0b00) for P0.8 (Buzzer) and P0.9 (MH-RD DO)
     *    PINSEL0[17:16] = 00 (P0.8), PINSEL0[19:18] = 00 (P0.9). */
    LPC_PINCON->PINSEL0 &= ~(PINSEL0_P0_8_MASK | PINSEL0_P0_9_MASK);

    /* 2. Configure Port 0 pin directions:
     *    - P0.8 (mbed p6, Buzzer)   -> Output (bit 8 = 1)
     *    - P0.9 (mbed p5, MH-RD DO) -> Input  (bit 9 = 0) */
    LPC_GPIO0->FIODIR |= BUZZER_MASK;
    LPC_GPIO0->FIODIR &= ~RAIN_DO_MASK;

    /* 3. Enable fast read/write access on P0.8 and P0.9 by clearing mask bits
     *    (FIOMASK bit = 0 enables access to the physical pin). */
    LPC_GPIO0->FIOMASK &= ~(BUZZER_MASK | RAIN_DO_MASK);

    /* 4. Ensure Buzzer starts safely OFF (LOW). */
    LPC_GPIO0->FIOCLR = BUZZER_MASK;

    /* 5. Select GPIO function (0b00) for onboard LEDs:
     *    LED1=P1.18 [5:4], LED2=P1.20 [9:8], LED3=P1.21 [11:10], LED4=P1.23 [15:14]. */
    LPC_PINCON->PINSEL3 &= ~PINSEL3_LEDS_MASK;

    /* 6. Configure LED1-LED4 as Output (FIO1DIR bits 18, 20, 21, 23 = 1). */
    LPC_GPIO1->FIODIR |= LED_ALL_MASK;

    /* 7. Clear mask bits for LED1-LED4 so FIOSET/FIOCLR can drive them. */
    LPC_GPIO1->FIOMASK &= ~LED_ALL_MASK;

    /* 8. Start with all onboard alert LEDs OFF. */
    LPC_GPIO1->FIOCLR = LED_ALL_MASK;
}

/* ============================================================================
 * 12-BIT ADC INITIALIZATION & READING (UM10360 Chapter 29: AD0.5 on P1.31/p20)
 * ========================================================================== */

static void adc0_ch5_init(void)
{
    /* Step 1: Enable power to the 12-bit ADC peripheral by setting PCADC (bit 12)
     *         in PCONP (0x400F C0C4) BEFORE accessing any ADC register. */
    LPC_SC->PCONP |= PCONP_PCADC_BIT;

    /* Step 2: Select peripheral clock PCLK_ADC = CCLK / 8 via PCLKSEL0[25:24] = 11
     *         (12.5 MHz at 100 MHz CCLK, or 12.0 MHz at 96 MHz mbed CCLK). */
    LPC_SC->PCLKSEL0 = (LPC_SC->PCLKSEL0 & ~PCLKSEL0_ADC_MASK) | PCLKSEL0_ADC_DIV8;

    /* Step 3: Route mbed p20 (P1.31) to analog input AD0.5:
     *         PINSEL3[31:30] = 11 (Function 3: AD0.5). */
    LPC_PINCON->PINSEL3 = (LPC_PINCON->PINSEL3 & ~PINSEL3_AD0_5_MASK) | PINSEL3_AD0_5_FUNC;

    /* Step 4: Disable internal pull-up and pull-down resistors on P1.31 per
     *         UM10360 Section 29.6.3 so the high-impedance sensor is not loaded:
     *         PINMODE3[31:30] = 10 (neither pull-up nor pull-down). */
    LPC_PINCON->PINMODE3 = (LPC_PINCON->PINMODE3 & ~PINMODE3_AD0_5_MASK) | PINMODE3_AD0_5_NEITHER;

    /* Step 5: Configure AD0CR (LPC_ADC->ADCR, 0x4003 4000):
     *         - SEL[7:0]    = 0x20 (bit 5 = 1 -> AD0.5)
     *         - CLKDIV[15:8]= 3    (divide PCLK_ADC by 4 -> ~3.0-3.125 MHz <= 13 MHz max)
     *         - BURST[16]   = 0    (software-controlled single conversion)
     *         - PDN[21]     = 1    (ADC operational)
     *         - START[26:24]= 000  (idle until adc0_ch5_read_raw starts conversion) */
    LPC_ADC->ADCR = ADC_CR_SEL_CH5 | ADC_CR_CLKDIV_VAL | ADC_CR_PDN_BIT;
}

static uint16_t adc0_ch5_read_raw(void)
{
    uint32_t gdr = 0U;
    uint32_t timeout = ADC_POLL_TIMEOUT;

    /* Clear START[26:24], then write START = 001 to start conversion immediately */
    LPC_ADC->ADCR = (LPC_ADC->ADCR & ~ADC_CR_START_MASK) | ADC_CR_START_NOW;

    /* Poll AD0GDR (LPC_ADC->ADGDR) in a single atomic read per iteration because
     * reading AD0GDR clears the DONE bit (bit 31) per UM10360 Table 533. */
    do {
        gdr = LPC_ADC->ADGDR;
        timeout--;
    } while (((gdr & ADC_GDR_DONE_BIT) == 0U) && (timeout > 0U));

    /* Return START[26:24] to 000 (no start) after conversion finishes */
    LPC_ADC->ADCR &= ~ADC_CR_START_MASK;

    /* Extract 12-bit RESULT field from bits [15:4] -> range 0..4095 */
    return (uint16_t)((gdr >> ADC_GDR_RESULT_SHIFT) & ADC_GDR_RESULT_MASK);
}

static uint16_t adc0_ch5_read_averaged(uint8_t samples)
{
    uint32_t sum = 0U;
    uint8_t  i;

    if (samples == 0U) {
        samples = 1U;
    }

    for (i = 0U; i < samples; i++) {
        uint16_t sample = adc0_ch5_read_raw();
        g_adc_raw = sample;
        sum += (uint32_t)sample;
        delay_us(50U);
    }

    return (uint16_t)(sum / (uint32_t)samples);
}

static bool rain_do_is_wet(void)
{
    /* LM393 DO is Active-LOW: logic 0 = wet, logic 1 = dry */
    return ((LPC_GPIO0->FIOPIN & RAIN_DO_MASK) == 0U);
}

/* ============================================================================
 * 3-LEVEL RAINFALL CLASSIFICATION WITH HYSTERESIS
 * ========================================================================== */

static RainLevel_t rain_classify_level(RainLevel_t current_level,
                                       uint16_t adc_value,
                                       bool do_wet)
{
    RainLevel_t next_level = current_level;

    switch (current_level) {
        case RAIN_LEVEL_DRY:
            if (adc_value < THRESHOLD_HEAVY_ENTER) {
                next_level = RAIN_LEVEL_HEAVY;
            } else if (adc_value < THRESHOLD_LIGHT_ENTER) {
                next_level = RAIN_LEVEL_LIGHT;
            } else if ((ENABLE_DO_FAILSAFE != 0U) && do_wet) {
                next_level = RAIN_LEVEL_LIGHT;
            } else {
                next_level = RAIN_LEVEL_DRY;
            }
            break;

        case RAIN_LEVEL_LIGHT:
            if (adc_value < THRESHOLD_HEAVY_ENTER) {
                next_level = RAIN_LEVEL_HEAVY;
            } else if ((adc_value >= THRESHOLD_LIGHT_EXIT) &&
                       ((ENABLE_DO_FAILSAFE == 0U) || (!do_wet))) {
                next_level = RAIN_LEVEL_DRY;
            } else {
                next_level = RAIN_LEVEL_LIGHT;
            }
            break;

        case RAIN_LEVEL_HEAVY:
            if (adc_value >= THRESHOLD_LIGHT_EXIT) {
                next_level = ((ENABLE_DO_FAILSAFE != 0U) && do_wet)
                                 ? RAIN_LEVEL_LIGHT
                                 : RAIN_LEVEL_DRY;
            } else if (adc_value >= THRESHOLD_HEAVY_EXIT) {
                next_level = RAIN_LEVEL_LIGHT;
            } else {
                next_level = RAIN_LEVEL_HEAVY;
            }
            break;

        default:
            next_level = RAIN_LEVEL_DRY;
            break;
    }

    return next_level;
}

/* ============================================================================
 * OUTPUT ACTUATORS: ONBOARD LED1-LED4 & ACTIVE/PASSIVE BUZZER (P0.8 / p6)
 * ========================================================================== */

static void leds_update(RainLevel_t level)
{
    switch (level) {
        case RAIN_LEVEL_DRY:
            /* Dry: all 4 onboard LEDs OFF */
            LPC_GPIO1->FIOCLR = LED_ALL_MASK;
            break;

        case RAIN_LEVEL_LIGHT:
            /* Light Rain: LED1 (P1.18) ON, LED2-LED4 OFF */
            LPC_GPIO1->FIOCLR = (LED2_MASK | LED3_MASK | LED4_MASK);
            LPC_GPIO1->FIOSET = LED1_MASK;
            break;

        case RAIN_LEVEL_HEAVY:
            /* Heavy Rain: LED1-LED4 ALL ON */
            LPC_GPIO1->FIOSET = LED_ALL_MASK;
            break;

        default:
            LPC_GPIO1->FIOCLR = LED_ALL_MASK;
            break;
    }
}

static void buzzer_off(void)
{
    LPC_GPIO0->FIOCLR = BUZZER_MASK;
}

static void buzzer_sound_ms(uint32_t duration_ms, uint32_t freq_hz)
{
#if (PASSIVE_BUZZER == 1U)
    /* Passive buzzer: generate 50% duty-cycle square wave at freq_hz */
    uint32_t half_period_us;
    uint32_t total_cycles;
    uint32_t i;

    if ((duration_ms == 0U) || (freq_hz == 0U)) {
        buzzer_off();
        return;
    }

    half_period_us = 500000U / freq_hz;
    if (half_period_us == 0U) {
        half_period_us = 1U;
    }

    total_cycles = (duration_ms * 1000U) / (half_period_us * 2U);

    for (i = 0U; i < total_cycles; i++) {
        LPC_GPIO0->FIOSET = BUZZER_MASK;
        delay_us(half_period_us);
        LPC_GPIO0->FIOCLR = BUZZER_MASK;
        delay_us(half_period_us);
    }
#else
    /* Active buzzer: steady logic HIGH (3.3V) energizes internal oscillator */
    (void)freq_hz;
    if (duration_ms == 0U) {
        buzzer_off();
        return;
    }

    LPC_GPIO0->FIOSET = BUZZER_MASK;
    delay_ms(duration_ms);
#endif
}

static void run_alert_cycle(RainLevel_t level)
{
    static uint8_t s_heavy_tone_toggle = 0U;

    leds_update(level);

    switch (level) {
        case RAIN_LEVEL_DRY:
            buzzer_off();
            delay_ms(DRY_POLL_INTERVAL_MS);
            break;

        case RAIN_LEVEL_LIGHT:
            /* Slow intermittent warning beep: 200 ms ON, 800 ms OFF.
             * Silent gap is split into 100 ms checks so a sudden surge to
             * Heavy Rain escalates immediately without waiting a full second. */
            buzzer_sound_ms(LIGHT_BEEP_ON_MS, LIGHT_BEEP_FREQ_HZ);
            buzzer_off();
            {
                uint32_t elapsed = 0U;
                while (elapsed < LIGHT_BEEP_OFF_MS) {
                    delay_ms(100U);
                    elapsed += 100U;

                    /* Quick sensor re-check for immediate Heavy Rain escalation */
                    if (adc0_ch5_read_raw() < THRESHOLD_HEAVY_ENTER) {
                        break;
                    }
                }
            }
            break;

        case RAIN_LEVEL_HEAVY:
            /* Fast continuous critical alarm:
             * - Active buzzer : continuous HIGH across slices (zero silence gap)
             * - Passive buzzer: rapid alternating 2400 Hz / 3200 Hz siren */
            if (s_heavy_tone_toggle == 0U) {
                buzzer_sound_ms(HEAVY_ALARM_SLICE_MS, HEAVY_SIREN_FREQ_LOW_HZ);
                s_heavy_tone_toggle = 1U;
            } else {
                buzzer_sound_ms(HEAVY_ALARM_SLICE_MS, HEAVY_SIREN_FREQ_HIGH_HZ);
                s_heavy_tone_toggle = 0U;
            }
            break;

        default:
            buzzer_off();
            delay_ms(DRY_POLL_INTERVAL_MS);
            break;
    }
}

/* ============================================================================
 * MAIN APPLICATION ENTRY POINT
 * ========================================================================== */

#ifndef RAINGUARD_UNIT_TEST
int main(void)
{
    /* Synchronize SystemCoreClock with the active PLL/oscillator setup */
    SystemCoreClockUpdate();

    /* Initialize GPIO (LED1-LED4, Buzzer, MH-RD DO) and 12-bit ADC0 Channel 5 */
    gpio_init();
    adc0_ch5_init();

    /* Brief power-on self-test (POST): sweep LED1-LED4 ON for 250 ms, then OFF */
    LPC_GPIO1->FIOSET = LED_ALL_MASK;
    delay_ms(250U);
    LPC_GPIO1->FIOCLR = LED_ALL_MASK;

    /* Continuous real-time rainfall intensity monitoring loop */
    for (;;) {
        bool do_wet = rain_do_is_wet();
        uint16_t adc_avg = adc0_ch5_read_averaged(ADC_AVG_SAMPLES);

        g_rain_do_wet = do_wet ? 1U : 0U;
        g_adc_avg     = adc_avg;
        g_rain_level  = rain_classify_level(g_rain_level, adc_avg, do_wet);

        run_alert_cycle(g_rain_level);
    }
}
#endif /* RAINGUARD_UNIT_TEST */
