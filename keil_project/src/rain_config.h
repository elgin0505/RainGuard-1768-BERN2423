/**
 * @file    rain_config.h
 * @brief   Hardware pin mappings, LPC1768 register masks, and rainfall
 *          classification thresholds for RainGuard-1768.
 *
 * @course  BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)
 * @board   mbed NXP LPC1768 (ARM Cortex-M3, 3.3V logic)
 * @sensor  MH-RD Raindrop Sensor Module (LM393 board powered from 3.3V VOUT)
 * @tool    Keil uVision5 / Arm Compiler for Embedded 6 (armclang)
 */

#ifndef RAIN_CONFIG_H
#define RAIN_CONFIG_H

#include <stdint.h>

/* ============================================================================
 * 1. BUILD-TIME HARDWARE OPTIONS
 * ========================================================================== */

/**
 * Buzzer Type Selection:
 *   0 = Active Buzzer  (internal oscillator; sounds on steady 3.3V DC HIGH)
 *   1 = Passive Buzzer (piezo/magnetic transducer; driven by 2-3 kHz square wave)
 *
 * Quick Hardware Test:
 *   Touch Buzzer '+' briefly to mbed VOUT (3.3V) and '-' to GND.
 *   - Continuous steady beep -> Active Buzzer  -> set PASSIVE_BUZZER to 0
 *   - Single soft click only -> Passive Buzzer -> set PASSIVE_BUZZER to 1
 */
#ifndef PASSIVE_BUZZER
#define PASSIVE_BUZZER              (0U)
#endif

/**
 * Optional LM393 Digital Output (DO on p5 / P0.9) Fail-Safe Cross-Check:
 *   0 = Read DO into g_rain_do_wet for Watch Window diagnostics only (recommended
 *       until the blue LM393 trimmer potentiometer is calibrated).
 *   1 = If ADC reads Dry but LM393 DO asserts LOW (wet), escalate to Light Rain.
 */
#ifndef ENABLE_DO_FAILSAFE
#define ENABLE_DO_FAILSAFE          (0U)
#endif

/* ============================================================================
 * 2. HARDWARE PIN & REGISTER BIT DEFINITIONS (NXP LPC1768 UM10360)
 * ========================================================================== */

/* --- Port 0 Pins (GPIO0 Base: 0x2009 C000, PINSEL0: 0x4002 C000) --- */
#define BUZZER_PIN_POS              (8U)                /* mbed p6  -> P0.8 (DO) */
#define BUZZER_MASK                 (1U << BUZZER_PIN_POS)     /* 0x00000100U */
#define PINSEL0_P0_8_MASK           (3U << 16U)         /* PINSEL0[17:16] = 00 GPIO */

#define RAIN_DO_PIN_POS             (9U)                /* mbed p5  -> P0.9 (DI, Active-LOW) */
#define RAIN_DO_MASK                (1U << RAIN_DO_PIN_POS)    /* 0x00000200U */
#define PINSEL0_P0_9_MASK           (3U << 18U)         /* PINSEL0[19:18] = 00 GPIO */

/* --- Port 1 Onboard LEDs (GPIO1 Base: 0x2009 C020, PINSEL3: 0x4002 C00C) --- */
#define LED1_PIN_POS                (18U)               /* mbed LED1 -> P1.18 */
#define LED2_PIN_POS                (20U)               /* mbed LED2 -> P1.20 */
#define LED3_PIN_POS                (21U)               /* mbed LED3 -> P1.21 */
#define LED4_PIN_POS                (23U)               /* mbed LED4 -> P1.23 */

#define LED1_MASK                   (1U << LED1_PIN_POS)       /* 0x00040000U */
#define LED2_MASK                   (1U << LED2_PIN_POS)       /* 0x00100000U */
#define LED3_MASK                   (1U << LED3_PIN_POS)       /* 0x00200000U */
#define LED4_MASK                   (1U << LED4_PIN_POS)       /* 0x00800000U */
#define LED_ALL_MASK                (LED1_MASK | LED2_MASK | LED3_MASK | LED4_MASK) /* 0x00B40000U */

#define PINSEL3_LEDS_MASK           ((3U << 4U) | (3U << 8U) | (3U << 10U) | (3U << 14U))

/* --- Port 1 Analog Input: mbed p20 -> P1.31 / AD0.5 --- */
#define PINSEL3_AD0_5_SHIFT         (30U)               /* PINSEL3[31:30] */
#define PINSEL3_AD0_5_MASK          (3U << PINSEL3_AD0_5_SHIFT)/* 0xC0000000U */
#define PINSEL3_AD0_5_FUNC          (3U << PINSEL3_AD0_5_SHIFT)/* 0b11 = AD0.5 */

