MCU ?= atmega328p
F_CPU ?= 8000000UL
BAUD ?= 19200
# PORT ?= /dev/ttyUSB0
PORT ?= /dev/ttyACM0
PROGRAMMER ?= stk500v1

CC = avr-gcc
OBJCOPY = avr-objcopy
AVRDUDE = avrdude
SIZE = avr-size

CFLAGS = -Wall -Wextra -Os -std=gnu99 -DF_CPU=$(F_CPU) -mmcu=$(MCU) -I.

SRCS = main.c uart.c pwm.c tach.c
OBJS = $(SRCS:.c=.o)
TARGET = fancontroller

.PHONY: all clean flash size fuses

all: $(TARGET).hex size

$(TARGET).elf: $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

$(TARGET).hex: $(TARGET).elf
	$(OBJCOPY) -O ihex -R .eeprom $< $@

size: $(TARGET).elf
	$(SIZE) --format=avr --mcu=$(MCU) $<

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f *.o *.elf *.hex

flash: $(TARGET).hex
	$(AVRDUDE) -c $(PROGRAMMER) -p $(MCU) -P $(PORT) -b $(BAUD) -U flash:w:$<:i

# Fuse configuration for Internal 8 MHz RC Oscillator:
# Low Fuse 0xE2: Internal RC 8MHz, 6CK + 14CK + 65ms startup (no CKDIV8)
# High Fuse 0xD9: SPI enabled, BOOTRST unprogrammed (starts at 0x0000)
# Extended Fuse 0xFD: Brown-out detection at 2.7V
fuses:
	$(AVRDUDE) -c $(PROGRAMMER) -p $(MCU) -P $(PORT) -b $(BAUD) -U lfuse:w:0xe2:m -U hfuse:w:0xd9:m -U efuse:w:0xfd:m

