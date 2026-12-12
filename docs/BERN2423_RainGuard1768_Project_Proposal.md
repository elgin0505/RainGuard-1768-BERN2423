# BERN 2423 Microprocessor Technology — Project Proposal (Week 11 Deliverable)

**Suggested Motivation Project Name:** **RainGuard-1768: Smart Localized Rainfall Intensity Monitoring and Multi-Stage Early Warning System Using mbed NXP LPC1768**  
**Course:** BERN 2423 Microprocessor Technology (Semester 1, 2026/2027)  
**Faculty:** Fakulti Teknologi dan Kejuruteraan Elektronik dan Komputer (FTKEK), Universiti Teknikal Malaysia Melaka (UTeM)  
**Lecturer:** Ts. Dr. Zarina binti Mohd Noh  
**Group:** Group I (HydroSense Embedded)  
**GitHub Project Repository:** https://github.com/elgin0505/RainGuard-1768-BERN2423

---

## 1. Motivation of Project

Sudden, localized high-intensity cloudbursts routinely trigger flash floods across urban centers in Malaysia (including the Klang Valley, Melaka, and Johor Bahru) as impervious concrete surfaces generate rapid stormwater runoff that overwhelms legacy monsoon drains and culverts [1]. According to the Department of Statistics Malaysia (DOSM) *Special Report on Impact of Floods in Malaysia*, severe flooding caused **RM 6.1 billion** in losses during the 2021/2022 monsoon disaster (including ~RM 2.0 billion in public assets and infrastructure), followed by recurring annual losses of **RM 755.4 million (2023)** and **RM 933.4 million (2024)** across public infrastructure, residential homes, vehicles, business premises, and agriculture [2].

Although national agencies (MetMalaysia, NADMA, and JPS Public InfoBanjir) deliver regional weather radar forecasts [3], hyper-local assets—residential basements, campus walkways, outdoor construction/industrial yards, and agricultural storage—lack affordable, autonomous, real-time rainfall intensity alarms. **RainGuard-1768** solves this gap using the **mbed NXP LPC1768 (ARM Cortex-M3)** and an **MH-RD raindrop sensor** to quantify continuous rainfall intensity via 12-bit ADC conversion and trigger graduated multi-stage LED and buzzer alerts.

---

## 2. Overview of the Project

### Text-Based System Block Diagram

```text
                       +-------------------------------------------+
                       |  USB 5V -> mbed 3.3V Regulator            |
                       |  VOUT (Pin 40, +3.3V Safe) & GND (Pin 1)  |
                       +---------------------+---------------------+
                                             | (+3.3V VCC & GND)
+-----------------------------+              v
|  MH-RD Raindrop Plate       |    +----------------------------+
|  (Interdigitated Traces)    +--->|  LM393 Signal Conditioning |
|  R drops as water increases | 2W |  Board (Powered at +3.3V)  |
+-----------------------------+    +------+--------------+------+
                                          | AO (0-3.3V)  | DO (Active-LOW)
                                          | [Mandatory]  | [Auxiliary]
                                          v              v
                              +--------------------------------------+
                              |      mbed NXP LPC1768 (Cortex-M3)    |
                              |  - ADC0 Ch5 (AD0.5 on P1.31 / p20)   |
                              |  - GPIO0 In (DO on P0.9 / p5)        |
                              |  - 8-Sample Avg + Hysteresis Engine  |
                              |  - SysTick Hardware Timing           |
                              +------+-----------------------+-------+
                                     | FIO1SET/CLR           | FIO0SET/CLR
                                     v (P1.18,20,21,23)      v (P0.8 / p6)
                       +--------------------------+  +--------------------------+
                       | Onboard Status LEDs      |  | 2-Pin Acoustic Buzzer    |
                       | LED1-LED4 Severity Bar   |  | Active DC / Passive Tone |
                       | Dry: OFF | Light: LED1   |  | Dry: Silent | Light: Beep|
                       | Heavy: LED1-LED4 ALL ON  |  | Heavy: Continuous Alarm  |
                       +--------------------------+  +--------------------------+
```

![System Block Diagram](../diagrams/fig1_system_block_diagram.png)

### System Operation
1. **Analog Input Sensor (Mandatory):** The blue LM393 module is powered from **mbed `VOUT` (+3.3V, Pin 40)** so its analog output `AO` remains strictly within `0–3.3V` (protecting `AD0.5` per NXP UM10360 Table 530). When dry, `AO` sits near `3.1–3.3V` (`ADC ~ 3850–4095`). As water accumulates, plate resistance falls and `AO` drops proportionally toward `0V`.
2. **Secondary Digital Input:** `DO` (`p5 / P0.9`) provides an active-LOW comparator signal (`0` = wet, `1` = dry) monitored in firmware for diagnostics and optional fail-safe backup.
3. **Multi-Stage Output Alerts:** The LPC1768 averages 8 ADC readings and applies ±100-count hysteresis to drive `LED1`–`LED4` and the 2-pin buzzer (`p6 / P0.8`) across **Dry**, **Light Rain**, and **Heavy Rain** states.

