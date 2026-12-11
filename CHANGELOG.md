## [Unreleased] - 2026-12-11

### Added
- **Dynamic `hwmon` Driver Resolution:** Added `name:<driver>:<input>` specification support (e.g., `name:coretemp:temp1_input`, `name:radeon:temp1_input`) in `fancontrold` and `fancontrol.conf` so sensor paths remain valid even when `/sys/class/hwmon/hwmonX` indices shift across reboots.
- **Live Configuration Reload (`SIGHUP`):** `fancontrold` now reloads `fancontrol.conf` (sensors, fan curve, poll interval, and serial port/baud) without restarting via `systemctl reload fancontrol.service` or `kill -HUP`.
- **Live Controller Telemetry (`/run/fancontrold.status`):** `fancontrold` publishes atomic temperature, target PWM, and per-channel (`CH1`–`CH4`) PWM/RPM readings to `/run/fancontrold.status`.
- **Controller Panel Across All Dashboards:** Added real-time **ATmega328P Controller (`CH1`–`CH4`)** status cards/panels to `gui_app.py` (Tkinter), `tui_rich.py` (Python Rich), and `fancontrol-tui` (C ncurses).
- **SMART Query Caching & Manual Refresh:** Implemented a 20-second TTL cache for `smartctl` queries in both Python and C dashboards, with on-demand cache invalidation via `[r]`/`[R]` in TUI or **"Atualizar Agora"** in GUI.
- **Unified Dashboard Refresh Interval:** Added `dashboard_interval` (default `5` seconds) to `fancontrol.conf`, shared across `gui_app.py`, `tui_rich.py`, and `fancontrol-tui`.
- **Daemon Uninstall Target:** Added `make uninstall` in `daemon/Makefile` to cleanly disable the service and remove installed symlinks and udev rules.

### Changed
- **Systemd Hardware Binding:** Updated `fancontrol.service` with `BindsTo=dev-fancontrol.device` and `After=dev-fancontrol.device` so the daemon starts and stops automatically with the USB-Serial hardware.
- **Symlink-Based Daemon Installation:** `daemon/Makefile` now installs symlinks to `/usr/local/bin/fancontrold`, `/etc/fancontrol/fancontrol.conf`, `/etc/systemd/system/fancontrol.service`, and `/etc/udev/rules.d/99-fancontrol.rules`.
- **Udev & Firmware Defaults:** Updated `99-fancontrol.rules` for USB-Serial device `0843:5740` (Serial `FX2348N`) and adjusted `firmware/Makefile` ISP defaults (`stk500v1` on `/dev/ttyACM0` at `19200` baud).

### Fixed
- **Python `HwmonMonitor` Sensor Loop (`dashboard/monitor.py`):** Fixed indentation so all `temp*_input` sensors on a given `hwmon` device are collected instead of only the final entry.
- **Serial Protocol Synchronization (`daemon/src/main.c`, `daemon/src/serial.c`):** Consumed the `SETALL` `"OK"` acknowledgment prior to querying `STATUS` and enforced blocking file descriptor flags via `fcntl()` to prevent telemetry desynchronization.
- **C TUI `smartctl` Probing & JSON Parsing (`dashboard/tui_c/src/smart.c`):** Added `sudo -n /usr/sbin/smartctl` fallbacks (including `-d sat`), scoped JSON temperature parsing to the top-level `"temperature"` block, and handled missing `smart_status.passed` fields as `UNKNOWN`.
- **Scoped `udevadm trigger` (`daemon/Makefile`):** Restricted `udevadm trigger` to `--subsystem-match=tty` to avoid re-triggering unrelated system hardware during install/uninstall.

