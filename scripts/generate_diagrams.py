#!/usr/bin/env python3
"""
Generate publication-grade 300-DPI engineering diagrams for RainGuard-1768
(BERN 2423 Microprocessor Technology, UTeM FTKEK).
"""

import os
import shutil
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon, Circle, Rectangle, FancyArrowPatch
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIAG_DIR = os.path.join(ROOT, "diagrams")
os.makedirs(DIAG_DIR, exist_ok=True)

# Use serif font cleanly matching Times New Roman academic paper styling
plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif", "Georgia"]
plt.rcParams["mathtext.fontset"] = "stix"

NAVY = "#1B365D"
BLUE = "#2B5B84"
LIGHT_BLUE = "#EBF3FA"
TEAL = "#0E7490"
LIGHT_TEAL = "#ECFEFF"
AMBER = "#B45309"
LIGHT_AMBER = "#FEF3C7"
RED = "#B91C1C"
LIGHT_RED = "#FEE2E2"
GREEN = "#15803D"
LIGHT_GREEN = "#DCFCE7"
SLATE = "#334155"
LIGHT_GRAY = "#F8FAFC"
BORDER_GRAY = "#64748B"


def draw_box(ax, x, y, w, h, title, subtitle="", fc=LIGHT_BLUE, ec=NAVY,
             title_size=10.5, sub_size=8.5, title_color="#0F172A", lw=1.6, radius=0.18):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle=f"round,pad=0.05,rounding_size={radius}",
        facecolor=fc, edgecolor=ec, linewidth=lw, zorder=3
    )
    ax.add_patch(box)
    if subtitle:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4)
        ax.text(x + w / 2, y + h * 0.30, subtitle, ha="center", va="center",
                fontsize=sub_size, color=SLATE, zorder=4, linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center",
                fontsize=title_size, fontweight="bold", color=title_color, zorder=4, linespacing=1.25)


def arrow(ax, x1, y1, x2, y2, label="", color=SLATE, lw=1.6, label_offset=(0, 0.22),
          rad=0.0, fontsize=8.2, label_color=None):
    arr = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle="-|>,head_length=7,head_width=4.2",
        color=color, linewidth=lw,
        connectionstyle=f"arc3,rad={rad}", zorder=5
    )
    ax.add_patch(arr)
    if label:
        mx = (x1 + x2) / 2 + label_offset[0]
        my = (y1 + y2) / 2 + label_offset[1]
        ax.text(mx, my, label, ha="center", va="center", fontsize=fontsize,
                fontweight="bold", color=label_color or color,
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.92),
                zorder=6)