---

## 3. Methodology

### Text-Based Program Flowchart

```text
[START]
   |
   v
[SystemCoreClockUpdate() & gpio_init()]
   - PINSEL0[19:16]=00 (P0.8, P0.9 GPIO); FIO0DIR: P0.8=Out, P0.9=In; FIO0MASK=0
   - PINSEL3 LEDs=00; FIO1DIR LED1-LED4=Out (0x00B40000); FIO1MASK=0; All Outputs OFF
   |
   v
[adc0_ch5_init()]
   - PCONP |= (1<<12) [PCADC]; PCLKSEL0[25:24]=11 [CCLK/8]
   - PINSEL3[31:30]=11 [AD0.5]; PINMODE3[31:30]=10 [No pull-up/down]
   - AD0CR = 0x00200320 [SEL=CH5, CLKDIV=3, BURST=0, PDN=1]
   |
   v
[POST: LED1-LED4 ON (250 ms) -> OFF]
   |
   +-------------------------------------------------------+
   |                                                       |
   v                                                       |
[Acquire 8-Sample Averaged AD0.5 + Read DO (FIO0PIN bit 9)]|
   - AD0CR START=001 -> Poll AD0GDR DONE (bit 31)          |
   - RESULT = (AD0GDR >> 4) & 0x0FFF                       |
   |                                                       |
   v                                                       |
< Heavy Rain? (ADC_avg < 1500; exit >= 1600) > --YES--> [LED1-LED4 ALL ON; Fast Continuous Alarm] --+
   | NO                                                    |                                        |
   v                                                       |                                        |
< Light Rain? (ADC_avg < 3000; exit >= 3100) > --YES--> [LED1 ON; Slow Beep 200ms ON / 800ms OFF] --+
   | NO                                                    |                                        |
   v                                                       |                                        |
[Dry: LED1-LED4 OFF; Buzzer OFF; SysTick Wait 100 ms] -----+----------------------------------------+
```

### Exact Pin & Port Mapping and Register Configuration

| Component / Signal | mbed Pin | LPC1768 Port / Function | Mode | Register Configuration |
| :--- | :---: | :---: | :---: | :--- |
| MH-RD `VCC` | Pin 40 (`VOUT`) | +3.3V Regulated | Power | 3.3V safe supply (never use 5V `VU`) |
| Common Ground | Pin 1 (`GND`) | 0V Ground | Ground | Shared with LM393 `GND` & Buzzer `-` |
| MH-RD `AO` (Analog) | `p20` | `P1.31` / `AD0.5` | Analog In | `PCONP[12]=1`, `PCLKSEL0[25:24]=11`, `PINSEL3[31:30]=11`, `PINMODE3[31:30]=10`, `AD0CR=0x00200320` |
| MH-RD `DO` (Digital) | `p5` | `P0.9` / `GPIO0[9]` | Digital In | `PINSEL0[19:18]=00`, `FIO0DIR[9]=0`, `FIO0MASK[9]=0`, read via `FIO0PIN & 0x200` |
| Buzzer `+` (Long) | `p6` | `P0.8` / `GPIO0[8]` | Digital Out | `PINSEL0[17:16]=00`, `FIO0DIR[8]=1`, `FIO0MASK[8]=0`, write via `FIO0SET`/`FIO0CLR` (`0x100`) |
| Onboard `LED1`–`LED4` | `LED1`–`LED4` | `P1.18, P1.20, P1.21, P1.23` | Digital Out | `PINSEL3=00`, `FIO1DIR\|=0x00B40000`, `FIO1MASK&=~0x00B40000`, write via `FIO1SET`/`FIO1CLR` |

---

## 4. Features & Expected Output Specification

