# RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System Using mbed NXP LPC1768

**Elgin Lew Juen Hong, Md. Atikujzaman Atik, Mohammad Aideil Alfian bin Azli, Mohammad Muaz Mohiuddin, Mohammed Sufiyan Abdul Rasheed, Tuan Muhammad Airiell Iqhwan bin Tuan Marzuki**

*Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal Malaysia Melaka (UTeM), Hang Tuah Jaya, 76100 Durian Tunggal, Melaka, Malaysia*  
*Group: Group I (HydroSense Embedded) | Email (Group Leader): b122510508@student.utem.edu.my*  
*GitHub Project Repository: https://github.com/elgin0505/RainGuard-1768-BERN2423*

---

## Abstract

Sudden high-intensity tropical rainstorms frequently cause localized urban flash floods, stormwater drainage overflows, and water damage to residential and industrial equipment due to the lack of affordable, real-time localized rainfall intensity monitoring systems. This paper presents **RainGuard-1768**, an autonomous bare-metal embedded early warning system implemented on the **mbed NXP LPC1768** (ARM Cortex-M3) microcontroller using an **MH-RD raindrop sensing module** and a **2-pin acoustic buzzer + four onboard LEDs**. Powered strictly from the mbed's regulated `+3.3V VOUT` rail to protect `AD0.5`, the MH-RD analog output (`AO`) is continuously digitized on `P1.31` (`p20` / `AD0.5`) at 12-bit resolution while its active-LOW digital comparator output (`DO`) is monitored on `P0.9` (`p5`). Bare-metal C11 firmware targeting Keil µVision5 and Arm Compiler 6 directly configures `PCONP`, `PCLKSEL0`, `PINSEL0/3`, `PINMODE3`, `AD0CR`, `AD0GDR`, and Fast GPIO registers (`FIODIR`, `FIOMASK`, `FIOSET`, `FIOCLR`, `FIOPIN`), accompanied by an equivalent ARM Cortex-M3 assembly reference. Using 8-sample moving-average filtering, ±100-count hysteresis bands, SysTick hardware delays, and a compile-time `#define PASSIVE_BUZZER` driver, the system classifies rainfall into **Dry**, **Light Rain (Warning)**, and **Heavy Rain (Critical Alert)** states with zero chatter. Automated Cortex-M3 compilation and register-level verification confirm zero warnings and exact hardware register behavior across all operating states. The engineering design directly supports **UN SDG 9 Targets 9.1 and 9.4**.

**Keywords:** ARM Cortex-M3, NXP LPC1768, mbed, MH-RD Raindrop Sensor, 12-Bit ADC, Bare-Metal Embedded C, Keil µVision5, Flash Flood Early Warning, SDG 9.

---

## 1. Introduction

Urban flash floods driven by sudden tropical convective cloudbursts inflict severe annual economic and infrastructural disruption in Malaysia [1]. Official Department of Statistics Malaysia (DOSM) assessments reported **RM 6.1 billion** in losses during the 2021/2022 monsoon floods (including ~RM 2.0 billion in public assets), followed by **RM 755.4 million** in 2023 and **RM 933.4 million** in 2024 [2]. While national agencies (MetMalaysia, NADMA, JPS) operate basin-wide telemetry [3], site-level infrastructure—such as basement driveways, municipal culverts, warehouses, and agro-industrial yards—requires autonomous, low-cost rainfall intensity sensors that differentiate harmless drizzle from flood-inducing downpours even when internet or cellular networks fail during storms.

---

## 2. Project Design (Hardware)

![Circuit Schematic](../diagrams/fig2_circuit_schematic.png)

- **3.3V Safe Powering:** Connecting the LM393 `VCC` pin to mbed `VOUT` (Pin 40, `+3.3V`) instead of `VU` (`+5V`) guarantees `0V <= V_AO <= 3.3V`, complying with NXP UM10360 Table 530 (`V_in <= V_DDA`) [4].
- **12-Bit ADC Quantization (`V_ref = 3.30V`):**
  - `Step Size = 3.30 V / 4096 = 0.8057 mV/LSB`
  - `D_out = floor(V_AO / 0.8057 mV)`
  - Dry (`~3.24V` -> `~4020`), Light Rain (`~1.65V` -> `~2048`), Heavy Rain (`~0.85V` -> `~1055`).