def make_fig1_block_diagram():
    fig, ax = plt.subplots(figsize=(12.2, 5.8), dpi=300)
    ax.set_xlim(0, 17.6)
    ax.set_ylim(0, 8.4)
    ax.axis("off")

    # Background stage zones with generous inter-zone spacing for crisp labels
    zones = [
        (0.25, 0.45, 4.55, 6.95, "INPUT SENSING SUBSYSTEM", LIGHT_TEAL, TEAL),
        (6.20, 0.45, 5.10, 6.95, "PROCESSING & CONTROL CORE", LIGHT_BLUE, NAVY),
        (12.75, 0.45, 4.60, 6.95, "MULTI-STAGE ALERT OUTPUTS", LIGHT_AMBER, AMBER),
    ]
    for zx, zy, zw, zh, ztitle, zfc, zec in zones:
        rect = FancyBboxPatch((zx, zy), zw, zh, boxstyle="round,pad=0.05,rounding_size=0.2",
                              fc=zfc, ec=zec, lw=1.2, ls="--", alpha=0.45, zorder=1)
        ax.add_patch(rect)
        ax.text(zx + zw / 2, zy + zh - 0.30, ztitle, ha="center", va="center",
                fontsize=9.2, fontweight="bold", color=zec, zorder=2)

    ax.text(8.8, 7.95, "RainGuard-1768 System Block Diagram (mbed NXP LPC1768)",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)

    # Power Supply block
    draw_box(ax, 6.50, 5.80, 4.50, 0.95,
             "USB 5V Input -> Onboard 3.3V Regulator",
             "VOUT (Pin 40, +3.3V Safe) & Common GND (Pin 1)",
             fc="#F1F5F9", ec=SLATE, title_size=9.4, sub_size=7.9)

    # Input blocks
    draw_box(ax, 0.50, 4.55, 4.05, 1.35,
             "MH-RD Raindrop Sensing Plate",
             "Nickel-Plated Interdigitated Traces\nResistance Drops as Water Accumulates",
             fc="white", ec=TEAL, title_size=9.8, sub_size=8.0)

    draw_box(ax, 0.50, 1.25, 4.05, 2.15,
             "LM393 Signal Conditioning Board",
             "Powered at +3.3V (VOUT Pin 40)\nAO: Analog Voltage (0 - 3.3V)\nDO: Active-LOW Digital Comparator",
             fc="white", ec=TEAL, title_size=9.8, sub_size=8.0)

    # MCU Core block
    draw_box(ax, 6.45, 1.15, 4.60, 4.00,
             "mbed NXP LPC1768\n(ARM Cortex-M3 @ 96-100 MHz)",
             "", fc="white", ec=NAVY, title_size=10.3)
    ax.texts[-1].set_position((6.45 + 4.60 / 2, 4.68))

    # Internal MCU sub-blocks
    draw_box(ax, 6.68, 3.15, 1.98, 0.98, "12-Bit ADC0", "Ch 5 (AD0.5)\nP1.31 / p20",
             fc=LIGHT_BLUE, ec=BLUE, title_size=8.7, sub_size=7.6, radius=0.12)
    draw_box(ax, 8.85, 3.15, 1.98, 0.98, "Fast GPIO0", "DO In: P0.9 (p5)\nBuzz Out: P0.8 (p6)",
             fc=LIGHT_BLUE, ec=BLUE, title_size=8.7, sub_size=7.6, radius=0.12)
    draw_box(ax, 6.68, 1.45, 1.98, 1.20, "Classification &\nHysteresis Engine", "8-Sample Avg\nDry / Light / Heavy",
             fc="#EEF2FF", ec="#3730A3", title_size=8.4, sub_size=7.4, radius=0.12)
    draw_box(ax, 8.85, 1.45, 1.98, 1.20, "Fast GPIO1 &\nSysTick Timer", "LED1-LED4 Output\nExact Tone Delays",
             fc="#EEF2FF", ec="#3730A3", title_size=8.4, sub_size=7.4, radius=0.12)

    # Output blocks
    draw_box(ax, 13.00, 4.25, 4.10, 1.85,
             "Onboard Status LEDs (Port 1)",
             "LED1 (P1.18), LED2 (P1.20),\nLED3 (P1.21), LED4 (P1.23)\nDry: OFF | Light: LED1 | Heavy: ALL",
             fc="white", ec=GREEN, title_size=9.7, sub_size=8.0)

    draw_box(ax, 13.00, 1.25, 4.10, 2.15,
             "2-Pin Acoustic Buzzer (P0.8 / p6)",
             "Active (DC HIGH) or Passive (2-3.2 kHz)\nDry: Silent\nLight: Slow Beep (200ms / 800ms)\nHeavy: Fast Continuous Alarm",
             fc="white", ec=RED, title_size=9.7, sub_size=7.9)

    # Arrows
    arrow(ax, 2.52, 4.55, 2.52, 3.45, "2-Wire\nResistance", color=TEAL, label_offset=(0.75, 0.0), fontsize=7.8)

    # 3.3V power cleanly routed from regulator to LM393 board and MCU
    ax.plot([6.50, 5.12, 5.12], [6.28, 6.28, 3.22], color=RED, lw=1.7, zorder=4)
    arrow(ax, 5.12, 3.22, 4.60, 3.22, "", color=RED, lw=1.7)
    ax.text(5.35, 6.52, "+3.3V VOUT\n(Safe Power)", ha="center", va="bottom", fontsize=7.8,
            fontweight="bold", color=RED, bbox=dict(fc="white", ec="none", pad=1.0), zorder=6)
    arrow(ax, 8.75, 5.80, 8.75, 5.18, "3.3V Core", color=RED, label_offset=(0.68, 0.0), fontsize=7.8)

    # Horizontal AO and DO arrows cleanly centered in gap (x = 4.60 to 6.45)
    arrow(ax, 4.60, 2.38, 6.45, 2.38, "AO (0-3.3V)\np20 / AD0.5", color=BLUE, label_offset=(0.18, 0.42), fontsize=7.7)
    arrow(ax, 4.60, 1.58, 6.45, 1.58, "DO (Active-LOW)\np5 / P0.9", color=TEAL, label_offset=(0.05, -0.44), fontsize=7.7)

    # Internal MCU arrows
    arrow(ax, 7.67, 3.15, 7.67, 2.68, "", color=NAVY, lw=1.2)
    arrow(ax, 8.68, 2.05, 8.85, 2.05, "", color=NAVY, lw=1.2)
    arrow(ax, 9.84, 2.68, 9.84, 3.15, "", color=NAVY, lw=1.2)

    # Horizontal Output arrows cleanly centered in gap (x = 11.08 to 13.00)
    arrow(ax, 11.08, 4.65, 13.00, 4.65, "FIO1SET/CLR\nLED1-LED4", color=GREEN, label_offset=(0.0, 0.42), fontsize=7.8)
    arrow(ax, 11.08, 2.30, 13.00, 2.30, "FIO0SET/CLR\np6 / P0.8", color=RED, label_offset=(0.0, -0.44), fontsize=7.8)

    plt.tight_layout(pad=0.3)
    out = os.path.join(DIAG_DIR, "fig1_system_block_diagram.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def make_fig2_circuit_schematic():
    fig, ax = plt.subplots(figsize=(12.2, 6.8), dpi=300)
    ax.set_xlim(0, 18.6)
    ax.set_ylim(0, 10.6)
    ax.axis("off")

    ax.text(9.3, 10.18, "RainGuard-1768 Hardware Schematic & 3.3V Safe Wiring Diagram",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)
    ax.text(9.3, 9.72, "NXP mbed LPC1768 (DIP-40) Interfaced with MH-RD Raindrop Module (LM393) & 2-Pin Buzzer on MB-102 Breadboard",
            ha="center", va="center", fontsize=9.2, style="italic", color=SLATE)

    # --- 1. MH-RD Sensing Plate (Left Top) ---
    plate = FancyBboxPatch((0.5, 5.45), 3.1, 3.15, boxstyle="round,pad=0.05,rounding_size=0.12",
                           fc="#1E293B", ec="#0F172A", lw=1.8, zorder=3)
    ax.add_patch(plate)
    ax.text(2.05, 8.28, "MH-RD Sensing Plate", ha="center", va="center",
            fontsize=9.0, fontweight="bold", color="#F8FAFC", zorder=4)
    for i in range(7):
        tx = 0.85 + i * 0.38
        if i % 2 == 0:
            ax.plot([tx, tx], [5.95, 7.85], color="#D97706", lw=3.0, zorder=4)
            ax.plot([tx, 3.15], [7.85, 7.85], color="#D97706", lw=1.4, zorder=4)
        else:
            ax.plot([tx, tx], [5.78, 7.60], color="#F59E0B", lw=3.0, zorder=4)
            ax.plot([0.85, tx], [5.78, 5.78], color="#F59E0B", lw=1.4, zorder=4)
    ax.text(2.05, 5.60, "2-Pin Header (Non-Polarized)", ha="center", va="center",
            fontsize=7.3, color="#CBD5E1", zorder=4)

    # --- 2. Blue LM393 Comparator Module (Left Bottom) ---
    lm = FancyBboxPatch((0.5, 1.45), 3.4, 2.85, boxstyle="round,pad=0.05,rounding_size=0.12",
                        fc="#1D4ED8", ec="#1E3A8A", lw=1.8, zorder=3)
    ax.add_patch(lm)
    ax.text(2.2, 4.00, "LM393 Comparator Module", ha="center", va="center",
            fontsize=9.0, fontweight="bold", color="white", zorder=4)
    pot = Rectangle((1.05, 2.55), 0.75, 0.75, fc="#38BDF8", ec="white", lw=1.0, zorder=4)
    ax.add_patch(pot)
    ax.add_patch(Circle((1.425, 2.925), 0.22, fc="#E0F2FE", ec="#0284C7", lw=1.0, zorder=5))
    ax.text(1.425, 2.22, "10k Trim\n(DO Thresh)", ha="center", va="center", fontsize=6.8, color="#E0F2FE", zorder=4)
    ax.add_patch(Rectangle((2.0, 2.55), 0.55, 0.70, fc="#0F172A", ec="#94A3B8", lw=0.9, zorder=4))
    ax.text(2.275, 2.90, "LM\n393", ha="center", va="center", fontsize=6.5, color="white", fontweight="bold", zorder=5)

    lm_pins = [("VCC", 3.55), ("GND", 3.00), ("DO", 2.45), ("AO", 1.90)]
    for pname, py in lm_pins:
        ax.add_patch(Circle((3.90, py), 0.08, fc="#FACC15", ec="#0F172A", lw=0.9, zorder=5))
        ax.text(3.74, py, pname, ha="right", va="center", fontsize=8.0, fontweight="bold", color="white", zorder=5)

    # Connect plate to LM393
    ax.plot([1.55, 1.55], [5.45, 4.30], color="#7C3AED", lw=2.2, zorder=2)
    ax.plot([2.55, 2.55], [5.45, 4.30], color="#475569", lw=2.2, zorder=2)
    ax.text(2.05, 4.88, "2-Pin F-F\nJumper", ha="center", va="center", fontsize=7.6,
            fontweight="bold", color=SLATE, bbox=dict(fc="white", ec="none", pad=1.2))

    # --- 3. mbed NXP LPC1768 DIP-40 Module (Center - wider for clean internal layout) ---
    mx, my, mw, mh = 7.3, 1.35, 5.2, 7.25
    mbed = FancyBboxPatch((mx, my), mw, mh, boxstyle="round,pad=0.05,rounding_size=0.15",
                          fc="#14532D", ec="#052E16", lw=2.0, zorder=3)
    ax.add_patch(mbed)
    ax.add_patch(Rectangle((mx + 2.0, my + mh - 0.52), 1.2, 0.62, fc="#CBD5E1", ec="#475569", lw=1.2, zorder=4))
    ax.text(mx + 2.6, my + mh - 0.21, "Mini-USB", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#0F172A", zorder=5)

    # LPC1768 chip neatly centered with plenty of margin from left/right pin text
    ax.add_patch(Rectangle((mx + 2.15, my + 2.85), 1.85, 2.05, fc="#0F172A", ec="#94A3B8", lw=1.2, zorder=4))
    ax.text(mx + 3.075, my + 3.88, "NXP\nLPC1768\nARM\nCortex-M3", ha="center", va="center",
            fontsize=8.8, fontweight="bold", color="white", zorder=5, linespacing=1.2)
    ax.text(mx + 2.6, my + 6.08, "mbed LPC1768 (DIP-40)", ha="center", va="center",
            fontsize=8.8, fontweight="bold", color="#BBF7D0", zorder=4)

    # 4 Onboard LEDs cleanly at bottom of mbed
    led_labels = ["LED1\nP1.18", "LED2\nP1.20", "LED3\nP1.21", "LED4\nP1.23"]
    for idx, ll in enumerate(led_labels):
        lx = mx + 0.78 + idx * 1.21
        ax.add_patch(Rectangle((lx - 0.22, my + 0.85), 0.44, 0.30, fc="#38BDF8", ec="white", lw=1.0, zorder=5))
        ax.text(lx, my + 0.43, ll, ha="center", va="center", fontsize=7.1, fontweight="bold", color="#E0F2FE", zorder=5)

    # Left-side mbed pins cleanly separated above LED row
    left_pins = [
        ("Pin 1: GND", 7.65),
        ("p5 (P0.9 / DI)", 6.20),
        ("p6 (P0.8 / DO)", 5.00),
        ("p20 (P1.31 / AD0.5)", 3.55),
    ]
    for label, py in left_pins:
        ax.add_patch(Circle((mx, py), 0.11, fc="#FACC15", ec="#0F172A", lw=1.0, zorder=6))
        ax.text(mx + 0.20, py, label, ha="left", va="center", fontsize=8.0, fontweight="bold", color="white", zorder=5)

    # Right-side mbed pins
    right_pins = [
        ("Pin 40: VOUT (+3.3V)", 7.65),
        ("Pin 39: VU (5V - UNUSED)", 6.80),
    ]
    for label, py in right_pins:
        is40 = "40" in label
        ax.add_patch(Circle((mx + mw, py), 0.11, fc="#FACC15" if is40 else "#64748B", ec="#0F172A", lw=1.0, zorder=6))
        ax.text(mx + mw - 0.20, py, label, ha="right", va="center", fontsize=7.8,
                fontweight="bold" if is40 else "normal",
                color="#FEF08A" if is40 else "#94A3B8", zorder=5)

    # --- 4. 2-Pin Buzzer & Safety Callout (Right) ---
    bx, by = 15.65, 4.70
    ax.add_patch(Circle((bx, by), 1.15, fc="#1E293B", ec="#0F172A", lw=2.0, zorder=3))
    ax.add_patch(Circle((bx, by), 0.34, fc="#475569", ec="#94A3B8", lw=1.2, zorder=4))
    ax.text(bx, by + 0.65, "2-Pin Buzzer", ha="center", va="center", fontsize=8.8, fontweight="bold", color="white", zorder=5)
    ax.text(bx, by - 0.68, "(Active or Passive)", ha="center", va="center", fontsize=7.3, color="#CBD5E1", zorder=5)
    ax.add_patch(Circle((bx - 1.15, by + 0.35), 0.09, fc="#EF4444", ec="#0F172A", lw=1.0, zorder=6))
    ax.text(bx - 0.90, by + 0.35, "+ (Long)", ha="left", va="center", fontsize=7.8, fontweight="bold", color="#FCA5A5", zorder=5)
    ax.add_patch(Circle((bx - 1.15, by - 0.45), 0.09, fc="#94A3B8", ec="#0F172A", lw=1.0, zorder=6))
    ax.text(bx - 0.90, by - 0.45, "- (Short)", ha="left", va="center", fontsize=7.8, fontweight="bold", color="#CBD5E1", zorder=5)

    draw_box(ax, 13.55, 1.05, 4.75, 2.00,
             "3.3V ADC Protection Note",
             "• LM393 VCC MUST use VOUT (+3.3V)\n• Guarantees AO <= 3.3V (VDDA limit)\n• Prevents AD0.5 saturation/damage\n• Common GND shared across MB-102",
             fc=LIGHT_RED, ec=RED, title_size=9.2, sub_size=7.8, title_color=RED, radius=0.14)

    # --- 5. Wire Routing ---
    # VOUT (+3.3V) from Pin 40 -> routed neatly over top to LM393 VCC
    ax.plot([mx + mw, 13.25, 13.25, 5.00, 5.00, 3.90],
            [7.65, 7.65, 9.05, 9.05, 3.55, 3.55], color="#DC2626", lw=2.3, zorder=2)
    ax.text(9.15, 9.15, "+3.3V Regulated Power Rail (VOUT Pin 40 -> LM393 VCC)",
            ha="center", va="bottom", fontsize=8.1, fontweight="bold", color="#DC2626")

    # GND (Pin 1) -> LM393 GND & Buzzer '-'
    ax.plot([mx, 5.55, 5.55, 3.90], [7.65, 7.65, 3.00, 3.00], color="#0F172A", lw=2.3, zorder=2)
    ax.text(5.55, 7.82, "GND Rail", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#0F172A")
    ax.plot([5.55, 5.55, 13.20, 13.20, bx - 1.15], [3.00, 0.55, 0.55, by - 0.45, by - 0.45],
            color="#0F172A", lw=2.1, zorder=2)
    ax.scatter([5.55], [3.00], s=32, color="#0F172A", zorder=6)
    ax.text(9.40, 0.32, "Common GND Return (MB-102 Breadboard Ground Bus)",
            ha="center", va="center", fontsize=8.0, fontweight="bold", color="#0F172A")

    # LM393 DO -> mbed p5 (P0.9)
    ax.plot([3.90, 6.05, 6.05, mx], [2.45, 2.45, 6.20, 6.20], color="#0E7490", lw=2.3, zorder=2)
    ax.text(6.15, 6.38, "DO (Digital Active-LOW)", ha="right", va="bottom", fontsize=7.8, fontweight="bold", color="#0E7490",
            bbox=dict(fc="white", ec="none", pad=1.0))

    # LM393 AO -> mbed p20 (P1.31 / AD0.5)
    ax.plot([3.90, 6.50, 6.50, mx], [1.90, 1.90, 3.55, 3.55], color="#2563EB", lw=2.5, zorder=2)
    ax.text(5.35, 1.66, "AO (Analog 0-3.3V -> AD0.5)", ha="center", va="top", fontsize=8.0, fontweight="bold", color="#2563EB",
            bbox=dict(fc="white", ec="none", pad=1.0))

    # mbed p6 (P0.8) -> Buzzer '+'
    ax.plot([mx, 6.85, 6.85, 12.88, 12.88, bx - 1.15],
            [5.00, 5.00, 0.92, 0.92, by + 0.35, by + 0.35], color="#EA580C", lw=2.4, zorder=2)
    ax.text(13.65, 5.20, "p6 (P0.8)\nBuzzer Drive", ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#C2410C",
            bbox=dict(fc="white", ec="none", pad=1.0))

    plt.tight_layout(pad=0.25)
    out = os.path.join(DIAG_DIR, "fig2_circuit_schematic.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def make_fig3_flowchart():
    fig, ax = plt.subplots(figsize=(10.5, 11.8), dpi=300)
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 16.5)
    ax.axis("off")

    ax.text(7.0, 16.05, "RainGuard-1768 Bare-Metal Firmware Execution Flowchart",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=NAVY)

    def oval(cx, cy, w, h, text, fc=NAVY, tc="white"):
        p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                           boxstyle="round,pad=0.04,rounding_size=0.45",
                           fc=fc, ec=NAVY, lw=1.6, zorder=3)
        ax.add_patch(p)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=10.5, fontweight="bold", color=tc, zorder=4)

    def rect(cx, cy, w, h, text, fc=LIGHT_BLUE, ec=NAVY, tc="#0F172A", fs=9.2):
        p = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h,
                           boxstyle="round,pad=0.04,rounding_size=0.10",
                           fc=fc, ec=ec, lw=1.5, zorder=3)
        ax.add_patch(p)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color=tc, zorder=4, linespacing=1.28)

    def io_box(cx, cy, w, h, text, fc=LIGHT_TEAL, ec=TEAL, fs=9.0):
        skew = 0.35
        pts = [(cx - w / 2 + skew, cy + h / 2),
               (cx + w / 2 + skew, cy + h / 2),
               (cx + w / 2 - skew, cy - h / 2),
               (cx - w / 2 - skew, cy - h / 2)]
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.5, zorder=3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color="#0F172A", zorder=4, linespacing=1.25)

    def diamond(cx, cy, w, h, text, fc=LIGHT_AMBER, ec=AMBER, fs=9.0):
        pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
        ax.add_patch(Polygon(pts, closed=True, fc=fc, ec=ec, lw=1.6, zorder=3))
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color="#0F172A", zorder=4, linespacing=1.2)

    cx = 7.0
    oval(cx, 15.15, 2.8, 0.72, "START")
    rect(cx, 13.80, 6.8, 1.05,
         "System & GPIO Initialization (gpio_init)\nSystemCoreClockUpdate(); PINSEL0/3 = GPIO; FIO0DIR/1DIR;\nFIO0MASK/1MASK = 0; Buzzer & LED1-LED4 OFF")
    rect(cx, 12.15, 6.8, 1.25,
         "ADC0 Channel 5 Configuration (adc0_ch5_init)\nPCONP |= PCADC (bit 12); PCLKSEL0[25:24] = 11 (CCLK/8);\nPINSEL3[31:30] = 11 (AD0.5); PINMODE3[31:30] = 10 (No Pull);\nAD0CR = 0x00200320 (SEL=CH5, CLKDIV=3, PDN=1)")
    rect(cx, 10.65, 5.4, 0.75,
         "Power-On Self-Test (POST): LED1-LED4 ON (250 ms) -> OFF", fc="#EEF2FF", ec="#3730A3", fs=8.8)

    io_box(cx, 9.15, 6.8, 1.15,
           "Acquire Sensor Inputs (8-Sample Moving Average)\nTrigger AD0CR START=001 -> Poll AD0GDR DONE (bit 31)\nExtract RESULT = (AD0GDR >> 4) & 0xFFF; Read DO (FIO0PIN bit 9)")

    diamond(cx, 7.10, 4.8, 1.65, "Heavy Rain?\nADC_avg < 1500\n(Hyst exit >= 1600)")
    diamond(cx, 4.45, 4.8, 1.65, "Light Rain?\nADC_avg < 3000\n(Hyst exit >= 3100)")

    # Three Level Action Blocks
    rect(11.45, 7.10, 3.9, 1.65,
         "LEVEL 2: HEAVY RAIN\n(Critical Alert)\nLED1-LED4 ALL ON\nBuzzer: Fast Continuous\nAlarm / Dual-Tone Siren",
         fc=LIGHT_RED, ec=RED, tc=RED, fs=8.8)
    rect(11.45, 4.45, 3.9, 1.65,
         "LEVEL 1: LIGHT RAIN\n(Warning Alert)\nLED1 ON, LED2-LED4 OFF\nBuzzer: Slow Beep\n(200 ms ON / 800 ms OFF)",
         fc=LIGHT_AMBER, ec=AMBER, tc=AMBER, fs=8.8)
    rect(cx, 1.95, 5.4, 1.35,
         "LEVEL 0: DRY (NO RAIN)\nLED1-LED4 ALL OFF (FIO1CLR = 0x00B40000)\nBuzzer OFF (FIO0CLR = 0x00000100)\nSysTick Wait 100 ms",
         fc=LIGHT_GREEN, ec=GREEN, tc=GREEN, fs=8.9)

    # Vertical main spine arrows
    arrow(ax, cx, 14.79, cx, 14.34)
    arrow(ax, cx, 13.27, cx, 12.79)
    arrow(ax, cx, 11.52, cx, 11.04)
    arrow(ax, cx, 10.27, cx, 9.74)
    arrow(ax, cx, 8.57, cx, 7.94)
    arrow(ax, cx, 6.27, cx, 5.29, "NO", label_offset=(-0.42, 0.0), color=SLATE)
    arrow(ax, cx, 3.62, cx, 2.64, "NO", label_offset=(-0.42, 0.0), color=GREEN)

    # YES branches to Heavy and Light
    arrow(ax, cx + 2.40, 7.10, 9.50, 7.10, "YES", color=RED, label_offset=(0.0, 0.25))
    arrow(ax, cx + 2.40, 4.45, 9.50, 4.45, "YES", color=AMBER, label_offset=(0.0, 0.25))

    # Return loop bus on the left side back to Acquire Sensor Inputs
    # Dry -> left bus
    ax.plot([cx - 2.70, 1.15, 1.15], [1.95, 1.95, 9.15], color=NAVY, lw=1.8, zorder=2)
    # Heavy & Light -> bottom bus -> left bus
    ax.plot([11.45, 11.45, 13.65, 13.65, 1.15], [6.27, 5.65, 5.65, 0.65, 0.65], color=NAVY, lw=1.5, ls="--", zorder=2)
    ax.plot([11.45, 11.45, 13.65], [3.62, 0.65, 0.65], color=NAVY, lw=1.5, ls="--", zorder=2)
    ax.plot([1.15, 1.15], [0.65, 1.95], color=NAVY, lw=1.5, ls="--", zorder=2)
    arrow(ax, 1.15, 9.15, 3.25, 9.15, "Continuous\nMonitoring\nLoop", color=NAVY, label_offset=(-0.15, 0.68), fontsize=8.4)

    plt.tight_layout(pad=0.25)
    out = os.path.join(DIAG_DIR, "fig3_program_flowchart.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def make_fig4_adc_curve():
    fig, ax1 = plt.subplots(figsize=(10.5, 5.4), dpi=300)

    # Simulated physical MH-RD resistive voltage divider response curve vs water coverage %
    wetness = np.linspace(0, 100, 400)
    # Realistic nonlinear drop as droplets bridge parallel PCB tracks
    adc_curve = 4095.0 / (1.0 + (wetness / 36.0) ** 1.85)
    adc_curve = np.clip(adc_curve, 120, 4095)

    # Shaded rainfall classification bands
    ax1.axhspan(3000, 4200, color="#DCFCE7", alpha=0.55, label="Level 0: Dry Zone (ADC >= 3000 | V_AO >= 2.42V)")
    ax1.axhspan(1500, 3000, color="#FEF3C7", alpha=0.60, label="Level 1: Light Rain Warning (1500 <= ADC < 3000)")
    ax1.axhspan(0, 1500, color="#FEE2E2", alpha=0.55, label="Level 2: Heavy Rain Critical (ADC < 1500 | V_AO < 1.21V)")

    # Hysteresis deadbands
    ax1.axhspan(3000, 3100, facecolor="#F59E0B", alpha=0.35, hatch="///", edgecolor="#B45309",
                label="Hysteresis Bands (3000-3100 & 1500-1600, +/-80 mV)")
    ax1.axhspan(1500, 1600, facecolor="#EF4444", alpha=0.35, hatch="///", edgecolor="#B91C1C")

    # Plot response curve
    ax1.plot(wetness, adc_curve, color=NAVY, lw=2.6, zorder=4, label="MH-RD Typical Transfer Characteristic (AD0.5)")

    # Threshold lines
    ax1.axhline(3000, color=AMBER, ls="--", lw=1.4, zorder=3)
    ax1.axhline(1500, color=RED, ls="--", lw=1.4, zorder=3)

    # Highlight 5 verification test points matching our test table
    pts_x = [2, 22, 37, 65, 92]
    pts_y = [4020, 3050, 2050, 1050, 520]
    pts_lbl = ["TC1: Dry\n(ADC~4020)", "TC2: Hysteresis\nHold (3050)", "TC3: Light Rain\n(ADC~2050)",
               "TC4: Heavy Rain\n(ADC~1050)", "TC5: Flood Surge\n(ADC~520)"]
    offsets = [(6, -320), (4, 210), (7, 170), (5, 220), (-19, 260)]
    ax1.scatter(pts_x, pts_y, color=RED, s=55, zorder=6, edgecolor="white", lw=1.2)
    for px, py, lbl, (dx, dy) in zip(pts_x, pts_y, pts_lbl, offsets):
        ax1.annotate(lbl, xy=(px, py), xytext=(px + dx, py + dy),
                     fontsize=8.2, fontweight="bold", color="#0F172A",
                     bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=SLATE, alpha=0.92),
                     arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0), zorder=7)

    ax1.set_xlim(0, 100)
    ax1.set_ylim(0, 4200)
    ax1.set_xlabel("MH-RD Sensing Plate Surface Water Coverage / Rainfall Intensity (%)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("12-Bit ADC Digital Output Code (AD0GDR RESULT [15:4])", fontsize=10.5, fontweight="bold", color=NAVY)
    ax1.set_title("MH-RD Analog Output (AO) Quantization Curve & 3-Level Hysteresis Thresholds (Vref = 3.3V)",
                  fontsize=12.0, fontweight="bold", color=NAVY, pad=12)
    ax1.grid(True, linestyle=":", alpha=0.5, color=BORDER_GRAY)

    # Secondary Y axis for exact Analog Voltage (0 - 3.3V)
    ax2 = ax1.twinx()
    ax2.set_ylim(0, 4200 * 3.3 / 4095.0)
    ax2.set_ylabel("Analog Input Voltage V_AO on mbed p20 / P1.31 (V)", fontsize=10.5, fontweight="bold", color=BLUE)
    ax2.tick_params(axis="y", colors=BLUE)

    ax1.legend(loc="lower left", fontsize=8.1, framealpha=0.94, edgecolor=BORDER_GRAY)

    plt.tight_layout(pad=0.4)
    out = os.path.join(DIAG_DIR, "fig4_adc_response_curve.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print("Saved:", out)


def prepare_real_assets():
    # 1. Copy user's real hardware inventory photo cleanly
    hw_src = "/Users/for3_ternity/.t3/userdata/attachments/4ae425e0-9177-4eea-a262-121b72c7427e-94dbe5d6-fde4-487e-9238-6c3738bfd6bf.jpg"
    hw_dst = os.path.join(DIAG_DIR, "hardware_components.jpg")
    if os.path.exists(hw_src):
        img = Image.open(hw_src)
        # Rotate 90 deg clockwise so horizontal landscape breadboard fits nicely in document!
        img_rot = img.rotate(-90, expand=True)
        img_rot.save(hw_dst, quality=92)
        print(f"Saved rotated hardware photo: {hw_dst} ({img_rot.size})")

    # 2. Crop crisp UTeM + FTKEK + 25 Tahun UTeM header banner from the user's Front Page template
    fp_src = "/Users/for3_ternity/.t3/userdata/attachments/4ae425e0-9177-4eea-a262-121b72c7427e-5a9b3d3c-1c41-434e-a5b9-10bf6e4c63d0.png"
    banner_dst = os.path.join(DIAG_DIR, "utem_ftkek_header_banner.png")
    utem_logo_dst = os.path.join(DIAG_DIR, "utem_logo_only.png")
    if os.path.exists(fp_src):
        fp = Image.open(fp_src).convert("RGB")
        w, h = fp.size
        # Top banner region in the template screenshot (roughly y: 7% to 20%, x: 12% to 89%)
        banner = fp.crop((int(w * 0.12), int(h * 0.08), int(w * 0.89), int(h * 0.195)))
        banner.save(banner_dst)
        print(f"Saved header banner: {banner_dst} ({banner.size})")

        # Center UTeM logo only (roughly x: 46% to 71%, y: 8.5% to 19.2%)
        utem_only = fp.crop((int(w * 0.465), int(h * 0.088), int(w * 0.710), int(h * 0.192)))
        utem_only.save(utem_logo_dst)
        print(f"Saved UTeM logo: {utem_logo_dst} ({utem_only.size})")


if __name__ == "__main__":
    make_fig1_block_diagram()
    make_fig2_circuit_schematic()
    make_fig3_flowchart()
    make_fig4_adc_curve()
    prepare_real_assets()
    print("All diagrams and assets generated successfully.")
