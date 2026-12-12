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
- **Lab-Verified ARM Cortex-M3 Assembly Build:** [`keil_project/asm/RainGuard1.s`](../keil_project/asm/RainGuard1.s) (`768 B`, assembled in Keil µVision5 `LO1.uvprojx`, checksum `0xEFFFF8F6`, flashed as `RainGuard1.bin`)
- **Keil µVision5 Project:** [`keil_project/RainGuard_LPC1768.uvprojx`](../keil_project/RainGuard_LPC1768.uvprojx) (Arm Compiler 6 + `fromelf --bin --output=@L.bin !L`)

Key register programming highlights:
- `LPC_SC->PCONP |= (1U << 12U)` powers ADC0 before register writes.
- `LPC_SC->PCLKSEL0` sets `PCLK_ADC = CCLK/8` (`12.0–12.5 MHz`), further divided by `CLKDIV=3` (`÷4`) in `AD0CR = 0x00200320` for an ultra-stable `~3.0–3.125 MHz` ADC clock (`<= 13 MHz` max).
- Atomic `AD0GDR` read in the polling loop prevents premature clearing of `DONE` (bit 31) before capturing `RESULT[15:4]`.
- Cortex-M3 `SysTick` hardware delays ensure optimization-proof millisecond/microsecond timing at `-O2` in Arm Compiler 6 and generate accurate `2.0 / 2.4 / 3.2 kHz` square waves when `#define PASSIVE_BUZZER (1U)`.

---

## 4. Project Result (Demonstration)

### 4.1 Keil µVision5 Lab Assembly, Flashing & Cortex-M3 Simulation
On the FTKEK lab workstation, [`RainGuard1.s`](../keil_project/asm/RainGuard1.s) assembled with **0 Error(s), 0 Warning(s)** (`768 Bytes`, 2% of code limit), had its LPC1768 boot vector checksum patched at `0x1C` (`0xEFFFF8F6`, sum = `0x00000000`), and was deployed to `MBED (F:)` as `RainGuard1.bin`. Five real lab integration issues were resolved (`SystemInit`/`__main` startup exports, `LO1.bin` checksum patching, `AD0CR START[26:24]` `000 -> 001` clearing, passive-buzzer `BUZZER_TONE` square-wave generation, and clean breadboard wiring + 150 ms RESET POST chirp).

![Keil uVision5 Lab Debug](../evidence/lab_photos/keil_uvision5_lab_debug.jpg)
![MBED USB Drive Flashing](../evidence/lab_photos/mbed_usb_flash_rainguard1.jpg)

In parallel, strict ARM Cortex-M3 C11 verification (`tests/run_tests.sh`) passed with **0 errors and 0 warnings** for both active and passive modes, and `RainGuard_LPC1768.elf` (1,576 B Flash, 12 B RAM) executed across 143,880 Thumb-2 instructions (`t1 = 1.452699 s`) on Unicorn 2.1.4:

![ARM Cortex-M3 Simulation & Debug View](../diagrams/fig5_cortex_m3_simulation_debug.png)

### 4.2 Physical Hardware Live Demonstration & Acoustic FFT Verification
Live hardware tests recorded in [`evidence/demo_videos/dry.mp4`](../evidence/demo_videos/dry.mp4), [`light.mp4`](../evidence/demo_videos/light.mp4), and [`heavy.mp4`](../evidence/demo_videos/heavy.mp4) verified all three rainfall severity states on the physical mbed LPC1768 (`0 LEDs -> LED1 ON -> LED1–LED4 ALL ON`) and confirmed passive-buzzer acoustic output via 1.4–4.6 kHz FFT analysis:

![Physical Hardware 3-Stage Demo Frames](../diagrams/fig7_hardware_demo_3stage.png)
![Passive Buzzer Acoustic FFT Verification](../diagrams/fig8_audio_fft_verification.png)

| Test ID | Rainfall / Hardware Condition | 12-Bit ADC (`AD0.5`) | `LED1`–`LED4` Observed | Passive Buzzer (`P0.8`) | Lab Evidence / Status |
| :---: | :--- | :---: | :---: | :--- | :---: |
| POST | Press `RESET` button | Startup self-test | `LED1`–`LED4` flash ~150 ms -> OFF | Single ~2.0 kHz chirp | **VERIFIED ON HARDWARE** |
| TC1 | Dry Plate (Baseline) | `>= 3000` (`~3.1–3.3 V`) | ALL OFF (`0/4`) | Silent (`FFT < 0.30`) | **PASS (`dry.mp4`)** |
| TC2 | Hysteresis Hold (`3050`) | `3050` (`2.46 V`) | `LED1` Held ON | Slow Beep Held | **PASS (C11 Sim)** |
| TC3 | Light Rain (Damp Contact) | `1500–2999` (`1.4–2.3 V`) | `LED1` ON (`1/4`) | Intermittent ~2.0 kHz beep | **PASS (`light.mp4` 2.75 s)** |
| TC4 | Heavy Rain (Saturated Grid) | `< 1500` (`< 1.21 V`) | `LED1`–`LED4` ALL ON (`4/4`) | Dual-tone ~3.0 / 4.3 kHz | **PASS (`light.mp4` 0.85 s)** |
| TC5 | Sustained Wet Tissue Contact | Wet contact (`< 3000`) | Active LED + LM393 `DO` ON | Rapid ~0.75 s pulses | **PASS (`heavy.mp4` 0.60 s)** |
| TC6 | Drying Recovery (Lift / Wipe) | `>= 3100` (`2.9–3.3 V`) | Returns to ALL OFF | Alarm ceases cleanly | **PASS (`light.mp4` > 8 s)** |
| TC7 | Dual-Mode Build (C11 & Asm) | All states verified | Matches Level | Active DC or Passive PWM | **PASS (HW + Unicorn)** |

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
