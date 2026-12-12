# RainGuard-1768: Implementation, Debugging & Hardware Verification Summary

**Course:** BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)  
**Target Platform:** mbed NXP LPC1768 (ARM Cortex-M3, 3.3V Logic)  
**Toolchain:** Keil µVision5 (ARM Compiler V5.06 — `armasm`, `armlink`, `fromelf`)  
**Repository:** https://github.com/elgin0505/RainGuard-1768-BERN2423

---

## 1. Hardware Architecture & Pin Mapping (3.3V Safe)

The system interfaces an MH-RD raindrop sensing plate (via its LM393 comparator module) and a 2-pin passive buzzer to the mbed NXP LPC1768 on an MB-102 breadboard. To prevent over-voltage damage to the LPC1768 12-bit ADC (`AD0.5`), the LM393 module is powered strictly from the regulated `+3.3V` `VOUT` pin (Pin 40) rather than the `+5V` `VU` pin (Pin 39).

| Component & Pin | mbed LPC1768 Pin | LPC1768 Register / Function | Direction | Role |
| :--- | :---: | :--- | :---: | :--- |
| MH-RD Sensing Plate (2 pins) | LM393 2-pin header | Non-polarized analog bridge | Sensor | Conductance rises with water coverage |
| LM393 `VCC` | Pin 40 (`VOUT`) | `+3.3V` Regulated Output | Power | Safe 3.3V supply (`<= VDDA`) |
| LM393 `GND` & Buzzer `-` | Pin 1 (`GND`) | `0V` Common Ground | Ground | Shared bottom `-` breadboard rail |
| LM393 `AO` *(Mandatory)* | Pin 20 (`p20`) | `P1.31` / `AD0.5` (12-bit ADC) | Analog In | `0–4095` rainfall intensity reading |
| Buzzer `+` *(Long leg)* | Pin 6 (`p6`) | `P0.8` (`FIO0SET`/`FIO0CLR`) | Digital Out | Square-wave tone drive (~2–3 kHz) |
| LM393 `DO` *(Optional)* | Pin 5 (`p5`) | `P0.9` (`FIO0PIN`) | Digital In | Active-LOW comparator diagnostic |
| Onboard `LED1`–`LED4` | `LED1`–`LED4` | `P1.18, P1.20, P1.21, P1.23` | Digital Out | Visual 3-stage rainfall indicator |

![RainGuard-1768 Hardware Schematic](../diagrams/fig2_circuit_schematic.png)

![Physical Lab Prototype Bench](../evidence/lab_photos/lab_prototype_bench.jpg)

---

## 2. Firmware Implementation & Build Workflow

Two bare-metal firmware targets were verified from the project repository:

1. **ARM Cortex-M3 Bare-Metal Assembly (`RainGuard1.s` → `RainGuard1.bin`, 768 bytes):**
   - Adapted from `keil_project/asm/rain_monitor_ref.s` and assembled/linked in Keil µVision5 (`LO1.uvprojx`, ARM Compiler V5.06) alongside `startup_LPC17xx.s` (`0 Error(s), 0 Warning(s)`).
   - Configures Port 0/Port 1 Fast GPIO (`PINSEL0`, `PINSEL3`, `FIO0DIR`/`FIO1DIR`, `FIO0MASK`/`FIO1MASK`) and 12-bit ADC0 Channel 5 (`PCONP` bit 12, `PCLKSEL0 = CCLK/8`, `PINSEL3[31:30] = 11`, `PINMODE3[31:30] = 10` no-pull, `AD0CR = 0x00200320`).
   - Converted via `fromelf --bin --output=@L.bin !L`, patched with a valid LPC1768 Boot ROM vector checksum at `0x1C` (`0xEFFFF8F6`, 32-bit sum = `0x00000000`), and deployed to the `MBED (F:)` USB drive as `RainGuard1.bin`.
2. **Bare-Metal C Reference Build (`gcc_build/build/RainGuard_LPC1768.bin`, 2,260 bytes):**
   - Compiled from `keil_project/src/main.c` and `rain_config.h` with full 12 MHz crystal → 96 MHz PLL0 initialization (`system_LPC17xx.c`), SysTick delays, 8-sample moving-average filtering, and ±100-count hysteresis.

