#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

COMMON_FLAGS=(
  -std=c11
  -Wall -Wextra -Werror -Wpedantic
  -Wconversion -Wsign-conversion
  -Wstrict-prototypes -Wmissing-prototypes
  -O2
  -I"$ROOT_DIR/tests"
  -I"$ROOT_DIR/keil_project/src"
)

echo "1) Strict Arm Compiler 6 / Clang ARM Cortex-M3 Thumb-2 check (PASSIVE_BUZZER=0)..."
clang --target=arm-none-eabi -mcpu=cortex-m3 -mthumb "${COMMON_FLAGS[@]}" \
  -DPASSIVE_BUZZER=0 -S keil_project/src/main.c -o tests/main_active.s

echo "2) Strict Arm Compiler 6 / Clang ARM Cortex-M3 Thumb-2 check (PASSIVE_BUZZER=1)..."
clang --target=arm-none-eabi -mcpu=cortex-m3 -mthumb "${COMMON_FLAGS[@]}" \
  -DPASSIVE_BUZZER=1 -S keil_project/src/main.c -o tests/main_passive.s

echo "3) Compiling & running host register + state-machine tests (Active Buzzer mode)..."
clang "${COMMON_FLAGS[@]}" -DPASSIVE_BUZZER=0 tests/test_rainguard.c -o tests/test_rainguard_active
./tests/test_rainguard_active

echo "4) Compiling & running host register + state-machine tests (Passive Buzzer mode)..."
clang "${COMMON_FLAGS[@]}" -DPASSIVE_BUZZER=1 tests/test_rainguard.c -o tests/test_rainguard_passive
./tests/test_rainguard_passive

echo "5) Verified Cortex-M3 Thumb-2 assembly snippet (adc0_ch5_init):"
awk '/^adc0_ch5_init:/,/^	\.fnend|^	bx	lr/' tests/main_active.s | head -n 35

rm -f tests/test_rainguard_active tests/test_rainguard_passive tests/main_active.s tests/main_passive.s
echo "ALL CHECKS PASSED WITH 0 ERRORS AND 0 WARNINGS!"
