# Native macOS / Linux Bare-Metal Build for RainGuard-1768 (NXP LPC1768)
# Uses Arm GNU Toolchain (arm-none-eabi-gcc)

TARGET   := RainGuard_LPC1768
PASSIVE_BUZZER ?= 0
ENABLE_DO_FAILSAFE ?= 0

CC       := arm-none-eabi-gcc
OBJCOPY  := arm-none-eabi-objcopy
SIZE     := arm-none-eabi-size

BUILD_DIR := build
SRC_DIR   := ../keil_project/src

CFLAGS := -mcpu=cortex-m3 -mthumb -std=c11 -O2 -ffreestanding -fno-tree-loop-distribute-patterns \
          -Wall -Wextra -Werror -Wpedantic -Wconversion -Wsign-conversion \
          -ffunction-sections -fdata-sections \
          -DPASSIVE_BUZZER=$(PASSIVE_BUZZER)U \
          -DENABLE_DO_FAILSAFE=$(ENABLE_DO_FAILSAFE)U \
          -I. -I$(SRC_DIR)

LDFLAGS := -mcpu=cortex-m3 -mthumb -T LPC1768.ld \
           -nostdlib -Wl,--gc-sections -Wl,-Map=$(BUILD_DIR)/$(TARGET).map

SRCS := $(SRC_DIR)/main.c system_LPC17xx.c startup_LPC17xx.c
OBJS := $(BUILD_DIR)/main.o $(BUILD_DIR)/system_LPC17xx.o $(BUILD_DIR)/startup_LPC17xx.o

.PHONY: all clean flash-info

all: $(BUILD_DIR)/$(TARGET).bin

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(BUILD_DIR)/main.o: $(SRC_DIR)/main.c $(SRC_DIR)/rain_config.h LPC17xx.h | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD_DIR)/system_LPC17xx.o: system_LPC17xx.c LPC17xx.h | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD_DIR)/startup_LPC17xx.o: startup_LPC17xx.c | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

$(BUILD_DIR)/$(TARGET).elf: $(OBJS) LPC1768.ld
	$(CC) $(OBJS) $(LDFLAGS) -lgcc -o $@
	$(SIZE) $@

$(BUILD_DIR)/$(TARGET).bin: $(BUILD_DIR)/$(TARGET).elf
	$(OBJCOPY) -O binary $< $@
	@python3 -c "import struct; p='$@'; d=bytearray(open(p,'rb').read()); v=struct.unpack('<7I',d[:28]); struct.pack_into('<I',d,28,(-sum(v))&0xFFFFFFFF); open(p,'wb').write(d); print('Patched LPC17xx Boot ROM vector checksum at 0x1C ->', hex(struct.unpack('<I',d[28:32])[0]))"
	@echo "Ready to flash: $(CURDIR)/$@"

clean:
	rm -rf $(BUILD_DIR)
