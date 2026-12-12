; =============================================================================
; File:    RainGuard1.s (adapted from rain_monitor_ref.s for Keil uVision5 Lab)
; Project: RainGuard-1768 (BERN 2423 Microprocessor Technology, Sem 1 2026/2027)
; Target:  mbed NXP LPC1768 (ARM Cortex-M3)
; Purpose: Bare-metal ARM Cortex-M3 Assembly implementation of GPIO + ADC0.5
;          configuration and 3-level rainfall monitoring loop with passive
;          buzzer square-wave synthesis and RESET Power-On Self-Test (POST).
; =============================================================================

; --- LPC1768 Memory-Mapped Peripheral Register Addresses (UM10360) ---
PCONP       EQU     0x400FC0C4      ; Power Control for Peripherals (bit 12 = PCADC)
PCLKSEL0    EQU     0x400FC1A8      ; Peripheral Clock Selection 0 (bits 25:24 = PCLK_ADC)
PINSEL0     EQU     0x4002C000      ; Pin Function Select 0 (P0.8, P0.9)
PINSEL3     EQU     0x4002C00C      ; Pin Function Select 3 (P1.18,20,21,23,31)
PINMODE3    EQU     0x4002C04C      ; Pin Mode Select 3 (P1.31 no pull-up/down)

FIO0DIR     EQU     0x2009C000      ; Port 0 Direction (P0.8 out, P0.9 in)
FIO0MASK    EQU     0x2009C010      ; Port 0 Mask (0 = enabled)
FIO0PIN     EQU     0x2009C014      ; Port 0 Pin Value (read P0.9 DO)
FIO0SET     EQU     0x2009C018      ; Port 0 Set HIGH (Buzzer ON)
FIO0CLR     EQU     0x2009C01C      ; Port 0 Clear LOW (Buzzer OFF)

FIO1DIR     EQU     0x2009C020      ; Port 1 Direction (LED1-LED4 out)
FIO1MASK    EQU     0x2009C030      ; Port 1 Mask (0 = enabled)
FIO1SET     EQU     0x2009C038      ; Port 1 Set HIGH (LEDs ON)
FIO1CLR     EQU     0x2009C03C      ; Port 1 Clear LOW (LEDs OFF)

AD0CR       EQU     0x40034000      ; ADC0 Control Register
AD0GDR      EQU     0x40034004      ; ADC0 Global Data Register

; --- Bit Masks & Threshold Constants ---
BUZZER_BIT  EQU     0x00000100      ; P0.8 (mbed p6)
RAIN_DO_BIT EQU     0x00000200      ; P0.9 (mbed p5)
LED1_BIT    EQU     0x00040000      ; P1.18 (LED1)
LED_ALL     EQU     0x00B40000      ; P1.18 | P1.20 | P1.21 | P1.23
LED_234     EQU     0x00B00000      ; P1.20 | P1.21 | P1.23

TH_LIGHT    EQU     3000            ; Dry >= 3000, Light Rain < 3000
TH_HEAVY    EQU     1500            ; Heavy Rain < 1500

; --- Passive Buzzer Half-Period Loop Constants (at 4 MHz IRC / default CCLK) ---
HALF_2KHZ   EQU     250             ; ~2.0 kHz square-wave half-period delay
HALF_2K1HZ  EQU     235             ; ~2.1 kHz heavy siren tone 1
HALF_3KHZ   EQU     165             ; ~3.0 kHz heavy siren tone 2

            AREA    RAINGUARD_CODE, CODE, READONLY
            THUMB
            ENTRY
            EXPORT  SystemInit      [WEAK]
            EXPORT  __main

; Weak SystemInit hook satisfied by startup_LPC17xx.s Reset_Handler
SystemInit
            BX      LR

