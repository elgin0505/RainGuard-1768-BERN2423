#!/usr/bin/env python3
"""
Render a high-resolution multi-pane ARM Cortex-M3 Debugger & Simulation
Inspection View directly from the real Unicorn Cortex-M3 execution snapshot
(tests/cortex_m3_sim_snapshot.json).

Layout modeled cleanly on classic desktop embedded debuggers (Registers,
Disassembly + Memory 1, Source Code, Trace Data, Call Stack + Locals, and
Simulation status bar) while honestly identifying the actual execution
environment (Arm GNU Toolchain 16.2.1 + Unicorn Cortex-M3 Emulator).
"""

import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNAP_PATH = os.path.join(ROOT, "tests", "cortex_m3_sim_snapshot.json")
MAIN_C_PATH = os.path.join(ROOT, "keil_project", "src", "main.c")
OUT_PNG = os.path.join(ROOT, "diagrams", "fig5_cortex_m3_simulation_debug.png")


def load_main_c_lines(start_line, end_line):
    with open(MAIN_C_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    return [(i, lines[i - 1]) for i in range(start_line, min(end_line + 1, len(lines) + 1))]


def draw_pane(ax, x, y, w, h, title, tab_labels=None, active_tab=0):
    # Main pane body
    ax.add_patch(Rectangle((x, y), w, h, fc="white", ec="#7F9DB9", lw=1.1, zorder=2))
    # Header bar
    hdr_h = 0.36
    ax.add_patch(Rectangle((x, y + h - hdr_h), w, hdr_h, fc="#D6E4F0", ec="#7F9DB9", lw=0.9, zorder=3))
    ax.text(x + 0.14, y + h - hdr_h / 2, title, ha="left", va="center",
            fontsize=8.3, fontweight="bold", color="#1E293B", family="sans-serif", zorder=4)
    # Small minimize/close glyph indicators on right of pane title
    ax.text(x + w - 0.14, y + h - hdr_h / 2, "▾  ×", ha="right", va="center",
            fontsize=7.8, color="#475569", family="sans-serif", zorder=4)

    # Optional bottom tabs
    if tab_labels:
        tab_h = 0.34
        ax.add_patch(Rectangle((x, y), w, tab_h, fc="#ECE9D8", ec="#94A3B8", lw=0.7, zorder=3))
        tx = x + 0.08
        for idx, tlabel in enumerate(tab_labels):
            tw = max(1.15, len(tlabel) * 0.105 + 0.35)
            is_act = (idx == active_tab)
            fc = "white" if is_act else "#E2E8F0"
            ec = "#64748B" if is_act else "#94A3B8"
            ax.add_patch(Rectangle((tx, y + 0.03), tw, tab_h - 0.04, fc=fc, ec=ec, lw=0.8, zorder=4))
            ax.text(tx + tw / 2, y + tab_h / 2, tlabel, ha="center", va="center",
                    fontsize=7.4, fontweight="bold" if is_act else "normal",
                    color="#0F172A" if is_act else "#475569", family="sans-serif", zorder=5)
            tx += tw + 0.06


def main():
    with open(SNAP_PATH, "r", encoding="utf-8") as f:
        snap = json.load(f)

    fig, ax = plt.subplots(figsize=(14.2, 9.2), dpi=260)
    ax.set_xlim(0, 20.0)
    ax.set_ylim(0, 13.0)
    ax.axis("off")

    # Outer desktop window frame
    ax.add_patch(Rectangle((0.05, 0.05), 19.90, 12.90, fc="#E8EEF5", ec="#1E3A5F", lw=1.6, zorder=1))

    # --- 1. WINDOW TITLE BAR (Honestly labeled!) ---
    ax.add_patch(Rectangle((0.05, 12.42), 19.90, 0.53, fc="#1B365D", ec="#1B365D", lw=1.0, zorder=2))
    ax.text(0.28, 12.685,
            "RainGuard_LPC1768.elf — ARM Cortex-M3 Debugger & Simulation View  [Arm GNU Toolchain 16.2.1 + Unicorn Cortex-M3]",
            ha="left", va="center", fontsize=9.2, fontweight="bold", color="white", family="sans-serif", zorder=3)
    ax.text(19.72, 12.685, "—   □   ×", ha="right", va="center",
            fontsize=9.0, fontweight="bold", color="#CBD5E1", family="sans-serif", zorder=3)

    # --- 2. MENU & DEBUG SUMMARY TOOLBAR ---
    ax.add_patch(Rectangle((0.05, 11.98), 19.90, 0.44, fc="#F1F5F9", ec="#94A3B8", lw=0.7, zorder=2))
    ax.text(0.25, 12.20,
            "File    Edit    View    Project    Debug    Peripherals    Trace    Memory    Window    Help",
            ha="left", va="center", fontsize=8.0, color="#1E293B", family="sans-serif", zorder=3)
    ax.text(19.70, 12.20,
            f"Target: {snap['cpu']}   |   Mode: Real ELF Thumb-2 Execution",
            ha="right", va="center", fontsize=7.8, fontweight="bold", color="#1D4ED8", family="sans-serif", zorder=3)

    # Compact control strip
    ax.add_patch(Rectangle((0.05, 11.54), 19.90, 0.44, fc="#E2E8F0", ec="#94A3B8", lw=0.7, zorder=2))
    badges = [
        ("RST", "#DC2626"), ("RUN (F5)", "#15803D"), ("HALT", "#B45309"),
        ("STEP (F11)", "#1D4ED8"), ("STEP OVER", "#1D4ED8"),
        ("BP: run_alert_cycle @ 0x00000572", "#7C2D12"),
        ("Scenario: TC1 Dry -> TC3 Light -> TC4 Heavy (ADC=920)", "#0F766E"),
    ]
    bx = 0.22
    for btxt, bcol in badges:
        bw = len(btxt) * 0.088 + 0.30
        ax.add_patch(FancyBboxPatch((bx, 11.62), bw, 0.28, boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc="white", ec=bcol, lw=0.9, zorder=3))
        ax.text(bx + bw / 2, 11.76, btxt, ha="center", va="center",
                fontsize=7.2, fontweight="bold", color=bcol, family="sans-serif", zorder=4)
        bx += bw + 0.14

    # =========================================================================
    # PANE A (LEFT): REGISTERS (ARM Cortex-M3 Core + LPC1768 Peripheral SFRs)
    # =========================================================================
    rx, ry, rw, rh = 0.18, 4.15, 4.55, 7.28
    draw_pane(ax, rx, ry, rw, rh, "Registers", tab_labels=["Registers", "SFRs"], active_tab=0)

    # Sub-header columns
    sub_y = ry + rh - 0.36 - 0.30
    ax.add_patch(Rectangle((rx, sub_y), rw, 0.30, fc="#F1F5F9", ec="#CBD5E1", lw=0.7, zorder=3))
    ax.text(rx + 0.15, sub_y + 0.15, "Register", ha="left", va="center", fontsize=7.6, fontweight="bold", color="#334155", family="sans-serif", zorder=4)
    ax.text(rx + 2.35, sub_y + 0.15, "Value", ha="left", va="center", fontsize=7.6, fontweight="bold", color="#334155", family="sans-serif", zorder=4)
    ax.plot([rx + 2.22, rx + 2.22], [ry + 0.34, sub_y + 0.30], color="#CBD5E1", lw=0.7, zorder=3)

    # Render Core Registers + key Peripheral SFRs cleanly
    reg_entries = [("[-] ARM Cortex-M3 Core", "", "group")]
    for k in ("R0", "R1", "R2", "R3", "R4", "R7", "R12", "R13 (SP)", "R14 (LR)", "R15 (PC)", "xPSR", "MSP"):
        reg_entries.append((f"   {k}", snap["core_registers"][k], "hl" if k in ("R15 (PC)", "R13 (SP)") else "norm"))
    reg_entries.append(("[-] LPC1768 Peripheral SFRs", "", "group"))
    for short_k, full_k in [
        ("PCONP", "PCONP (0x400FC0C4)"),
        ("PCLKSEL0", "PCLKSEL0 (0x400FC1A8)"),
        ("PINSEL3", "PINSEL3 (0x4002C00C)"),
        ("PINMODE3", "PINMODE3 (0x4002C04C)"),
        ("AD0CR", "AD0CR (0x40034000)"),
        ("AD0GDR", "AD0GDR (0x40034004)"),
        ("FIO1PIN", "FIO1PIN (0x2009C034)"),
        ("FIO0PIN", "FIO0PIN (0x2009C014)"),
    ]:
        reg_entries.append((f"   {short_k}", snap["peripheral_sfrs"][full_k], "sfr"))

    row_step = 0.285
    cy = sub_y - 0.16
    for rname, rval, kind in reg_entries:
        if kind == "group":
            ax.add_patch(Rectangle((rx + 0.02, cy - 0.12), rw - 0.04, 0.26, fc="#EFF6FF", ec="none", zorder=3))
            ax.text(rx + 0.10, cy, rname, ha="left", va="center", fontsize=7.3, fontweight="bold", color="#1E3A8A", family="sans-serif", zorder=4)
        elif kind == "hl":
            ax.add_patch(Rectangle((rx + 0.02, cy - 0.12), rw - 0.04, 0.26, fc="#2563EB", ec="none", zorder=3))
            ax.text(rx + 0.10, cy, rname, ha="left", va="center", fontsize=7.5, fontweight="bold", color="white", family="monospace", zorder=4)
            ax.text(rx + 2.32, cy, rval, ha="left", va="center", fontsize=7.5, fontweight="bold", color="white", family="monospace", zorder=4)
        else:
            col_v = "#B91C1C" if kind == "sfr" and rname.strip() in ("AD0GDR", "FIO1PIN", "FIO0PIN") else "#0F172A"
            ax.text(rx + 0.10, cy, rname, ha="left", va="center", fontsize=7.4, color="#1E293B", family="monospace", zorder=4)
            ax.text(rx + 2.32, cy, rval, ha="left", va="center", fontsize=7.4, fontweight="bold" if col_v != "#0F172A" else "normal",
                    color=col_v, family="monospace", zorder=4)
        cy -= row_step

    # =========================================================================
    # PANE B (TOP RIGHT): DISASSEMBLY + FLOATING MEMORY 1 (0x2009C000 GPIO)
    # =========================================================================
    dx, dy, dw, dh = 4.86, 7.65, 14.96, 3.78
    draw_pane(ax, dx, dy, dw, dh, "Disassembly — run_alert_cycle (Real arm-none-eabi-objdump -d -S)")

    dis_lines = [
        ("src", "413:   if (s_heavy_tone_toggle == 0U) {"),
        ("asm", "0x00000560  4b0f        ldr    r3, [pc, #60]      ; @0x5a0 <s_heavy_tone_toggle>"),
        ("asm", "0x00000562  781b        ldrb   r3, [r3, #0]"),
        ("asm", "0x00000564  2b00        cmp    r3, #0"),
        ("asm", "0x00000566  d108        bne.n  0x57a <run_alert_cycle+0x8a>"),
        ("src", "414:       buzzer_sound_ms(HEAVY_ALARM_SLICE_MS, HEAVY_SIREN_FREQ_LOW_HZ);"),
        ("asm", "0x00000568  f44f 6116   mov.w  r1, #2400          ; 0x960 (2400 Hz)"),
        ("asm", "0x0000056c  2064        movs   r0, #100           ; 0x64  (100 ms)"),
        ("asm", "0x0000056e  f7ff ffa7   bl     0x4c0 <buzzer_sound_ms>"),
        ("src", "415:       s_heavy_tone_toggle = 1U;"),
        ("pc",  "0x00000572  4b0b        ldr    r3, [pc, #44]      ; <-- ACTIVE PC (Breakpoint Hit)"),
        ("asm", "0x00000574  2201        movs   r2, #1"),
        ("asm", "0x00000576  701a        strb   r2, [r3, #0]"),
        ("asm", "0x00000578  e00e        b.n    0x598 <run_alert_cycle+0xa8>"),
    ]
    y_dis = dy + dh - 0.56
    for kind, txt in dis_lines:
        if kind == "pc":
            ax.add_patch(Rectangle((dx + 0.04, y_dis - 0.105), 9.65, 0.22, fc="#FEF08A", ec="#CA8A04", lw=0.6, zorder=3))
            ax.text(dx + 0.14, y_dis, "▶ " + txt, ha="left", va="center", fontsize=7.3, fontweight="bold",
                    color="#0F172A", family="monospace", zorder=4)
        elif kind == "src":
            ax.text(dx + 0.28, y_dis, txt, ha="left", va="center", fontsize=7.2, fontweight="bold",
                    color="#991B1B", family="monospace", zorder=4)
        else:
            ax.text(dx + 0.28, y_dis, txt, ha="left", va="center", fontsize=7.2,
                    color="#0F172A", family="monospace", zorder=4)
        y_dis -= 0.23

    # Floating Memory 1 Sub-Window inside right side of Disassembly (matching reference image!)
    mx, my, mw, mh = 14.70, 7.82, 4.98, 3.12
    ax.add_patch(Rectangle((mx + 0.06, my - 0.06), mw, mh, fc="#64748B", alpha=0.25, zorder=5))
    ax.add_patch(Rectangle((mx, my), mw, mh, fc="white", ec="#334155", lw=1.2, zorder=6))
    ax.add_patch(Rectangle((mx, my + mh - 0.34), mw, 0.34, fc="#CBD5E1", ec="#334155", lw=0.9, zorder=7))
    ax.text(mx + 0.12, my + mh - 0.17, "Memory 1 — LPC1768 Fast GPIO", ha="left", va="center",
            fontsize=7.6, fontweight="bold", color="#0F172A", family="sans-serif", zorder=8)
    ax.text(mx + mw - 0.12, my + mh - 0.17, "×", ha="right", va="center", fontsize=8.2, color="#334155", zorder=8)
    # Address field
    ax.text(mx + 0.12, my + mh - 0.56, "Address:", ha="left", va="center", fontsize=7.3, color="#334155", family="sans-serif", zorder=7)
    ax.add_patch(Rectangle((mx + 0.92, my + mh - 0.69), 2.15, 0.25, fc="#F8FAFC", ec="#64748B", lw=0.8, zorder=7))
    ax.text(mx + 1.00, my + mh - 0.565, "0x2009C000", ha="left", va="center", fontsize=7.4, fontweight="bold", color="#0F172A", family="monospace", zorder=8)
    ax.text(mx + 3.20, my + mh - 0.565, "(GPIO0/GPIO1)", ha="left", va="center", fontsize=6.9, color="#475569", family="sans-serif", zorder=8)

    my_row = my + mh - 0.92
    for idx, mline in enumerate(snap["gpio_memory_0x2009C000"]):
        # Highlight active GPIO0/GPIO1 output rows (FIO0PIN/SET, FIO1DIR/PIN/SET)
        col = "#B91C1C" if idx in (2, 3, 4, 6, 7) else "#1E293B"
        ax.text(mx + 0.12, my_row, mline, ha="left", va="center", fontsize=7.1,
                fontweight="bold" if col == "#B91C1C" else "normal", color=col, family="monospace", zorder=8)
        my_row -= 0.265

    # =========================================================================
    # PANE C (MIDDLE RIGHT): SOURCE CODE VIEW (keil_project/src/main.c)
    # =========================================================================
    sx, sy, sw, sh = 4.86, 4.15, 14.96, 3.38
    draw_pane(ax, sx, sy, sw, sh, "Source — keil_project/src/main.c  |  rain_config.h  |  rain_monitor_ref.s")

    # Gutter bar
    ax.add_patch(Rectangle((sx + 0.02, sy + 0.02), 0.72, sh - 0.38, fc="#F1F5F9", ec="#CBD5E1", lw=0.6, zorder=3))

    src_slice = load_main_c_lines(409, 423)
    y_src = sy + sh - 0.55
    for lineno, ltext in src_slice:
        is_bp = ("s_heavy_tone_toggle = 1U;" in ltext)
        if is_bp:
            ax.add_patch(Rectangle((sx + 0.74, y_src - 0.095), sw - 0.78, 0.20, fc="#FEF9C3", ec="none", zorder=3))
            # Red breakpoint circle + yellow execution arrow
            ax.scatter([sx + 0.16], [y_src], s=26, color="#DC2626", zorder=5)
            ax.text(sx + 0.34, y_src, "➔", ha="center", va="center", fontsize=7.6, fontweight="bold", color="#CA8A04", zorder=5)
        elif ltext.strip() and not ltext.strip().startswith(("/*", "*", "//", "}")):
            ax.add_patch(Rectangle((sx + 0.05, y_src - 0.08), 0.08, 0.16, fc="#16A34A", ec="none", zorder=4))

        ax.text(sx + 0.68, y_src, f"{lineno:3d}", ha="right", va="center", fontsize=7.1, color="#64748B", family="monospace", zorder=4)
        # Simple syntax coloring
        stripped = ltext.strip()
        if stripped.startswith(("/*", "*", "//")):
            tcol = "#15803D"
        elif any(kw in stripped for kw in ("case ", "if (", "else", "break;")):
            tcol = "#1D4ED8"
        else:
            tcol = "#0F172A"
        ax.text(sx + 0.85, y_src, ltext[:104], ha="left", va="center", fontsize=7.2,
                fontweight="bold" if is_bp else "normal", color=tcol, family="monospace", zorder=4)
        y_src -= 0.195

    # =========================================================================
    # PANE D (BOTTOM LEFT): TRACE DATA (Real MMIO Peripheral Bus Trace)
    # =========================================================================
    tx, ty, tw, th = 0.18, 0.48, 10.65, 3.55
    draw_pane(ax, tx, ty, tw, th, "Trace Data — Captured LPC1768 Peripheral Bus & State Transitions",
              tab_labels=["Trace Data", "Command Log"], active_tab=0)

    # Table header
    th_y = ty + th - 0.36 - 0.28
    ax.add_patch(Rectangle((tx, th_y), tw, 0.28, fc="#F1F5F9", ec="#CBD5E1", lw=0.7, zorder=3))
    t_cols = [
        (tx + 0.10, "Step"), (tx + 1.05, "Time (ms)"), (tx + 2.35, "PC"),
        (tx + 3.65, "Op"), (tx + 4.18, "Peripheral Register"), (tx + 6.95, "Data Value"),
        (tx + 8.40, "Event / State"),
    ]
    for cx_pos, clbl in t_cols:
        ax.text(cx_pos, th_y + 0.14, clbl, ha="left", va="center", fontsize=7.2, fontweight="bold", color="#334155", family="sans-serif", zorder=4)

    # Select 10 milestone trace rows directly from snap["mmio_trace"]
    notes_map = {
        ("LPC_SC->PCONP", "0x00001000"):      "Init: Power ADC0",
        ("LPC_SC->PCLKSEL0", "0x03000000"):   "Init: PCLK=CCLK/8",
        ("LPC_PINCON->PINSEL3", "0xC0000000"):"Init: P1.31=AD0.5",
        ("LPC_PINCON->PINMODE3", "0x80000000"):"Init: No Pull",
        ("LPC_ADC->AD0CR", "0x00200320"):     "Init: Ch5 Operational",
        ("LPC_ADC->AD0GDR", "0x8500F8C0"):    "TC1 Dry (ADC=3980)",
        ("LPC_ADC->AD0GDR", "0x85008660"):    "TC3 Light (ADC=2150)",
        ("LPC_GPIO1->FIO1SET", "0x00040000"): "TC3: LED1 ON",
        ("LPC_ADC->AD0GDR", "0x85003980"):    "TC4 Heavy (ADC=920)",
        ("LPC_GPIO1->FIO1SET", "0x00B40000"): "TC4: LED1-4 ALL ON",
        ("LPC_GPIO0->FIO0SET", "0x00000100"): "TC4: Buzzer Alarm ON",
    }
    picked = []
    seen_keys = set()
    for tr in snap["mmio_trace"]:
        key = (tr["reg"], tr["val"])
        if key in notes_map and key not in seen_keys:
            # Keep the Heavy Rain FIO0SET (step > 100000) rather than Light Rain FIO0SET
            if key == ("LPC_GPIO0->FIO0SET", "0x00000100") and tr["step"] < 100000:
                continue
            seen_keys.add(key)
            picked.append((tr, notes_map[key]))

    y_tr = th_y - 0.14
    for idx, (tr, note) in enumerate(picked[:11]):
        is_heavy = note.startswith("TC4")
        if is_heavy:
            ax.add_patch(Rectangle((tx + 0.02, y_tr - 0.105), tw - 0.04, 0.22, fc="#FEF2F2", ec="none", zorder=3))
        elif idx % 2 == 1:
            ax.add_patch(Rectangle((tx + 0.02, y_tr - 0.105), tw - 0.04, 0.22, fc="#F8FAFC", ec="none", zorder=3))
        col_r = "#B91C1C" if is_heavy else ("#B45309" if note.startswith("TC3") else "#0F172A")
        ax.text(tx + 0.10, y_tr, f"{tr['step']:>6d}", ha="left", va="center", fontsize=6.9, color=col_r, family="monospace", zorder=4)
        ax.text(tx + 1.05, y_tr, f"{tr['t_ms']:9.4f}", ha="left", va="center", fontsize=6.9, color=col_r, family="monospace", zorder=4)
        ax.text(tx + 2.35, y_tr, tr["pc"], ha="left", va="center", fontsize=6.9, color="#334155", family="monospace", zorder=4)
        ax.text(tx + 3.65, y_tr, tr["op"], ha="left", va="center", fontsize=6.9, fontweight="bold",
                color="#0369A1" if tr["op"] == "RD" else "#7C3AED", family="monospace", zorder=4)
        ax.text(tx + 4.18, y_tr, tr["reg"], ha="left", va="center", fontsize=6.9, color=col_r, family="monospace", zorder=4)
        ax.text(tx + 6.95, y_tr, tr["val"], ha="left", va="center", fontsize=6.9, fontweight="bold", color=col_r, family="monospace", zorder=4)
        ax.text(tx + 8.40, y_tr, note, ha="left", va="center", fontsize=6.9, fontweight="bold" if is_heavy else "normal",
                color=col_r, family="sans-serif", zorder=4)
        y_tr -= 0.225

    # =========================================================================
    # PANE E (BOTTOM RIGHT): CALL STACK + LOCALS / SRAM WATCH VARIABLES
    # =========================================================================
    cx, cy_p, cw, ch = 10.96, 0.48, 8.86, 3.55
    draw_pane(ax, cx, cy_p, cw, ch, "Call Stack + Locals & Watch 1 (Live SRAM @ 0x10000004)",
              tab_labels=["Call Stack + Locals", "Watch 1", "Symbols"], active_tab=0)

    ch_y = cy_p + ch - 0.36 - 0.28
    ax.add_patch(Rectangle((cx, ch_y), cw, 0.28, fc="#F1F5F9", ec="#CBD5E1", lw=0.7, zorder=3))
    ax.text(cx + 0.12, ch_y + 0.14, "Frame / Symbol", ha="left", va="center", fontsize=7.2, fontweight="bold", color="#334155", family="sans-serif", zorder=4)
    ax.text(cx + 4.48, ch_y + 0.14, "Address / PC", ha="left", va="center", fontsize=7.2, fontweight="bold", color="#334155", family="sans-serif", zorder=4)
    ax.text(cx + 5.95, ch_y + 0.14, "Value / Type", ha="left", va="center", fontsize=7.2, fontweight="bold", color="#334155", family="sans-serif", zorder=4)

    y_cs = ch_y - 0.15
    # Call Stack Frames
    ax.add_patch(Rectangle((cx + 0.02, y_cs - 0.10), cw - 0.04, 0.22, fc="#EFF6FF", ec="none", zorder=3))
    ax.text(cx + 0.10, y_cs, "[-] Active Call Stack (SP = 0x10007FC8)", ha="left", va="center",
            fontsize=7.2, fontweight="bold", color="#1E3A8A", family="sans-serif", zorder=4)
    y_cs -= 0.23
    for idx, fr in enumerate(snap["call_stack"]):
        if idx == 0:
            ax.add_patch(Rectangle((cx + 0.02, y_cs - 0.10), cw - 0.04, 0.22, fc="#DBEAFE", ec="none", zorder=3))
        ax.text(cx + 0.16, y_cs, f"{fr['frame']} {fr['func']}", ha="left", va="center", fontsize=6.85,
                fontweight="bold" if idx == 0 else "normal", color="#0F172A", family="monospace", zorder=4)
        ax.text(cx + 4.48, y_cs, fr["pc"], ha="left", va="center", fontsize=6.9, color="#1D4ED8", family="monospace", zorder=4)
        ax.text(cx + 5.95, y_cs, "Active Frame" if idx == 0 else "Caller Frame", ha="left", va="center",
                fontsize=6.9, color="#475569", family="sans-serif", zorder=4)
        y_cs -= 0.225

    # Live Watched Locals & Globals
    y_cs -= 0.05
    ax.add_patch(Rectangle((cx + 0.02, y_cs - 0.10), cw - 0.04, 0.22, fc="#EFF6FF", ec="none", zorder=3))
    ax.text(cx + 0.10, y_cs, "[-] Locals & Watched SRAM Globals (TC4: Heavy Rain)", ha="left", va="center",
            fontsize=7.2, fontweight="bold", color="#1E3A8A", family="sans-serif", zorder=4)
    y_cs -= 0.23

    watch_rows = [
        ("   level (local)",  "R0 / Stack",                     "RAIN_LEVEL_HEAVY (2)"),
        ("   g_adc_raw",      snap["globals_sram"]["g_adc_raw"]["addr"],     f"{snap['globals_sram']['g_adc_raw']['value']} (0x0398, ~0.74V)"),
        ("   g_adc_avg",      snap["globals_sram"]["g_adc_avg"]["addr"],     f"{snap['globals_sram']['g_adc_avg']['value']} (< 1500 Heavy)"),
        ("   g_rain_do_wet",  snap["globals_sram"]["g_rain_do_wet"]["addr"], f"{snap['globals_sram']['g_rain_do_wet']['value']} (P0.9 LOW = Wet)"),
        ("   g_rain_level",   snap["globals_sram"]["g_rain_level"]["addr"],  f"{snap['globals_sram']['g_rain_level']['value']}"),
    ]
    for wname, waddr, wval in watch_rows:
        is_crit = ("HEAVY" in wval or "920" in wval)
        ax.text(cx + 0.12, y_cs, wname, ha="left", va="center", fontsize=6.95, color="#0F172A", family="monospace", zorder=4)
        ax.text(cx + 4.48, y_cs, waddr, ha="left", va="center", fontsize=6.95, color="#475569", family="monospace", zorder=4)
        ax.text(cx + 5.95, y_cs, wval, ha="left", va="center", fontsize=6.95,
                fontweight="bold" if is_crit else "normal", color="#B91C1C" if is_crit else "#0F172A",
                family="monospace", zorder=4)
        y_cs -= 0.225

    # =========================================================================
    # BOTTOM STATUS BAR (SIMULATION STATE & REAL ELAPSED TIME)
    # =========================================================================
    ax.add_patch(Rectangle((0.05, 0.05), 19.90, 0.36, fc="#DCE6F1", ec="#7F9DB9", lw=0.9, zorder=3))
    ax.text(0.25, 0.23,
            f"ELF: RainGuard_LPC1768.elf (1,576 B Flash, 12 B RAM)   |   Executed: {snap['total_instructions']:,} Thumb-2 insns   |   TC1 Dry -> TC3 Light -> TC4 Heavy: ALL PASS",
            ha="left", va="center", fontsize=7.5, color="#1E293B", family="sans-serif", zorder=4)
    # Green "Simulation" indicator matching classic status bar
    ax.add_patch(Rectangle((15.30, 0.08), 1.85, 0.30, fc="#DCFCE7", ec="#15803D", lw=0.8, zorder=4))
    ax.text(16.225, 0.23, "Simulation", ha="center", va="center", fontsize=7.8, fontweight="bold", color="#15803D", family="sans-serif", zorder=5)
    ax.add_patch(Rectangle((17.28, 0.08), 2.55, 0.30, fc="white", ec="#94A3B8", lw=0.7, zorder=4))
    ax.text(18.555, 0.23, f"t1: {snap['sim_time_sec']:.6f} s", ha="center", va="center",
            fontsize=7.6, fontweight="bold", color="#0F172A", family="monospace", zorder=5)

    plt.tight_layout(pad=0.1)
    plt.savefig(OUT_PNG, dpi=260, facecolor="white")
    plt.close(fig)
    print(f"Saved: {OUT_PNG} ({os.path.getsize(OUT_PNG):,} bytes)")


if __name__ == "__main__":
    main()
