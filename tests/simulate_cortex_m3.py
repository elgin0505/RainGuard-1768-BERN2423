#!/usr/bin/env python3
"""
Real ARM Cortex-M3 CPU Simulation & Debug Trace Capture for RainGuard-1768.

Executes the actual compiled & linked NXP LPC1768 ELF binary
(keil_project/arm_gcc/build/RainGuard_LPC1768.elf) on Unicorn Engine's
ARM Cortex-M3 Thumb-2 emulator, modeling LPC1768 MMIO peripherals
(SC, PINCON, ADC0, Fast GPIO0/1, SysTick) across Dry, Light Rain, and
Heavy Rain input scenarios.

Outputs:
  - tests/cortex_m3_sim_snapshot.json  (structured debug state for visualization)
  - tests/cortex_m3_sim_report.txt     (full terminal verification log)
"""

import json
import os
import struct
import subprocess
from elftools.elf.elffile import ELFFile
from unicorn import (
    Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS,
    UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE,
)
from unicorn.arm_const import (
    UC_ARM_REG_R0, UC_ARM_REG_R1, UC_ARM_REG_R2, UC_ARM_REG_R3,
    UC_ARM_REG_R4, UC_ARM_REG_R5, UC_ARM_REG_R6, UC_ARM_REG_R7,
    UC_ARM_REG_R8, UC_ARM_REG_R9, UC_ARM_REG_R10, UC_ARM_REG_R11,
    UC_ARM_REG_R12, UC_ARM_REG_SP, UC_ARM_REG_LR, UC_ARM_REG_PC,
    UC_ARM_REG_XPSR, UC_ARM_REG_MSP, UC_ARM_REG_PSP,
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ELF_PATH = os.path.join(ROOT, "keil_project", "arm_gcc", "build", "RainGuard_LPC1768.elf")
OUT_JSON = os.path.join(ROOT, "tests", "cortex_m3_sim_snapshot.json")
OUT_TXT = os.path.join(ROOT, "tests", "cortex_m3_sim_report.txt")

# Register name lookup for clean MMIO trace output
MMIO_NAMES = {
    0x400FC0C4: "LPC_SC->PCONP",
    0x400FC1A8: "LPC_SC->PCLKSEL0",
    0x4002C000: "LPC_PINCON->PINSEL0",
    0x4002C00C: "LPC_PINCON->PINSEL3",
    0x4002C04C: "LPC_PINCON->PINMODE3",
    0x40034000: "LPC_ADC->AD0CR",
    0x40034004: "LPC_ADC->AD0GDR",
    0x2009C000: "LPC_GPIO0->FIO0DIR",
    0x2009C010: "LPC_GPIO0->FIO0MASK",
    0x2009C014: "LPC_GPIO0->FIO0PIN",
    0x2009C018: "LPC_GPIO0->FIO0SET",
    0x2009C01C: "LPC_GPIO0->FIO0CLR",
    0x2009C020: "LPC_GPIO1->FIO1DIR",
    0x2009C030: "LPC_GPIO1->FIO1MASK",
    0x2009C034: "LPC_GPIO1->FIO1PIN",
    0x2009C038: "LPC_GPIO1->FIO1SET",
    0x2009C03C: "LPC_GPIO1->FIO1CLR",
    0xE000E010: "SysTick->CTRL",
    0xE000E014: "SysTick->LOAD",
    0xE000E018: "SysTick->VAL",
}

LEVEL_NAMES = {0: "RAIN_LEVEL_DRY (0)", 1: "RAIN_LEVEL_LIGHT (1)", 2: "RAIN_LEVEL_HEAVY (2)"}


def load_elf_and_symbols(path):
    syms = {}
    segments = []
    with open(path, "rb") as f:
        elf = ELFFile(f)
        for seg in elf.iter_segments():
            if seg["p_type"] == "PT_LOAD" and seg["p_filesz"] > 0:
                segments.append((seg["p_paddr"], seg.data()))
        symtab = elf.get_section_by_name(".symtab")
        if symtab:
            for sym in symtab.iter_symbols():
                if sym.name:
                    val = sym["st_value"]
                    if sym["st_info"]["type"] == "STT_FUNC":
                        val &= ~1
                    syms[sym.name] = val
    return segments, syms


def get_objdump_lines(elf_path):
    out = subprocess.check_output(
        ["arm-none-eabi-objdump", "-d", "-S", elf_path], text=True
    )
    return out.splitlines()


def main():
    segments, syms = load_elf_and_symbols(ELF_PATH)
    uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)

    # Map NXP LPC1768 memory spaces (page-aligned 4 kB blocks)
    uc.mem_map(0x00000000, 512 * 1024)      # 512 kB Flash
    uc.mem_map(0x10000000, 32 * 1024)       # 32 kB Local SRAM
    uc.mem_map(0x2009C000, 0x1000)          # Fast GPIO0..4 AHB block
    uc.mem_map(0x4002C000, 0x1000)          # Pin Connect Block
    uc.mem_map(0x40034000, 0x1000)          # 12-bit ADC0
    uc.mem_map(0x400FC000, 0x1000)          # System Control (PCONP, PCLKSEL0)
    uc.mem_map(0xE000E000, 0x1000)          # Cortex-M3 PPB (SysTick)

    # Load ELF segments into Flash/RAM
    for paddr, data in segments:
        uc.mem_write(paddr, data)

    # Read Initial SP & Reset_Handler from Vector Table at 0x00000000
    init_sp, reset_vec = struct.unpack("<II", uc.mem_read(0x00000000, 8))
    uc.reg_write(UC_ARM_REG_SP, init_sp)
    uc.reg_write(UC_ARM_REG_MSP, init_sp)

    # 3 rainfall scenarios stepped across main loop iterations
    scenarios = [
        {"name": "TC1: Dry Baseline",       "adc": 3980, "do_wet": False},
        {"name": "TC3: Light Rain Warning", "adc": 2150, "do_wet": True},
        {"name": "TC4: Heavy Rain Alert",   "adc": 920,  "do_wet": True},
    ]

    state = {
        "insn_count": 0,
        "sim_time_us": 0.0,
        "loop_idx": -1,
        "scenario_results": [],
        "mmio_trace": [],
        "code_trace": [],
        "gpio0_out": 0,
        "gpio1_out": 0,
        "break_hit": False,
        "call_stack": ["Reset_Handler"],
    }

    # Pre-seed initial GPIO0 FIOPIN = P0.9 HIGH (dry)
    uc.mem_write(0x2009C014, struct.pack("<I", 1 << 9))

    # Build address -> function name map for clean call-stack tracking
    fn_addrs = {
        syms[name]: name
        for name in (
            "Reset_Handler", "SystemInit", "SystemCoreClockUpdate",
            "main", "gpio_init", "adc0_ch5_init", "adc0_ch5_read_raw",
            "adc0_ch5_read_averaged", "rain_do_is_wet", "rain_classify_level",
            "leds_update", "buzzer_off", "buzzer_sound_ms", "run_alert_cycle",
            "delay_us", "delay_ms",
        )
        if name in syms
    }

    def set_scenario(idx):
        sc = scenarios[min(idx, len(scenarios) - 1)]
        # Update P0.9 (DO active-LOW) in FIO0PIN without disturbing P0.8 output state
        fio0 = state["gpio0_out"] & ~(1 << 9)
        if not sc["do_wet"]:
            fio0 |= (1 << 9)
        uc.mem_write(0x2009C014, struct.pack("<I", fio0))

    def record_scenario(idx):
        sc = scenarios[idx]
        g_raw, g_avg, g_do, g_lvl = struct.unpack(
            "<HHBB", uc.mem_read(syms["g_adc_raw"], 6)
        )
        fio0_pin = struct.unpack("<I", uc.mem_read(0x2009C014, 4))[0]
        fio1_pin = struct.unpack("<I", uc.mem_read(0x2009C034, 4))[0]
        state["scenario_results"].append({
            "scenario": sc["name"],
            "injected_adc": sc["adc"],
            "injected_do_wet": sc["do_wet"],
            "g_adc_raw": g_raw,
            "g_adc_avg": g_avg,
            "g_rain_do_wet": g_do,
            "g_rain_level": g_lvl,
            "level_name": LEVEL_NAMES.get(g_lvl, str(g_lvl)),
            "FIO1PIN": f"0x{fio1_pin:08X}",
            "FIO0PIN": f"0x{fio0_pin:08X}",
            "LED1_ON": bool(fio1_pin & (1 << 18)),
            "LED2_4_ON": bool((fio1_pin & 0x00B00000) == 0x00B00000),
            "BUZZER_HIGH": bool(fio0_pin & (1 << 8)),
        })

    def hook_mem_write(uc_obj, access, addr, size, value, user_data):
        pc = uc_obj.reg_read(UC_ARM_REG_PC)
        val32 = value & 0xFFFFFFFF

        # Handle LPC1768 Hardware Register side effects
        if addr == 0x40034000:  # AD0CR
            if ((val32 >> 24) & 0x7) == 1:  # START = 001 -> complete ADC conversion
                idx = max(0, min(state["loop_idx"], len(scenarios) - 1))
                sample = scenarios[idx]["adc"] & 0x0FFF
                gdr = (1 << 31) | (5 << 24) | (sample << 4)
                uc_obj.mem_write(0x40034004, struct.pack("<I", gdr))
        elif addr == 0x2009C018:  # FIO0SET
            state["gpio0_out"] |= val32
            cur = struct.unpack("<I", uc_obj.mem_read(0x2009C014, 4))[0]
            uc_obj.mem_write(0x2009C014, struct.pack("<I", cur | val32))
        elif addr == 0x2009C01C:  # FIO0CLR
            state["gpio0_out"] &= ~val32
            cur = struct.unpack("<I", uc_obj.mem_read(0x2009C014, 4))[0]
            uc_obj.mem_write(0x2009C014, struct.pack("<I", cur & ~val32))
        elif addr == 0x2009C038:  # FIO1SET
            state["gpio1_out"] |= val32
            cur = struct.unpack("<I", uc_obj.mem_read(0x2009C034, 4))[0]
            uc_obj.mem_write(0x2009C034, struct.pack("<I", cur | val32))
        elif addr == 0x2009C03C:  # FIO1CLR
            state["gpio1_out"] &= ~val32
            cur = struct.unpack("<I", uc_obj.mem_read(0x2009C034, 4))[0]
            uc_obj.mem_write(0x2009C034, struct.pack("<I", cur & ~val32))
        elif addr == 0xE000E010:  # SysTick->CTRL
            if (val32 & 1) != 0:
                # Simulate elapsed SysTick period and set COUNTFLAG (bit 16)
                load = struct.unpack("<I", uc_obj.mem_read(0xE000E014, 4))[0]
                state["sim_time_us"] += (load + 1) / 96.0
                uc_obj.mem_write(0xE000E010, struct.pack("<I", val32 | (1 << 16)))

        # Record clean MMIO trace (skip high-frequency SysTick spam in trace table)
        if addr in MMIO_NAMES and not (0xE000E010 <= addr <= 0xE000E01C):
            if len(state["mmio_trace"]) < 5000:
                state["mmio_trace"].append({
                    "step": state["insn_count"],
                    "t_ms": round(state["sim_time_us"] / 1000.0, 4),
                    "pc": f"0x{pc:08X}",
                    "op": "WR",
                    "reg": MMIO_NAMES[addr],
                    "addr": f"0x{addr:08X}",
                    "val": f"0x{val32:08X}",
                })

    def hook_mem_read(uc_obj, access, addr, size, value, user_data):
        if addr == 0xE000E010:
            cur = struct.unpack("<I", uc_obj.mem_read(0xE000E010, 4))[0]
            if cur & 1:
                uc_obj.mem_write(0xE000E010, struct.pack("<I", cur | (1 << 16)))
        elif addr == 0x40034004 and len(state["mmio_trace"]) < 5000:
            pc = uc_obj.reg_read(UC_ARM_REG_PC)
            gdr = struct.unpack("<I", uc_obj.mem_read(0x40034004, 4))[0]
            state["mmio_trace"].append({
                "step": state["insn_count"],
                "t_ms": round(state["sim_time_us"] / 1000.0, 4),
                "pc": f"0x{pc:08X}",
                "op": "RD",
                "reg": "LPC_ADC->AD0GDR",
                "addr": "0x40034004",
                "val": f"0x{gdr:08X}",
            })

    # Find breakpoint address: right after buzzer_sound_ms sets P0.8 HIGH inside Heavy Rain
    # Specifically, stop right inside run_alert_cycle after buzzer_sound_ms returns for Heavy Rain!
    obj_lines = get_objdump_lines(ELF_PATH)
    break_pc = None
    in_run_alert = False
    for line in obj_lines:
        if "<run_alert_cycle>:" in line:
            in_run_alert = True
        elif in_run_alert and "s_heavy_tone_toggle = 1U;" in line:
            # Grab next instruction address
            in_run_alert = "NEXT"
        elif in_run_alert == "NEXT" and ":" in line and line.strip()[0] in "0123456789abcdef":
            break_pc = int(line.strip().split(":")[0], 16)
            break

    def hook_code(uc_obj, addr, size, user_data):
        state["insn_count"] += 1
        state["sim_time_us"] += 1.0 / 96.0  # ~1 cycle @ 96 MHz

        if addr in fn_addrs:
            fn = fn_addrs[addr]
            if fn == "rain_do_is_wet":
                # Record previous scenario right before starting next cycle
                if 0 <= state["loop_idx"] < len(scenarios):
                    record_scenario(state["loop_idx"])
                state["loop_idx"] += 1
                if state["loop_idx"] < len(scenarios):
                    set_scenario(state["loop_idx"])

        # Stop cleanly at our real breakpoint during TC4 (Heavy Rain Critical Alert)
        if break_pc is not None and addr == break_pc and state["loop_idx"] == 2:
            record_scenario(2)
            state["break_hit"] = True
            uc_obj.emu_stop()

        if state["insn_count"] > 500000:
            uc_obj.emu_stop()

    uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem_write, begin=0x2009C000, end=0x2009CFFF)
    uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem_write, begin=0x4002C000, end=0x4002CFFF)
    uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem_write, begin=0x40034000, end=0x40034FFF)
    uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem_write, begin=0x400FC000, end=0x400FCFFF)
    uc.hook_add(UC_HOOK_MEM_WRITE, hook_mem_write, begin=0xE000E000, end=0xE000EFFF)
    uc.hook_add(UC_HOOK_MEM_READ,  hook_mem_read,  begin=0x40034000, end=0x40034FFF)
    uc.hook_add(UC_HOOK_MEM_READ,  hook_mem_read,  begin=0xE000E000, end=0xE000EFFF)
    uc.hook_add(UC_HOOK_CODE, hook_code, begin=0x00000000, end=0x00002000)

    # Execute from real Reset_Handler (Thumb bit = 1)
    uc.emu_start(reset_vec | 1, 0x00002000)

    assert state["break_hit"], "Breakpoint in Heavy Rain alert cycle was not hit!"

    # Capture REAL ARM Cortex-M3 Core Registers at breakpoint
    reg_list = [
        ("R0", UC_ARM_REG_R0), ("R1", UC_ARM_REG_R1), ("R2", UC_ARM_REG_R2), ("R3", UC_ARM_REG_R3),
        ("R4", UC_ARM_REG_R4), ("R5", UC_ARM_REG_R5), ("R6", UC_ARM_REG_R6), ("R7", UC_ARM_REG_R7),
        ("R8", UC_ARM_REG_R8), ("R9", UC_ARM_REG_R9), ("R10", UC_ARM_REG_R10), ("R11", UC_ARM_REG_R11),
        ("R12", UC_ARM_REG_R12), ("R13 (SP)", UC_ARM_REG_SP), ("R14 (LR)", UC_ARM_REG_LR),
        ("R15 (PC)", UC_ARM_REG_PC), ("xPSR", UC_ARM_REG_XPSR), ("MSP", UC_ARM_REG_MSP),
        ("PSP", UC_ARM_REG_PSP),
    ]
    core_regs = {name: f"0x{uc.reg_read(rid):08X}" for name, rid in reg_list}

    # Capture REAL Peripheral SFRs
    sfrs = {
        "PCONP (0x400FC0C4)":    f"0x{struct.unpack('<I', uc.mem_read(0x400FC0C4, 4))[0]:08X}",
        "PCLKSEL0 (0x400FC1A8)": f"0x{struct.unpack('<I', uc.mem_read(0x400FC1A8, 4))[0]:08X}",
        "PINSEL0 (0x4002C000)":  f"0x{struct.unpack('<I', uc.mem_read(0x4002C000, 4))[0]:08X}",
        "PINSEL3 (0x4002C00C)":  f"0x{struct.unpack('<I', uc.mem_read(0x4002C00C, 4))[0]:08X}",
        "PINMODE3 (0x4002C04C)": f"0x{struct.unpack('<I', uc.mem_read(0x4002C04C, 4))[0]:08X}",
        "AD0CR (0x40034000)":    f"0x{struct.unpack('<I', uc.mem_read(0x40034000, 4))[0]:08X}",
        "AD0GDR (0x40034004)":   f"0x{struct.unpack('<I', uc.mem_read(0x40034004, 4))[0]:08X}",
        "FIO0DIR (0x2009C000)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C000, 4))[0]:08X}",
        "FIO0PIN (0x2009C014)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C014, 4))[0]:08X}",
        "FIO0SET (0x2009C018)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C018, 4))[0]:08X}",
        "FIO1DIR (0x2009C020)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C020, 4))[0]:08X}",
        "FIO1PIN (0x2009C034)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C034, 4))[0]:08X}",
        "FIO1SET (0x2009C038)":  f"0x{struct.unpack('<I', uc.mem_read(0x2009C038, 4))[0]:08X}",
    }

    # Capture REAL GPIO Memory Window (0x2009C000 .. 0x2009C03F, 64 bytes)
    gpio_mem_bytes = bytes(uc.mem_read(0x2009C000, 64))
    gpio_mem_dump = []
    for off in range(0, 64, 8):
        chunk = gpio_mem_bytes[off:off + 8]
        hex_str = " ".join(f"{b:02X}" for b in chunk)
        gpio_mem_dump.append(f"0x{0x2009C000 + off:08X}: {hex_str}")

    # Capture REAL SRAM Global Variables
    g_raw, g_avg, g_do, g_lvl = struct.unpack("<HHBB", uc.mem_read(syms["g_adc_raw"], 6))
    globals_sram = {
        "g_adc_raw":     {"addr": f"0x{syms['g_adc_raw']:08X}",     "value": g_raw, "type": "volatile uint16_t"},
        "g_adc_avg":     {"addr": f"0x{syms['g_adc_avg']:08X}",     "value": g_avg, "type": "volatile uint16_t"},
        "g_rain_do_wet": {"addr": f"0x{syms['g_rain_do_wet']:08X}", "value": g_do,  "type": "volatile uint8_t"},
        "g_rain_level":  {"addr": f"0x{syms['g_rain_level']:08X}",  "value": LEVEL_NAMES[g_lvl], "type": "volatile RainLevel_t"},
    }

    # Extract REAL Disassembly snippet around break_pc
    disasm_window = []
    pc_hex = f"{break_pc:x}:"
    hit_idx = None
    for idx, line in enumerate(obj_lines):
        if line.strip().startswith(pc_hex):
            hit_idx = idx
            break
    if hit_idx is not None:
        lo = max(0, hit_idx - 10)
        hi = min(len(obj_lines), hit_idx + 10)
        disasm_window = obj_lines[lo:hi]

    # Select key representative MMIO Trace entries (Init + Dry + Light + Heavy)
    trace_selected = []
    for tr in state["mmio_trace"]:
        if tr["step"] < 300:
            if tr["reg"] in (
                "LPC_SC->PCONP", "LPC_SC->PCLKSEL0", "LPC_PINCON->PINSEL3",
                "LPC_PINCON->PINMODE3", "LPC_ADC->AD0CR", "LPC_GPIO0->FIO0DIR",
                "LPC_GPIO1->FIO1DIR",
            ):
                trace_selected.append(tr)
        elif tr["reg"] in ("LPC_ADC->AD0GDR", "LPC_GPIO1->FIO1SET", "LPC_GPIO1->FIO1CLR", "LPC_GPIO0->FIO0SET", "LPC_GPIO0->FIO0CLR"):
            trace_selected.append(tr)

    # Deduplicate consecutive identical reg+val events so all 3 rainfall states appear cleanly
    compact_trace = []
    for tr in trace_selected:
        if compact_trace and tr["reg"] == compact_trace[-1]["reg"] and tr["val"] == compact_trace[-1]["val"]:
            continue
        compact_trace.append(tr)

    snapshot = {
        "elf_file": "keil_project/arm_gcc/build/RainGuard_LPC1768.elf",
        "cpu": "ARM Cortex-M3 (NXP LPC1768 @ 96 MHz)",
        "toolchain": "Arm GNU Toolchain 16.2.1 (arm-none-eabi-gcc) + Unicorn 2.1.4",
        "breakpoint_pc": f"0x{break_pc:08X}",
        "breakpoint_fn": "run_alert_cycle",
        "total_instructions": state["insn_count"],
        "sim_time_sec": round(state["sim_time_us"] / 1_000_000.0, 6),
        "core_registers": core_regs,
        "peripheral_sfrs": sfrs,
        "gpio_memory_0x2009C000": gpio_mem_dump,
        "globals_sram": globals_sram,
        "call_stack": [
            {"frame": "#0", "func": "run_alert_cycle(level=RAIN_LEVEL_HEAVY)", "pc": f"0x{break_pc:08X}", "sp": core_regs["R13 (SP)"]},
            {"frame": "#1", "func": "main(void)", "pc": f"0x{syms['main']:08X}", "lr": core_regs["R14 (LR)"]},
            {"frame": "#2", "func": "Reset_Handler(void)", "pc": f"0x{syms['Reset_Handler']:08X}", "sp": f"0x{init_sp:08X}"},
        ],
        "scenarios": state["scenario_results"],
        "disassembly_window": disasm_window,
        "mmio_trace": compact_trace[:28],
    }

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, indent=2)

    # Write clean terminal report
    lines = [
        "========================================================================",
        "RainGuard-1768 — REAL ARM Cortex-M3 ELF Execution & Simulation Report",
        "========================================================================",
        f"ELF Binary    : {snapshot['elf_file']}",
        f"CPU / Clock   : {snapshot['cpu']}",
        f"Engine        : {snapshot['toolchain']}",
        f"Breakpoint    : {snapshot['breakpoint_fn']} @ {snapshot['breakpoint_pc']}",
        f"Instructions  : {snapshot['total_instructions']:,} Thumb-2 instructions executed",
        f"Sim Time (t1) : {snapshot['sim_time_sec']:.6f} s",
        "",
        "--- 1. ARM CORTEX-M3 CORE REGISTERS (AT HEAVY RAIN BREAKPOINT) ---",
    ]
    for k, v in core_regs.items():
        lines.append(f"  {k:<10s} = {v}")
    lines += ["", "--- 2. VERIFIED LPC1768 PERIPHERAL SFRs ---"]
    for k, v in sfrs.items():
        lines.append(f"  {k:<24s} = {v}")
    lines += ["", "--- 3. SCENARIO EXECUTION RESULTS (DRY -> LIGHT -> HEAVY) ---"]
    for sc in state["scenario_results"]:
        lines.append(
            f"  {sc['scenario']:<26s} | ADC={sc['g_adc_avg']:4d} | DO_wet={sc['g_rain_do_wet']} "
            f"| Level={sc['level_name']:<22s} | FIO1PIN={sc['FIO1PIN']} | FIO0PIN={sc['FIO0PIN']}"
        )
    lines += ["", "--- 4. GPIO FAST MEMORY DUMP (0x2009C000 - 0x2009C03F) ---"]
    lines.extend(["  " + row for row in gpio_mem_dump])
    lines += ["", "--- 5. CALL STACK + LOCALS / SRAM GLOBALS ---"]
    for fr in snapshot["call_stack"]:
        lines.append(f"  {fr['frame']} {fr['func']} @ {fr['pc']}")
    for name, info in globals_sram.items():
        lines.append(f"  {name:<15s} ({info['type']:<20s}) @ {info['addr']} = {info['value']}")
    lines += ["", "--- 6. MMIO TRACE DATA (SELECTED BUS EVENTS) ---"]
    for tr in compact_trace[:20]:
        lines.append(
            f"  step={tr['step']:5d}  t={tr['t_ms']:8.4f} ms  PC={tr['pc']}  "
            f"{tr['op']}  {tr['reg']:<22s} ({tr['addr']}) = {tr['val']}"
        )

    report_text = "\n".join(lines) + "\n"
    with open(OUT_TXT, "w", encoding="utf-8") as f:
        f.write(report_text)
    print(report_text)


if __name__ == "__main__":
    main()