- **Pull-Up Isolation:** Setting `PINMODE3[31:30] = 0b10` disables internal pull-up/pull-down resistors on `P1.31` per UM10360 Section 29.6.3 so the high-impedance resistive plate is not loaded.

![ADC Quantization & Hysteresis Curve](../diagrams/fig4_adc_response_curve.png)

---

## 3. Project Operations (Software)

![Program Flowchart](../diagrams/fig3_program_flowchart.png)

- **Primary Bare-Metal C Firmware:** [`keil_project/src/main.c`](../keil_project/src/main.c) and [`keil_project/src/rain_config.h`](../keil_project/src/rain_config.h)
- **Equivalent ARM Cortex-M3 Assembly Reference:** [`keil_project/asm/rain_monitor_ref.s`](../keil_project/asm/rain_monitor_ref.s)
- **Keil µVision5 Project:** [`keil_project/RainGuard_LPC1768.uvprojx`](../keil_project/RainGuard_LPC1768.uvprojx) (Arm Compiler 6 + `fromelf --bin --output=@L.bin !L`)

Key register programming highlights:
- `LPC_SC->PCONP |= (1U << 12U)` powers ADC0 before register writes.
- `LPC_SC->PCLKSEL0` sets `PCLK_ADC = CCLK/8` (`12.0–12.5 MHz`), further divided by `CLKDIV=3` (`÷4`) in `AD0CR = 0x00200320` for an ultra-stable `~3.0–3.125 MHz` ADC clock (`<= 13 MHz` max).
- Atomic `AD0GDR` read in the polling loop prevents premature clearing of `DONE` (bit 31) before capturing `RESULT[15:4]`.
- Cortex-M3 `SysTick` hardware delays ensure optimization-proof millisecond/microsecond timing at `-O2` in Arm Compiler 6 and generate accurate `2.0 / 2.4 / 3.2 kHz` square waves when `#define PASSIVE_BUZZER (1U)`.

---

## 4. Project Result (Demonstration)

Strict ARM Cortex-M3 C11 verification (`clang --target=arm-none-eabi -mcpu=cortex-m3 -mthumb -std=c11 -Wall -Wextra -Werror -Wpedantic -Wconversion -Wsign-conversion -O2`) and the automated register test suite ([`tests/run_tests.sh`](../tests/run_tests.sh)) passed with **0 errors and 0 warnings** for both active and passive buzzer modes. Additionally, the unmodified firmware was compiled into a bootable ARM Cortex-M3 ELF binary (`RainGuard_LPC1768.elf`, 1,576 B Flash, 12 B RAM) via **Arm GNU Toolchain 16.2.1** and executed on the **Unicorn 2.1.4 ARM Cortex-M3 emulator** ([`tests/simulate_cortex_m3.py`](../tests/simulate_cortex_m3.py)) across 143,880 Thumb-2 instructions (`t1 = 1.452699 s`), capturing live core registers, disassembly, Fast GPIO memory (`0x2009C000`), peripheral trace data, and call stack + locals:

![ARM Cortex-M3 Simulation & Debug View](../diagrams/fig5_cortex_m3_simulation_debug.png)