---

## 3. Technical Issues Identified & Resolved During Integration

| # | Issue Observed | Root Cause | Resolution Applied |
| :-: | :--- | :--- | :--- |
| 1 | Linker entry-point mismatch with `startup_LPC17xx.s` | Reference assembly exported `rain_asm_main`, whereas `Reset_Handler` imports `SystemInit` and `__main`. | Added `EXPORT SystemInit [WEAK]` (`BX LR`) and `EXPORT __main`; rebuilt with 0 errors and 0 warnings. |
| 2 | `.bin` file not found inside `Objects\` | Keil `fromelf --bin --output=@L.bin !L` uses the project executable name (`LO1.bin`) in the project root directory. | Verified `LO1.lnp` links `rainguard1.o` + `startup_lpc17xx.o`, patched vector checksum, and deployed as `F:\RainGuard1.bin`. |
| 3 | ADC stalled after first conversion | Original `MAIN_LOOP` left `AD0CR` `START[26:24] = 001` set without clearing back to `000`, preventing new `000 -> 001` conversion triggers. | Updated `RainGuard1.s` to explicitly write `START = 000` before and after every ADC conversion. |
| 4 | No audible buzzer output on rain detection | Hardware used a **passive buzzer**, which requires an oscillating square wave rather than steady DC HIGH. | Implemented `BUZZER_TONE` (50% duty-cycle square wave on `P0.8`: ~2 kHz intermittent beep for Light Rain, ~2.1/3.0 kHz 2-tone siren for Heavy Rain). |
| 5 | Breadboard wiring & startup visibility | `AO` jumper misaligned from `p20`, extra power-rail loops around the buzzer, and silent dry startup made boot status ambiguous. | Rewired to a clean 5-wire layout within the continuous left rail half (Cols 4–29), separated buzzer pins across Cols 26 & 29, and added a 150 ms `RESET` Power-On Self-Test (LED flash + chirp). |

---

## 4. Hardware Verification & Functional Observations

| Test Stage | Input Condition (12-bit `AD0.5`) | Onboard LEDs (`LED1`–`LED4`) | Passive Buzzer (`p6`) | Status |
| :--- | :--- | :--- | :--- | :---: |
| **Power-On Self-Test** | Press `RESET` button | `LED1`–`LED4` flash ON (~150 ms), then OFF | Single startup chirp (~2 kHz) | **Verified** |
| **Stage 1: Dry** | Dry plate (`ADC >= 3000`, `~2.4–3.3V`) | All 4 LEDs OFF (`0/4`) | Silent (`FFT < 0.30`) | **Verified** ([`dry.mp4`](../evidence/demo_videos/dry.mp4)) |
| **Stage 2: Light Rain** | Damp contact (`1500 <= ADC < 3000`) | `LED1` ON (`LED2`–`LED4` OFF) | Intermittent ~2.0 kHz beep | **Verified** ([`light.mp4`](../evidence/demo_videos/light.mp4)) |
| **Stage 3: Heavy Rain** | Saturated wet plate (`ADC < 1500`, `< 1.2V`) | `LED1`–`LED4` ALL ON (`4/4`) | Rapid dual-tone alarm / siren | **Verified** ([`light.mp4`](../evidence/demo_videos/light.mp4) & [`heavy.mp4`](../evidence/demo_videos/heavy.mp4)) |
| **Stage 4: Recovery** | Plate wiped dry | Steps down to all LEDs OFF | Stops and returns to silent | **Verified** ([`light.mp4`](../evidence/demo_videos/light.mp4)) |

![Physical Hardware 3-Stage Demo Frames](../diagrams/fig7_hardware_demo_3stage.png)

![Passive Buzzer Acoustic FFT Verification](../diagrams/fig8_audio_fft_verification.png)

### Summary Conclusion
The RainGuard-1768 embedded monitoring firmware was successfully assembled, linked, checksum-verified, and flashed onto the mbed NXP LPC1768. Hardware startup verification confirmed both microcontroller execution and passive buzzer operation upon reset, with clean breadboard wiring verified for safe 3.3V analog rainfall sensing across all three warning levels.
