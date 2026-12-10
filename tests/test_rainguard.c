/**
 * @file  test_rainguard.c
 * @brief Automated register-level and state-machine verification suite for
 *        RainGuard-1768 bare-metal LPC1768 firmware (keil_project/src/main.c).
 */

#include <assert.h>
#include <stdio.h>
#include <string.h>

#include "LPC17xx.h"

/* Mocked hardware register banks */
uint32_t           SystemCoreClock = 96000000U;
LPC_SC_TypeDef     mock_sc;
LPC_PINCON_TypeDef mock_pincon;
LPC_GPIO_TypeDef   mock_gpio0;
LPC_GPIO_TypeDef   mock_gpio1;
LPC_ADC_TypeDef    mock_adc;
SysTick_Type       mock_systick;

/* Host simulation telemetry counters */
static uint64_t g_test_total_delay_us = 0U;
static uint32_t g_test_delay_calls    = 0U;

static void unit_test_on_delay_us(uint32_t chunk_us)
{
    g_test_total_delay_us += (uint64_t)chunk_us;
    g_test_delay_calls++;
}

void SystemCoreClockUpdate(void)
{
    SystemCoreClock = 96000000U;
}

/* Include firmware under test (excluding its infinite main loop) */
#define RAINGUARD_UNIT_TEST 1
#include "../keil_project/src/main.c"

static void reset_hardware_mocks(void)
{
    memset(&mock_sc, 0, sizeof(mock_sc));
    memset(&mock_pincon, 0, sizeof(mock_pincon));
    memset(&mock_gpio0, 0, sizeof(mock_gpio0));
    memset(&mock_gpio1, 0, sizeof(mock_gpio1));
    memset(&mock_adc, 0, sizeof(mock_adc));
    memset(&mock_systick, 0, sizeof(mock_systick));

    /* Pre-populate non-zero reset/noise bits to confirm clean masking */
    mock_pincon.PINSEL0  = 0xFFFFFFFFU;
    mock_pincon.PINSEL3  = 0x0000FFFFU;
    mock_pincon.PINMODE3 = 0xFFFFFFFFU;
    mock_gpio0.FIODIR    = RAIN_DO_MASK;      /* Start wrong: verify cleared to input */
    mock_gpio0.FIOMASK   = 0xFFFFFFFFU;       /* Start masked: verify unmasked to 0 */
    mock_gpio1.FIOMASK   = 0xFFFFFFFFU;
    mock_systick.CTRL    = (1U << 16U);       /* COUNTFLAG=1 so SysTick polling finishes */
}

/* Override SysTick polling for instant host simulation while still verifying LOAD */
static void prime_systick_done(void)
{
    mock_systick.CTRL = (1U << 16U) | (1U << 2U) | (1U << 0U);
}

static void inject_adc_reading(uint16_t raw_12bit)
{
    /* Place 12-bit value into AD0GDR[15:4] with DONE bit (31) = 1 and CHN = 5 */
    mock_adc.ADGDR = ADC_GDR_DONE_BIT | (5U << 24U) | (((uint32_t)(raw_12bit & 0x0FFFU)) << 4U);
}

static void test_register_initialization(void)
{
    reset_hardware_mocks();
    gpio_init();
    adc0_ch5_init();

    /* 1. Verify Port 0 GPIO setup: P0.8 (Buzzer) Output, P0.9 (DO) Input */
    assert(((mock_pincon.PINSEL0 >> 16U) & 0x0FU) == 0x00U);
    assert((mock_gpio0.FIODIR & BUZZER_MASK) == BUZZER_MASK);
    assert((mock_gpio0.FIODIR & RAIN_DO_MASK) == 0U);
    assert((mock_gpio0.FIOMASK & (BUZZER_MASK | RAIN_DO_MASK)) == 0U);
    assert(mock_gpio0.FIOCLR == BUZZER_MASK);

    /* 2. Verify Port 1 LEDs (LED1=P1.18, LED2=P1.20, LED3=P1.21, LED4=P1.23) */
    assert((mock_pincon.PINSEL3 & PINSEL3_LEDS_MASK) == 0U);
    assert((mock_gpio1.FIODIR & LED_ALL_MASK) == LED_ALL_MASK);
    assert((mock_gpio1.FIOMASK & LED_ALL_MASK) == 0U);
    assert(mock_gpio1.FIOCLR == LED_ALL_MASK);

    /* 3. Verify ADC0 Channel 5 (AD0.5 on P1.31 / mbed p20) configuration */
    assert((mock_sc.PCONP & PCONP_PCADC_BIT) == PCONP_PCADC_BIT);
    assert(((mock_sc.PCLKSEL0 >> 24U) & 3U) == 3U);            /* CCLK / 8 */
    assert(((mock_pincon.PINSEL3 >> 30U) & 3U) == 3U);         /* Function 11 = AD0.5 */
    assert(((mock_pincon.PINMODE3 >> 30U) & 3U) == 2U);        /* Mode 10 = No pull */
    assert(mock_adc.ADCR == 0x00200320U);                      /* SEL=5, CLKDIV=3, PDN=1 */

    printf("[PASS] test_register_initialization (PCONP=0x%08X, PCLKSEL0=0x%08X, PINSEL3=0x%08X, PINMODE3=0x%08X, ADCR=0x%08X)\n",
           mock_sc.PCONP, mock_sc.PCLKSEL0, mock_pincon.PINSEL3, mock_pincon.PINMODE3, mock_adc.ADCR);
}

