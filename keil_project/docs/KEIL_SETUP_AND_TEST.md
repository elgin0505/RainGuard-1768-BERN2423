# Keil uVision5 Setup, Flashing, and Hardware Verification Checklist

## 1. Keil uVision5 Project Configuration (Arm Compiler 6)

1. Open **Keil uVision5** (`MDK-ARM v5.x`) on Windows (with `Keil::LPC1700_DFP` installed via Pack Installer).
2. Create a new project or open `keil_project/RainGuard_LPC1768.uvprojx` targeting **NXP -> LPC1700 Series -> LPC176x -> LPC1768**.
3. In **Manage Run-Time Environment (RTE)**, enable:
   - `CMSIS -> CORE`
   - `Device -> Startup` (provides `startup_LPC17xx.s`, `system_LPC17xx.c`, and `LPC17xx.h`)
4. Add `keil_project/src/main.c` and `keil_project/src/rain_config.h` to `Source Group 1`.
5. Open **Options for Target (Alt+F7)**:
   - **Target tab -> ARM Compiler**: Select **Use default compiler version 6** (`armclang`).
   - **C/C++ (AC6) tab -> Language C**: Select **c11**; **Warnings**: Select **AC5-like Warnings** or **All Warnings** (`0 Error(s), 0 Warning(s)`).
   - **User tab -> After Build/Rebuild**: Check **Run #1** and enter:
     ```text
     fromelf --bin --output=@L.bin !L
     ```
   - **Debug tab**: Select **Use Simulator** with `SARMCM3.DLL` (`-MPU`) and Dialog DLL `DARMP1.DLL` (`-pLPC1768`) for offline register inspection.
6. Press **F7 (Build Target)** to compile and generate `RainGuard_LPC1768.bin`.

## 2. Flashing to mbed NXP LPC1768

1. Connect the mbed LPC1768 to your PC via Mini-USB; it mounts as a USB drive named `MBED`.
2. Drag and drop `RainGuard_LPC1768.bin` onto the `MBED` drive.
3. Wait until the blue status LED finishes blinking, then press the onboard **RESET** pushbutton.
4. Immediately after reset, all four onboard LEDs (`LED1`–`LED4`) flash ON for 250 ms (Power-On Self-Test) and then turn OFF.

## 3. Pre-Power Wiring & 3.3V Safety Checklist

| Check | Connection | Expected Verification |
| :--- | :--- | :--- |
| [ ] 1 | MH-RD Sensing Plate (2 pins) <-> Blue LM393 2-pin header | Non-polarized; secure jumper seating |
| [ ] 2 | Blue LM393 `VCC` -> mbed `VOUT` (Pin 40, **+3.3V**) | **MUST NOT** connect to `VU` (+5V); protects `AD0.5` |
| [ ] 3 | Blue LM393 `GND` -> mbed `GND` (Pin 1) | Common ground rail on MB-102 breadboard |
| [ ] 4 | Blue LM393 `AO` -> mbed `p20` (`P1.31` / `AD0.5`) | Analog intensity voltage (`0V` to `3.3V`) |
| [ ] 5 | Blue LM393 `DO` -> mbed `p5` (`P0.9`) | Digital threshold comparator (`1`=Dry, `0`=Wet) |
| [ ] 6 | Buzzer `+` (longer leg) -> mbed `p6` (`P0.8`) | Digital alarm output |
| [ ] 7 | Buzzer `-` (shorter leg) -> `GND` | Common ground rail |

## 4. Quick Active vs. Passive Buzzer Identification Test

Before flashing final code, identify your 2-pin buzzer in 3 seconds:
1. Temporarily disconnect the buzzer from `p6`.
2. Touch Buzzer `+` (longer leg) directly to mbed `VOUT` (3.3V) and `-` to `GND`.
   - **Steady continuous beep:** You have an **Active Buzzer** -> keep `#define PASSIVE_BUZZER (0U)` in `rain_config.h`.
   - **Single faint click only:** You have a **Passive Buzzer** -> change to `#define PASSIVE_BUZZER (1U)` in `rain_config.h` and rebuild.
3. Reconnect Buzzer `+` to mbed `p6` (`P0.8`).

## 5. Step-by-Step Functional Hardware Verification

1. **Dry Baseline Test:** Keep the MH-RD sensing plate clean and dry. Confirm `PWR-LED` on the blue LM393 board is lit, `LED1`–`LED4` are all OFF, and the buzzer is silent. (Expected `AO` voltage: `~3.0V–3.3V`; `g_adc_avg >= 3000`).
2. **Light Rain Simulation Test:** Place 2–4 small water droplets onto the copper traces using a damp tissue or dropper (bridging a few tracks). Confirm `LED1` turns ON (`LED2`–`LED4` stay OFF) and the buzzer emits a slow intermittent warning beep (200 ms ON / 800 ms OFF). (Expected `AO` voltage: `~1.2V–2.4V`; `1500 <= g_adc_avg < 3000`).
3. **Heavy Rain Simulation Test:** Wet the majority of the MH-RD copper trace grid with water. Confirm all four onboard LEDs (`LED1`–`LED4`) turn ON and the buzzer switches immediately to a fast continuous critical alarm. (Expected `AO` voltage: `< 1.2V`; `g_adc_avg < 1500`).
4. **Recovery & Hysteresis Test:** Blot the plate partially dry, then completely dry with a clean tissue. Confirm smooth step-down from Heavy -> Light -> Dry without rapid oscillation or false re-triggering.
5. **LM393 Potentiometer Calibration (Optional):** Turn the blue trimmer screw while the plate is lightly wet until `DO-LED` toggles cleanly; if desired, set `#define ENABLE_DO_FAILSAFE (1U)` to enable redundant digital backup detection.