__main
            ; -----------------------------------------------------------------
            ; 1. GPIO Configuration (Port 0: Buzzer P0.8, DO P0.9; Port 1: LEDs)
            ; -----------------------------------------------------------------
            LDR     R0, =PINSEL0
            LDR     R1, [R0]
            LDR     R2, =0x000F0000     ; Clear bits [19:16] -> GPIO for P0.8 & P0.9
            BIC     R1, R1, R2
            STR     R1, [R0]

            LDR     R0, =FIO0DIR
            LDR     R1, [R0]
            ORR     R1, R1, #BUZZER_BIT ; P0.8 = Output (1)
            BIC     R1, R1, #RAIN_DO_BIT; P0.9 = Input  (0)
            STR     R1, [R0]

            LDR     R0, =FIO0MASK
            LDR     R1, [R0]
            LDR     R2, =0x00000300     ; Unmask P0.8 and P0.9 (0 = enabled)
            BIC     R1, R1, R2
            STR     R1, [R0]

            LDR     R0, =FIO0CLR        ; Ensure passive buzzer starts LOW (silent)
            LDR     R1, =BUZZER_BIT
            STR     R1, [R0]

            LDR     R0, =PINSEL3
            LDR     R1, [R0]
            LDR     R2, =0x0000CF30     ; Clear bits for P1.18, P1.20, P1.21, P1.23
            BIC     R1, R1, R2
            STR     R1, [R0]

            LDR     R0, =FIO1DIR
            LDR     R1, [R0]
            LDR     R2, =LED_ALL        ; P1.18, P1.20, P1.21, P1.23 = Output (1)
            ORR     R1, R1, R2
            STR     R1, [R0]

            LDR     R0, =FIO1MASK
            LDR     R1, [R0]
            BIC     R1, R1, R2          ; Unmask LED1-LED4 (0 = enabled)
            STR     R1, [R0]

            ; -----------------------------------------------------------------
            ; 2. ADC0 Channel 5 Configuration (AD0.5 on P1.31 / mbed p20)
            ; -----------------------------------------------------------------
            LDR     R0, =PCONP          ; Step 1: Enable ADC0 power (PCADC bit 12)
            LDR     R1, [R0]
            ORR     R1, R1, #0x1000
            STR     R1, [R0]

            LDR     R0, =PCLKSEL0       ; Step 2: PCLK_ADC = CCLK/8 (bits [25:24]=11)
            LDR     R1, [R0]
            ORR     R1, R1, #0x03000000
            STR     R1, [R0]

            LDR     R0, =PINSEL3        ; Step 3: P1.31 bits [31:30] = 11 (AD0.5)
            LDR     R1, [R0]
            ORR     R1, R1, #0xC0000000
            STR     R1, [R0]

            LDR     R0, =PINMODE3       ; Step 4: P1.31 bits [31:30] = 10 (no pull)
            LDR     R1, [R0]
            BIC     R1, R1, #0xC0000000
            ORR     R1, R1, #0x80000000
            STR     R1, [R0]

            LDR     R0, =AD0CR          ; Step 5: SEL=AD0.5, CLKDIV=3, PDN=1, START=000
            LDR     R1, =0x00200320
            STR     R1, [R0]

            ; -----------------------------------------------------------------
            ; 3. RESET Power-On Self-Test (150 ms LED1-LED4 Flash + ~2 kHz Chirp)
            ; -----------------------------------------------------------------
            LDR     R0, =FIO1SET
            LDR     R1, =LED_ALL
            STR     R1, [R0]
            LDR     R8, =HALF_2KHZ      ; ~2 kHz half-period
            LDR     R9, =300            ; ~150 ms startup chirp
            BL      BUZZER_TONE
            LDR     R0, =FIO1CLR
            LDR     R1, =LED_ALL
            STR     R1, [R0]

            ; -----------------------------------------------------------------
            ; 4. Main Polling Loop: Clear START -> Trigger 001 -> Wait DONE -> Alert
            ; -----------------------------------------------------------------
