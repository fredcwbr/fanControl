CC ?= gcc
CFLAGS ?= -Wall -Wextra -pedantic -std=c11 -O2 -Isrc

TARGET = fancontrold
SRCS = src/main.c src/serial.c src/hwmon.c src/curve.c
OBJS = $(SRCS:.c=.o)

.PHONY: all clean install uninstall

all: $(TARGET)

$(TARGET): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

%.o: %.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(TARGET)

install: $(TARGET)
	install -d /usr/local/bin
	ln -sf $(CURDIR)/$(TARGET) /usr/local/bin/$(TARGET)
	install -d /etc/fancontrol
	ln -sf $(CURDIR)/fancontrol.conf /etc/fancontrol/fancontrol.conf
	ln -sf $(CURDIR)/fancontrol.service /etc/systemd/system/fancontrol.service
	ln -sf $(CURDIR)/99-fancontrol.rules /etc/udev/rules.d/99-fancontrol.rules
	udevadm control --reload-rules && udevadm trigger --subsystem-match=tty
	systemctl daemon-reload

uninstall:
	-systemctl disable --now fancontrol.service
	rm -f /usr/local/bin/$(TARGET)
	rm -f /etc/fancontrol/fancontrol.conf
	rmdir --ignore-fail-on-non-empty /etc/fancontrol 2>/dev/null || true
	rm -f /etc/systemd/system/fancontrol.service
	rm -f /etc/udev/rules.d/99-fancontrol.rules
	udevadm control --reload-rules && udevadm trigger --subsystem-match=tty
	systemctl daemon-reload