| Alert Level | ADC Range (`V_AO`) | Output Port / Pins | Logic Level Meaning (`HIGH` / `LOW`) |
| :--- | :--- | :--- | :--- |
| **Dry (No Rain)** | `>= 3000` (`>= 2.42V`) | `P1.18, P1.20, P1.21, P1.23`, `P0.8` | All pins `LOW (0V)`: `FIO1CLR = 0x00B40000` (all LEDs OFF), `FIO0CLR = 0x00000100` (Buzzer OFF). |
| **Light Rain (Warning)** | `1500–2999` (`1.21–2.42V`) | `P1.18` (`LED1`), `P0.8` (`p6`) | `P1.18 = HIGH (3.3V)` turns `LED1` ON; `P1.20/21/23 = LOW` (OFF). `P0.8` alternates `HIGH` (or 2 kHz square wave if passive) for 200 ms, then `LOW` for 800 ms. |
| **Heavy Rain (Critical)** | `< 1500` (`< 1.21V`) | `P1.18, P1.20, P1.21, P1.23`, `P0.8` | `FIO1SET = 0x00B40000` drives all 4 LEDs `HIGH (3.3V)`. `P0.8` drives continuous `HIGH` (active) or alternating 2.4/3.2 kHz continuous siren (passive). |

---

## 5. Project Planning

### Group Task Distribution (6 Members)

| No. | Member Name | Matric No. | Role & Deliverables |
| :---: | :--- | :---: | :--- |
| 1 | ELGIN LEW JUEN HONG (`b122510508@student.utem.edu.my`) | B122510508 | Team Leader & Firmware Architect (`main.c`, `RainGuard1.s`, Keil µVision5 build, GitHub repo, final long report) |
| 2 | MD. ATIKUJZAMAN ATIK | [Matric No.] | Hardware Interfacing Engineer (MB-102 wiring, 3.3V safety checks, buzzer identification, schematic) |
| 3 | MOHAMMAD AIDEIL ALFIAN BIN AZLI | [Matric No.] | ADC Calibration & Testing Lead (Dry/Light/Heavy calibration, Watch Window verification, test logs) |
| 4 | MOHAMMAD MUAZ MOHIUDDIN | [Matric No.] | Register & Assembly Analyst (UM10360 register table, `rain_monitor_ref.s` assembly reference, flowchart) |
| 5 | MOHAMMED SUFIYAN ABDUL RASHEED | [Matric No.] | SDG-9 & Literature Research Lead (DOSM/MetMalaysia/NADMA research, SDG-9 Targets 9.1 & 9.4, IEEE refs) |
| 6 | TUAN MUHAMMAD AIRIELL IQHWAN BIN TUAN MARZUKI | [Matric No.] | Demo & Presentation Coordinator (Week 14 video recording, Week 15 presentation slides & live demo) |

### Timeline (Weeks 10–15, Semester 1 2026/2027)

| Week | Dates | Milestone | Status |
| :---: | :--- | :--- | :---: |
| **Week 10** | 30 Nov – 4 Dec 2026 | Group formation, problem research, project title (`RainGuard-1768`), hardware inventory selection | Completed |
| **Week 11** | 7 – 11 Dec 2026 | Project Proposal (block diagram, schematic, pin mapping, ADC/GPIO methodology, 3D wiring guide, planning) | Completed |
| **Week 12** | 14 – 18 Dec 2026 | Bare-metal C & ARM assembly firmware coding, Arm Compiler 6 build & Unicorn Cortex-M3 simulation | Completed |
| **Week 13** | 21 – 25 Dec 2026 | Lab breadboard assembly, Keil µVision5 (`LO1.uvprojx` / `RainGuard1.s`) debugging, vector checksum patch, `MBED (F:)` flashing | Completed |
| **Week 14** | 28 Dec 2026 – 1 Jan 2027 | Live hardware demonstration videos (`dry.mp4`, `light.mp4`, `heavy.mp4`), FFT verification, SDG-9 & final Long Report | Completed |
| **Week 15** | 4 – 8 Jan 2027 | Face-to-face group presentation & live prototype demonstration | Scheduled |

---

## 6. References (IEEE Format)

1. Malaysian Meteorological Department (MetMalaysia), "Thunderstorm and Heavy Rainfall Warning Services — Urban Flash Flood Advisories," 2025. Available: https://www.met.gov.my/
2. Department of Statistics Malaysia (DOSM), "Special Report on Impact of Floods in Malaysia (2021–2024)," Putrajaya, Malaysia: DOSM, 2024–2025. Available: https://www.dosm.gov.my/
3. NADMA & Department of Irrigation and Drainage Malaysia (JPS), "Public InfoBanjir Real-Time Hydrological Portal," 2025. Available: https://publicinfobanjir.water.gov.my/
4. NXP Semiconductors, *UM10360: LPC176x/5x User Manual*, Rev. 4.1, Dec. 2016.
5. United Nations DESA, "Goal 9: Build Resilient Infrastructure, Promote Inclusive and Sustainable Industrialization and Foster Innovation," 2025. Available: https://sdgs.un.org/goals/goal9
6. C. Ünsalan, H. D. Gürhan, and M. E. Yücel, *Embedded System Design with ARM Cortex-M Microcontrollers*, Springer, 2022.