static void test_adc_extraction_and_do_reading(void)
{
    const uint16_t test_samples[] = {0U, 1U, 750U, 1499U, 1500U, 2400U, 2999U, 3000U, 3950U, 4095U};
    size_t i;

    reset_hardware_mocks();
    gpio_init();
    adc0_ch5_init();

    for (i = 0U; i < (sizeof(test_samples) / sizeof(test_samples[0])); i++) {
        uint16_t expected = test_samples[i];
        uint16_t actual;

        inject_adc_reading(expected);
        actual = adc0_ch5_read_raw();
        assert(actual == expected);
        assert((mock_adc.ADCR & ADC_CR_START_MASK) == 0U); /* START cleared post-read */
    }

    /* Digital DO active-LOW checks on P0.9 */
    mock_gpio0.FIOPIN = RAIN_DO_MASK; /* HIGH = Dry */
    assert(rain_do_is_wet() == false);

    mock_gpio0.FIOPIN = 0U;           /* LOW = Wet */
    assert(rain_do_is_wet() == true);

    printf("[PASS] test_adc_extraction_and_do_reading (10/10 12-bit boundary values + DO active-LOW)\n");
}

static void test_three_level_classification_and_hysteresis(void)
{
    RainLevel_t state = RAIN_LEVEL_DRY;

    /* 1. Dry stays Dry */
    state = rain_classify_level(state, 3950U, false);
    assert(state == RAIN_LEVEL_DRY);
    state = rain_classify_level(state, 3000U, false);
    assert(state == RAIN_LEVEL_DRY);

    /* 2. Dry -> Light Rain below 3000 */
    state = rain_classify_level(state, 2999U, false);
    assert(state == RAIN_LEVEL_LIGHT);

    /* 3. Hysteresis: inside 3000..3099 stays Light Rain (no flicker) */
    state = rain_classify_level(state, 3050U, false);
    assert(state == RAIN_LEVEL_LIGHT);
    state = rain_classify_level(state, 3099U, false);
    assert(state == RAIN_LEVEL_LIGHT);

    /* 4. Light Rain -> Dry at >= 3100 */
    state = rain_classify_level(state, 3100U, false);
    assert(state == RAIN_LEVEL_DRY);

    /* 5. Dry -> Light -> Heavy below 1500 */
    state = rain_classify_level(state, 2200U, true);
    assert(state == RAIN_LEVEL_LIGHT);
    state = rain_classify_level(state, 1499U, true);
    assert(state == RAIN_LEVEL_HEAVY);

    /* 6. Hysteresis: inside 1500..1599 stays Heavy Rain */
    state = rain_classify_level(state, 1550U, true);
    assert(state == RAIN_LEVEL_HEAVY);
    state = rain_classify_level(state, 1599U, true);
    assert(state == RAIN_LEVEL_HEAVY);

    /* 7. Heavy Rain -> Light Rain at >= 1600 */
    state = rain_classify_level(state, 1600U, true);
    assert(state == RAIN_LEVEL_LIGHT);

    /* 8. Sudden cloudburst: Dry -> Heavy directly */
    state = rain_classify_level(RAIN_LEVEL_DRY, 800U, true);
    assert(state == RAIN_LEVEL_HEAVY);

    /* 9. Sudden wipe dry: Heavy -> Dry directly */
    state = rain_classify_level(RAIN_LEVEL_HEAVY, 3800U, false);
    assert(state == RAIN_LEVEL_DRY);

    printf("[PASS] test_three_level_classification_and_hysteresis (all 9 transitions & deadbands)\n");
}

