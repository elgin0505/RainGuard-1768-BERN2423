# RainGuard-1768 — Smart Localized Rainfall Intensity Monitoring & Early Warning System

**Project Repository:** https://github.com/elgin0505/RainGuard-1768-BERN2423  
**Course:** BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)  
**Group:** Group I  
**Institution:** Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal Malaysia Melaka (UTeM)  
**Lecturer:** Ts. Dr. Zarina binti Mohd Noh  
**Target Hardware:** mbed NXP LPC1768 (ARM Cortex-M3, 3.3V) + MH-RD Raindrop Sensor Module (LM393) + 2-Pin Buzzer + Onboard LED1–LED4  
**Toolchain:** Keil µVision5 (ARM Compiler V5.06 — Lab Assembly `RainGuard1.s`) + Arm Compiler 6 / Arm GNU Toolchain (Reference C11 & Cortex-M3 Simulation)  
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
| [`keil_project/asm/RainGuard1.s`](keil_project/asm/RainGuard1.s) | **Lab-verified ARM Cortex-M3 assembly program** (`768 B`, `EXPORT SystemInit/ __main`, `AD0CR` edge clearing, passive buzzer `BUZZER_TONE`, 150 ms RESET POST) |
| [`keil_project/asm/rain_monitor_ref.s`](keil_project/asm/rain_monitor_ref.s) | Original ARM Cortex-M3 assembly reference matching BERN 2423 Chapter 4 |
| [`keil_project/docs/KEIL_SETUP_AND_TEST.md`](keil_project/docs/KEIL_SETUP_AND_TEST.md) | Step-by-step Keil µVision5 setup, mbed USB `.bin` flashing, buzzer ID test, and board checklist |
| [`report/BERN2423_RainGuard1768_Complete_Report.docx`](report/BERN2423_RainGuard1768_Complete_Report.docx) | Finalized 41-page UTeM FTKEK Assignment Report (Cover Page -> 3-Page Assessment Forms -> Preliminary Pages i–iv -> Week 11 Proposal -> Chapters 1–6 with real lab photos, video frames, FFT verification, Keil µVision5 `RainGuard1.s` assembly program, and APA 7th references; also synced as [`report/BERN2423_RainGuard1768.docx`](report/BERN2423_RainGuard1768.docx)) |
| [`docs/BERN2423_RainGuard1768_Project_Proposal.md`](docs/BERN2423_RainGuard1768_Project_Proposal.md) | Standalone Week 11 Project Proposal (Markdown) |
| [`docs/BERN2423_RainGuard1768_Technical_Report.md`](docs/BERN2423_RainGuard1768_Technical_Report.md) | Standalone Technical Paper Report (Markdown) |
| [`docs/RainGuard1768_Lab_Summary_Report.md`](docs/RainGuard1768_Lab_Summary_Report.md) | Lab implementation, debugging & hardware verification summary |
| [`evidence/lab_photos/`](evidence/lab_photos/) | Real FTKEK lab bench prototype photo, live Keil µVision5 debug capture, `MBED (F:)` `RainGuard1.bin` capture, and extracted video keyframes |
| [`evidence/demo_videos/`](evidence/demo_videos/) | Recorded physical hardware demonstration videos (`dry.mp4`, `light.mp4`, `heavy.mp4`) and [`RainGuard1768_demo_videos.zip`](evidence/demo_videos/RainGuard1768_demo_videos.zip) ([Google Drive mirror](https://drive.google.com/file/d/1g9FWDjf-ZvRzsAujUNun3cFEUyzZT15S/view?usp=sharing)) |
| [`web_3d_schematic/index.html`](web_3d_schematic/index.html) | Interactive offline 3D Three.js breadboard & wiring viewer with live firmware simulator |
| [`tests/run_tests.sh`](tests/run_tests.sh) | Automated Arm Compiler 6 (Clang ARM Cortex-M3) strict build check + register & state-machine unit test runner |
| [`tests/simulate_cortex_m3.py`](tests/simulate_cortex_m3.py) | Real ARM Cortex-M3 ELF execution simulator (Arm GNU Toolchain 16.2.1 + Unicorn 2.1.4) capturing Registers, Disassembly, Trace Data & Call Stack |
| [`keil_project/arm_gcc/`](keil_project/arm_gcc/) | Standalone Arm GNU Toolchain LPC1768 linker script, startup vector table, and built `RainGuard_LPC1768.elf` / `.bin` |
| [`diagrams/`](diagrams/) | High-resolution block diagram, schematic, flowchart, ADC curve, Cortex-M3 debug capture, 3-stage hardware video composite, and passive buzzer FFT verification |

---

## Physical Hardware Verification & Lab Evidence

![Physical Hardware 3-Stage Demo Frames](diagrams/fig7_hardware_demo_3stage.png)

![Passive Buzzer Acoustic FFT Verification](diagrams/fig8_audio_fft_verification.png)

## ARM Cortex-M3 Simulation & Debug Verification

![ARM Cortex-M3 Simulation & Debug View](diagrams/fig5_cortex_m3_simulation_debug.png)

---

## Quick Build & Verification

### 1. Building & Flashing Lab Assembly (`RainGuard1.s`) in Keil µVision5 (Windows)
1. Open the Keil µVision5 project (`LO1.uvprojx`) with `keil_project/asm/RainGuard1.s` and `startup_LPC17xx.s`.
2. Build with ARM Compiler V5.06 (`0 Error(s), 0 Warning(s)`, 768-byte footprint) and convert via `fromelf --bin --output=@L.bin !L`.
3. Patch the LPC1768 Boot ROM exception vector checksum at offset `0x1C` to `0xEFFFF8F6` (so vectors `0–7` sum to `0x00000000`).
4. Copy `RainGuard1.bin` onto the `MBED (F:)` USB mass-storage drive and press **RESET**.

### 2. Local Arm Compiler 6 (Clang Cortex-M3) & Register Unit Tests
```bash
bash tests/run_tests.sh
```
Verifies strict C11 ARM Cortex-M3 Thumb-2 compilation (`-Wall -Wextra -Werror -Wpedantic -Wconversion -O2`) and runs register-level + hysteresis + active/passive buzzer assertions. Also see `tests/simulate_cortex_m3.py` for the ARM Cortex-M3 ELF execution simulator.

### 3. Building & Flashing Reference C11 Firmware in Keil µVision5 (Windows)
1. Open `keil_project/RainGuard_LPC1768.uvprojx` in Keil µVision5 (`Keil::LPC1700_DFP` installed).
2. In `keil_project/src/rain_config.h`, set `PASSIVE_BUZZER` to `(0U)` for an active buzzer or `(1U)` for a passive buzzer.
3. Press **F7** to build (`fromelf --bin --output=@L.bin !L` generates `RainGuard_LPC1768.bin`).
4. Drag `RainGuard_LPC1768.bin` onto the `MBED` USB drive and press **RESET**.

---

## Group Members — Group I

| No. | Name | Matric No. | ULearn Group | Role |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **ELGIN LEW JUEN HONG** (`b122510508@student.utem.edu.my`) | `B122510508` | Group I | Team Leader & Firmware Architect |
| 2 | **MD. ATIKUJZAMAN ATIK** | `[Matric No.]` | Group I | Hardware Interfacing Engineer |
| 3 | **MOHAMMAD AIDEIL ALFIAN BIN AZLI** | `[Matric No.]` | Group I | ADC Calibration & Testing Lead |
| 4 | **MOHAMMAD MUAZ MOHIUDDIN** | `[Matric No.]` | Group I | Low-Level Register & Assembly Analyst |
| 5 | **MOHAMMED SUFIYAN ABDUL RASHEED** | `[Matric No.]` | Group I | SDG-9 & Literature Research Lead |
| 6 | **TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI** | `[Matric No.]` | Group I | Demonstration & Presentation Coordinator |