MAIN_LOOP
            LDR     R0, =AD0CR
            LDR     R1, =0x00200320     ; Explicitly clear START[26:24] = 000 first
            STR     R1, [R0]
            ORR     R1, R1, #0x01000000 ; Edge 000 -> 001: start single conversion
            STR     R1, [R0]

WAIT_DONE
            LDR     R3, =AD0GDR
            LDR     R4, [R3]            ; Single atomic read of AD0GDR
            TST     R4, #0x80000000     ; Poll DONE flag (bit 31)
            BEQ     WAIT_DONE

            LDR     R0, =AD0CR          ; Return START[26:24] back to 000 (idle)
            LDR     R1, =0x00200320
            STR     R1, [R0]

            LSR     R4, R4, #4          ; Extract 12-bit RESULT[15:4] -> [11:0]
            LDR     R5, =0x0FFF
            AND     R7, R4, R5          ; R7 holds 12-bit ADC value (0..4095)

            ; --- 3-Level Rainfall Decision ---
            LDR     R5, =TH_HEAVY       ; Heavy Rain: R7 < 1500
            CMP     R7, R5
            BLT     STATE_HEAVY

            LDR     R5, =TH_LIGHT       ; Light Rain: 1500 <= R7 < 3000
            CMP     R7, R5
            BLT     STATE_LIGHT

STATE_DRY
            LDR     R0, =FIO1CLR        ; All 4 onboard LEDs OFF
            LDR     R1, =LED_ALL
            STR     R1, [R0]
            LDR     R0, =FIO0CLR        ; Passive buzzer LOW (silent)
            LDR     R1, =BUZZER_BIT
            STR     R1, [R0]
            LDR     R6, =60000
            BL      DELAY_LOOP
            B       MAIN_LOOP

STATE_LIGHT
            LDR     R0, =FIO1CLR        ; LED2-LED4 OFF
            LDR     R1, =LED_234
            STR     R1, [R0]
            LDR     R0, =FIO1SET        ; LED1 (P1.18) ON
            LDR     R1, =LED1_BIT
            STR     R1, [R0]
            LDR     R8, =HALF_2KHZ      ; Slow intermittent ~2.0 kHz beep (~200 ms ON)
            LDR     R9, =400
            BL      BUZZER_TONE
            LDR     R6, =360000         ; ~600 ms silent interval between warning beeps
            BL      DELAY_LOOP
            B       MAIN_LOOP

STATE_HEAVY
            LDR     R0, =FIO1SET        ; LED1-LED4 ALL ON (0x00B40000)
            LDR     R1, =LED_ALL
            STR     R1, [R0]
            LDR     R8, =HALF_2K1HZ     ; Fast continuous 2-tone siren: Tone 1 (~2.1 kHz)
            LDR     R9, =210
            BL      BUZZER_TONE
            LDR     R8, =HALF_3KHZ      ; Fast continuous 2-tone siren: Tone 2 (~3.0 kHz)
            LDR     R9, =300
            BL      BUZZER_TONE
            B       MAIN_LOOP

; -----------------------------------------------------------------------------
; BUZZER_TONE: Generates 50% duty-cycle square wave on P0.8 (mbed p6)
;   Inputs: R8 = half-period loop count, R9 = number of full cycles
; -----------------------------------------------------------------------------
BUZZER_TONE
            PUSH    {R0, R1, R6, LR}
            LDR     R1, =BUZZER_BIT
TONE_LOOP
            LDR     R0, =FIO0SET        ; Drive P0.8 HIGH (+3.3V)
            STR     R1, [R0]
            MOV     R6, R8
            BL      DELAY_LOOP
            LDR     R0, =FIO0CLR        ; Drive P0.8 LOW (0V)
            STR     R1, [R0]
            MOV     R6, R8
            BL      DELAY_LOOP
            SUBS    R9, R9, #1
            BNE     TONE_LOOP
            POP     {R0, R1, R6, PC}

DELAY_LOOP
            SUBS    R6, R6, #1
            BNE     DELAY_LOOP
            BX      LR

            ALIGN
            END