#define PINMODE3_AD0_5_MASK         (3U << 30U)         /* PINMODE3[31:30] */
#define PINMODE3_AD0_5_NEITHER      (2U << 30U)         /* 0b10 = no pull-up/pull-down */

/* --- System Control & ADC0 Register Bitfields (UM10360 Ch. 4 & Ch. 29) --- */
#define PCONP_PCADC_BIT             (1U << 12U)         /* 0x00001000U: Power ADC0 */
#define PCLKSEL0_ADC_SHIFT          (24U)               /* PCLKSEL0[25:24] */
#define PCLKSEL0_ADC_MASK           (3U << PCLKSEL0_ADC_SHIFT) /* 0x03000000U */
#define PCLKSEL0_ADC_DIV8           (3U << PCLKSEL0_ADC_SHIFT) /* 0b11 = CCLK / 8 */

#define ADC_CR_SEL_CH5              (1U << 5U)          /* 0x00000020U: Select AD0.5 */
#define ADC_CR_CLKDIV_VAL           (3U << 8U)          /* Div by (3+1)=4 -> ~3.0-3.125 MHz */
#define ADC_CR_PDN_BIT              (1U << 21U)         /* 0x00200000U: ADC operational */
#define ADC_CR_START_MASK           (7U << 24U)         /* AD0CR[26:24] */
#define ADC_CR_START_NOW            (1U << 24U)         /* 0b001 = Start conversion now */

#define ADC_GDR_DONE_BIT            (1U << 31U)         /* 0x80000000U: Conversion done */
#define ADC_GDR_RESULT_SHIFT        (4U)                /* AD0GDR[15:4] -> 12-bit value */
#define ADC_GDR_RESULT_MASK         (0x0FFFU)           /* 12-bit mask (0..4095) */
#define ADC_POLL_TIMEOUT            (200000U)           /* Bounded wait guard */

/* ============================================================================
 * 3. RAINFALL CLASSIFICATION THRESHOLDS & FILTERING PARAMETERS
 *
 * MH-RD Analog Output (AO) Behavior (3.3V supply, 12-bit ADC: 0..4095):
 *   - Completely dry plate : high resistance -> AO ~ 3.0V - 3.3V (ADC ~ 3700 - 4095)
 *   - Light rain / drizzle : moderate water  -> AO ~ 1.2V - 2.4V (ADC ~ 1500 - 2999)
 *   - Heavy rain / downpour: heavy water film-> AO ~ 0.1V - 1.2V (ADC ~    0 - 1499)
 *
 * Hysteresis (+/- 100 ADC counts, ~80 mV) prevents chatter near thresholds.
 * ========================================================================== */

#define ADC_AVG_SAMPLES             (8U)                /* 8-sample moving average */

#define THRESHOLD_LIGHT_ENTER       (3000U)             /* Dry -> Light when ADC < 3000 (~2.42V) */
#define THRESHOLD_LIGHT_EXIT        (3100U)             /* Light -> Dry when ADC >= 3100 (~2.50V) */

#define THRESHOLD_HEAVY_ENTER       (1500U)             /* Light -> Heavy when ADC < 1500 (~1.21V) */
#define THRESHOLD_HEAVY_EXIT        (1600U)             /* Heavy -> Light when ADC >= 1600 (~1.29V) */

/* ============================================================================
 * 4. ALERT CADENCE & PASSIVE BUZZER ACOUSTIC PARAMETERS
 * ========================================================================== */

#define LIGHT_BEEP_ON_MS            (200U)              /* Slow warning beep ON duration */
#define LIGHT_BEEP_OFF_MS           (800U)              /* Slow warning beep OFF duration */
#define LIGHT_BEEP_FREQ_HZ          (2000U)             /* Passive buzzer warning pitch */

#define HEAVY_ALARM_SLICE_MS        (100U)              /* Fast continuous alarm update slice */
#define HEAVY_SIREN_FREQ_LOW_HZ     (2400U)             /* Passive buzzer siren tone 1 */
#define HEAVY_SIREN_FREQ_HIGH_HZ    (3200U)             /* Passive buzzer siren tone 2 */

#define DRY_POLL_INTERVAL_MS        (100U)              /* Sampling period when dry */

/* ============================================================================
 * 5. SYSTEM STATE ENUMERATION
 * ========================================================================== */

typedef enum {
    RAIN_LEVEL_DRY   = 0U,   /* No rain detected: LEDs OFF, Buzzer OFF */
    RAIN_LEVEL_LIGHT = 1U,   /* Light rain warning: LED1 ON, slow intermittent beep */
    RAIN_LEVEL_HEAVY = 2U    /* Heavy rain critical: LED1-LED4 ON, fast continuous alarm */
} RainLevel_t;

#endif /* RAIN_CONFIG_H */