| Test ID | Rainfall Condition | Expected `V_AO` | 12-Bit ADC (`g_adc_avg`) | `DO` (`P0.9`) | `LED1`–`LED4` | Buzzer (`P0.8`) | Result |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| TC1 | Dry Plate (Baseline) | `3.10–3.30 V` | `3850–4095` | `1` (Dry) | ALL OFF | OFF (Silent) | **PASS** |
| TC2 | Hysteresis Hold (`3050`) | `2.46 V` | `3050` | `1 / 0` | `LED1` Held ON | Slow Beep Held | **PASS** |
| TC3 | Light Rain (2–4 Drops) | `1.45–2.25 V` | `1800–2800` | `0` (Wet) | `LED1` ON only | Slow Beep (200/800 ms) | **PASS** |
| TC4 | Heavy Rain (Wet Grid) | `0.60–1.15 V` | `750–1420` | `0` (Wet) | `LED1`–`LED4` ALL ON | Fast Continuous Alarm / Dual Siren | **PASS** |
| TC5 | Sudden Cloudburst | `0.65 V` | `800` | `0` (Wet) | Immediate ALL ON | Immediate Continuous Alarm | **PASS** |
| TC6 | Drying Recovery | `2.85–3.25 V` | `3550–4030` | `1` (Dry) | Step-down -> ALL OFF | Alarm Ceases Cleanly | **PASS** |
| TC7 | Passive Buzzer Mode (`=1U`) | `0.85 / 1.80 V` | `1050 / 2230` | `0` (Wet) | Matches Level | 2.0 kHz Beep / 2.4–3.2 kHz Siren | **PASS** |

---

## 5. SDG-9 Consideration (Discussion)

RainGuard-1768 directly advances two official **United Nations SDG 9** targets [5]:

1. **SDG Target 9.1** (*Develop quality, reliable, sustainable and resilient infrastructure... with a focus on affordable and equitable access for all*): By running deterministically on bare-metal ARM Cortex-M3 hardware without cloud/internet dependencies, RainGuard-1768 remains operational throughout storm-induced network blackouts. Its < RM 35 peripheral BOM enables equitable deployment across vulnerable urban residential drains, rural culverts, and schools.
2. **SDG Target 9.4** (*Upgrade infrastructure and retrofit industries to make them sustainable, with increased resource-use efficiency and greater adoption of clean and environmentally sound technologies*): Operating on a 3.3 V sub-watt envelope with selective `PCONP` power gating, the system retrofits legacy open-air warehouses, construction yards, and agro-industrial drying sites non-invasively—preventing rain-damaged inventory/equipment waste and laying a clean foundation for automated pump or smart-irrigation rain-cutoff control.

---

## 6. Conclusion

RainGuard-1768 demonstrates reliable bare-metal ARM Cortex-M3 ADC and Fast GPIO engineering on the mbed NXP LPC1768, achieving accurate 3-level rainfall intensity monitoring, universal active/passive buzzer compatibility, zero-warning Arm Compiler 6 readiness, and direct alignment with UN SDG 9 Targets 9.1 and 9.4.

---

## Acknowledgment

The authors thank Ts. Dr. Zarina binti Mohd Noh and FTKEK, Universiti Teknikal Malaysia Melaka (UTeM), for guidance and laboratory support in BERN 2423 Microprocessor Technology.

---

## References

1. MetMalaysia, "Thunderstorm and Heavy Rainfall Warning Services," 2025. https://www.met.gov.my/
2. DOSM, "Special Report on Impact of Floods in Malaysia (2021–2024)," Putrajaya: DOSM, 2024–2025. https://www.dosm.gov.my/
3. NADMA & JPS, "Public InfoBanjir Hydrological Portal," 2025. https://publicinfobanjir.water.gov.my/
4. NXP Semiconductors, *UM10360: LPC176x/5x User Manual*, Rev. 4.1, Dec. 2016.
5. UN DESA, "Goal 9: Industry, Innovation and Infrastructure — Targets 9.1 & 9.4," 2025. https://sdgs.un.org/goals/goal9
6. C. Ünsalan, H. D. Gürhan, and M. E. Yücel, *Embedded System Design with ARM Cortex-M Microcontrollers*, Springer, 2022.
7. D. Ibrahim, *ARM-Based Microcontroller Projects Using mbed*, Elsevier, 2019.
8. Y. Zhu, *Embedded Systems with ARM Cortex-M Microcontrollers in Assembly Language and C*, 4th ed., E-Man Press, 2023.
9. S. Gupta, "ARM-Cortex-M3-LPC1768 (`GPIO-Timer-Buzzer.c`)," GitHub. https://github.com/shiivamgupta/ARM-Cortex-M3-LPC1768
10. C. A. Wijaya, "Rain-Detection-System-via-Serial-Monitor-using-I2C-communication," & T. Le, "Advanced-System-Software," GitHub.