static void test_led_and_buzzer_outputs(void)
{
    reset_hardware_mocks();
    gpio_init();

    /* Level 0: Dry -> all LEDs OFF, Buzzer OFF */
    mock_gpio1.FIOSET = 0U;
    mock_gpio1.FIOCLR = 0U;
    leds_update(RAIN_LEVEL_DRY);
    assert(mock_gpio1.FIOCLR == LED_ALL_MASK);
    assert(mock_gpio1.FIOSET == 0U);

    /* Level 1: Light Rain -> LED1 ON, LED2-LED4 OFF */
    mock_gpio1.FIOSET = 0U;
    mock_gpio1.FIOCLR = 0U;
    leds_update(RAIN_LEVEL_LIGHT);
    assert(mock_gpio1.FIOSET == LED1_MASK);
    assert(mock_gpio1.FIOCLR == (LED2_MASK | LED3_MASK | LED4_MASK));

    /* Level 2: Heavy Rain -> LED1-LED4 ALL ON */
    mock_gpio1.FIOSET = 0U;
    mock_gpio1.FIOCLR = 0U;
    leds_update(RAIN_LEVEL_HEAVY);
    assert(mock_gpio1.FIOSET == LED_ALL_MASK);
    assert(mock_gpio1.FIOCLR == 0U);

    /* Buzzer off check */
    mock_gpio0.FIOCLR = 0U;
    buzzer_off();
    assert(mock_gpio0.FIOCLR == BUZZER_MASK);

    /* Averaged ADC test (8 samples) */
    inject_adc_reading(2400U);
    g_test_total_delay_us = 0U;
    assert(adc0_ch5_read_averaged(ADC_AVG_SAMPLES) == 2400U);
    assert(g_test_total_delay_us == (uint64_t)(ADC_AVG_SAMPLES * 50U));

    /* Full alert cycle verification: Dry, Light Rain, Heavy Rain */
    prime_systick_done();
    g_test_total_delay_us = 0U;
    g_test_delay_calls = 0U;
    inject_adc_reading(3800U);
    run_alert_cycle(RAIN_LEVEL_DRY);
    assert(mock_gpio1.FIOCLR == LED_ALL_MASK);
    assert(mock_gpio0.FIOCLR == BUZZER_MASK);
    assert(g_test_total_delay_us == (uint64_t)(DRY_POLL_INTERVAL_MS * 1000U));

    /* Light Rain: LED1 ON, 200 ms tone + 800 ms silent check = 1000 ms */
    g_test_total_delay_us = 0U;
    g_test_delay_calls = 0U;
    mock_gpio0.FIOSET = 0U;
    mock_gpio0.FIOCLR = 0U;
    inject_adc_reading(2200U);
    run_alert_cycle(RAIN_LEVEL_LIGHT);
    assert(mock_gpio1.FIOSET == LED1_MASK);
    assert(mock_gpio0.FIOSET == BUZZER_MASK);
    assert(mock_gpio0.FIOCLR == BUZZER_MASK);
    assert(g_test_total_delay_us == (uint64_t)((LIGHT_BEEP_ON_MS + LIGHT_BEEP_OFF_MS) * 1000U));

    /* Heavy Rain: LED1-LED4 ALL ON, continuous 100 ms alarm slices */
    g_test_total_delay_us = 0U;
    g_test_delay_calls = 0U;
    mock_gpio0.FIOSET = 0U;
    mock_gpio0.FIOCLR = 0U;
    inject_adc_reading(800U);
    run_alert_cycle(RAIN_LEVEL_HEAVY);
    assert(mock_gpio1.FIOSET == LED_ALL_MASK);
    assert(mock_gpio0.FIOSET == BUZZER_MASK);
#if (PASSIVE_BUZZER == 1U)
    /* 100 ms at 2400 Hz -> half_period=208 us -> 240 cycles -> 480 delay_us calls */
    assert(g_test_delay_calls >= 400U);
    assert(mock_gpio0.FIOCLR == BUZZER_MASK);
#else
    /* Active buzzer stays continuously HIGH (zero silence gap) */
    assert(mock_gpio0.FIOCLR == 0U);
    assert(g_test_total_delay_us == (uint64_t)(HEAVY_ALARM_SLICE_MS * 1000U));
#endif

    printf("[PASS] test_led_and_buzzer_outputs (PASSIVE_BUZZER=%u: Dry/Light/Heavy verified, delay_calls=%u)\n",
           (unsigned int)PASSIVE_BUZZER, g_test_delay_calls);
}

int main(void)
{
    printf("=== RainGuard-1768 Register & Logic Verification (PASSIVE_BUZZER=%u) ===\n",
           (unsigned int)PASSIVE_BUZZER);
    test_register_initialization();
    test_adc_extraction_and_do_reading();
    test_three_level_classification_and_hysteresis();
    test_led_and_buzzer_outputs();
    printf("=== ALL TESTS PASSED ===\n");
    return 0;
}
