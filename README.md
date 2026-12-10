# RainGuard-1768 — Smart Localized Rainfall Intensity Monitoring & Early Warning System

**Project Repository:** https://github.com/elgin0505/RainGuard-1768-BERN2423  
**Course:** BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)  
**Group:** Group I (HydroSense Embedded)  
**Institution:** Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal Malaysia Melaka (UTeM)  
**Lecturer:** Ts. Dr. Zarina binti Mohd Noh  
**Target Hardware:** mbed NXP LPC1768 (ARM Cortex-M3, 3.3V) + MH-RD Raindrop Sensor Module (LM393) + 2-Pin Buzzer + Onboard LED1–LED4  
**Toolchain:** Keil µVision5 + Arm Compiler for Embedded 6 (`armclang`, C11)  
**SDG Alignment:** UN Sustainable Development Goal 9 — **Target 9.1** & **Target 9.4**

---

## System Architecture

![RainGuard-1768 Block Diagram](diagrams/fig1_system_block_diagram.png)

## Hardware Wiring (3.3V ADC Safe)

![RainGuard-1768 Hardware Schematic](diagrams/fig2_circuit_schematic.png)

| Module Pin | mbed LPC1768 Pin | LPC1768 Port / Peripheral | Direction | Notes |
| :--- | :---: | :---: | :---: | :--- |
| LM393 `VCC` | Pin 40 (`VOUT`) | `+3.3V` Regulated Output | Power | **NEVER** use 5V `VU` (protects `AD0.5` <= `VDDA`) |
| LM393 `GND` & Buzzer `-` | Pin 1 (`GND`) | `0V` Reference | Ground | Common MB-102 ground rail |
| LM393 `AO` *(Mandatory)* | `p20` | `P1.31` / `AD0.5` (Ch 5) | Analog Input | 12-bit `0–4095` (Dry ~3850–4095; Heavy <1500) |
| LM393 `DO` *(Optional)* | `p5` | `P0.9` (`GPIO0[9]`) | Digital Input | Active-LOW (`0` = Wet, `1` = Dry) |
| Buzzer `+` *(Long leg)* | `p6` | `P0.8` (`GPIO0[8]`) | Digital Output | Supports Active (`PASSIVE_BUZZER=0`) or Passive (`=1`) |
| Onboard LEDs | `LED1`–`LED4` | `P1.18, P1.20, P1.21, P1.23` | Digital Output | Dry: OFF \| Light: `LED1` \| Heavy: `LED1`–`LED4` |

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`keil_project/RainGuard_LPC1768.uvprojx`](keil_project/RainGuard_LPC1768.uvprojx) | Ready-to-open Keil µVision5 project configured for LPC1768, Arm Compiler 6, and `fromelf --bin --output=@L.bin !L` |
| [`keil_project/src/main.c`](keil_project/src/main.c) | Complete bare-metal C firmware (`LPC17xx.h`, `AD0.5`, Fast GPIO, SysTick timing, hysteresis, active/passive buzzer) |
| [`keil_project/src/rain_config.h`](keil_project/src/rain_config.h) | Hardware pin bitmasks, register constants, `#define PASSIVE_BUZZER`, and rainfall thresholds |
| [`keil_project/asm/rain_monitor_ref.s`](keil_project/asm/rain_monitor_ref.s) | Equivalent ARM Cortex-M3 assembly implementation matching BERN 2423 Chapter 4 |
| [`keil_project/docs/KEIL_SETUP_AND_TEST.md`](keil_project/docs/KEIL_SETUP_AND_TEST.md) | Step-by-step Keil µVision5 setup, mbed USB `.bin` flashing, buzzer ID test, and board checklist |
| [`report/BERN2423_RainGuard1768_Complete_Report.docx`](report/BERN2423_RainGuard1768_Complete_Report.docx) | **Complete Word Long Report** (Front Page -> 3-Page Assessment Form -> Week 11 Proposal -> Technical Paper Report; Times New Roman, 1.5 spacing) |
| [`docs/BERN2423_RainGuard1768_Project_Proposal.md`](docs/BERN2423_RainGuard1768_Project_Proposal.md) | Standalone Week 11 Project Proposal (Markdown) |
| [`docs/BERN2423_RainGuard1768_Technical_Report.md`](docs/BERN2423_RainGuard1768_Technical_Report.md) | Standalone Technical Paper Report (Markdown) |
| [`tests/run_tests.sh`](tests/run_tests.sh) | Automated Arm Compiler 6 (Clang ARM Cortex-M3) strict build check + register & state-machine unit test runner |
| [`tests/simulate_cortex_m3.py`](tests/simulate_cortex_m3.py) | Real ARM Cortex-M3 ELF execution simulator (Arm GNU Toolchain 16.2.1 + Unicorn 2.1.4) capturing Registers, Disassembly, Trace Data & Call Stack |
| [`keil_project/arm_gcc/`](keil_project/arm_gcc/) | Standalone Arm GNU Toolchain LPC1768 linker script, startup vector table, and built `RainGuard_LPC1768.elf` / `.bin` |
| [`diagrams/`](diagrams/) | High-resolution 300-DPI block diagram, schematic, flowchart, ADC transfer curve, ARM Cortex-M3 debug simulation view, and hardware inventory photo |

---

## ARM Cortex-M3 Simulation & Debug Verification

![ARM Cortex-M3 Simulation & Debug View](diagrams/fig5_cortex_m3_simulation_debug.png)

---

## Quick Build & Verification

### 1. Local Arm Compiler 6 (Clang Cortex-M3) & Register Unit Tests
```bash
bash tests/run_tests.sh
```
Verifies strict C11 ARM Cortex-M3 Thumb-2 compilation (`-Wall -Wextra -Werror -Wpedantic -Wconversion -O2`) and runs register-level + hysteresis + active/passive buzzer assertions.

### 2. Building & Flashing in Keil µVision5 (Windows)
1. Open `keil_project/RainGuard_LPC1768.uvprojx` in Keil µVision5 (`Keil::LPC1700_DFP` installed).
2. In `keil_project/src/rain_config.h`, set `PASSIVE_BUZZER` to `(0U)` for an active buzzer or `(1U)` for a passive buzzer.
3. Press **F7** to build (`fromelf --bin --output=@L.bin !L` generates `RainGuard_LPC1768.bin`).
4. Drag `RainGuard_LPC1768.bin` onto the `MBED` USB drive and press **RESET**.

---

## Group Members — Group I (HydroSense Embedded)

| No. | Name | Matric No. | ULearn Group | Role |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **ELGIN LEW JUEN HONG** | `B122510508` | Group I | Team Leader & Firmware Architect |
| 2 | **MD. ATIKUJZAMAN ATIK** | `[Matric No.]` | Group I | Hardware Interfacing Engineer |
| 3 | **MOHAMMAD AIDEIL ALFIAN BIN AZLI** | `[Matric No.]` | Group I | ADC Calibration & Testing Lead |
| 4 | **MOHAMMAD MUAZ MOHIUDDIN** | `[Matric No.]` | Group I | Low-Level Register & Assembly Analyst |
| 5 | **MOHAMMED SUFIYAN ABDUL RASHEED** | `[Matric No.]` | Group I | SDG-9 & Literature Research Lead |
| 6 | **TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI** | `[Matric No.]` | Group I | Demonstration & Presentation Coordinator |
