#define _DEFAULT_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <string.h>
#include <ctype.h>
#include <signal.h>
#include <unistd.h>
#include <getopt.h>

#include "serial.h"
#include "hwmon.h"
#include "curve.h"

#define DEFAULT_CONFIG_PATH "/etc/fancontrol/fancontrol.conf"

typedef struct
{
	char port[256];
	int baud;
	char sensor_cpu[256];
	char sensor_gpu[256];
	int interval_sec;
	fan_curve_t curve;
} daemon_config_t;

static volatile sig_atomic_t g_running = 1;
static volatile sig_atomic_t g_reload = 0;

static void handle_stop_signal(int sig)
{
	(void)sig;
	g_running = 0;
}


static void handle_sighup(int sig)
{
	(void)sig;
	g_reload = 1;
}


static char *trim_whitespace(char *str)
{
	while (*str && isspace((unsigned char)*str))
	{
		str++;
	}
	if (*str == '\0') return str;

	char *end = str + strlen(str) - 1;
	while (end > str && isspace((unsigned char)*end))
	{
		*end-- = '\0';
	}
	return str;
}


static bool load_config_file(const char *path, daemon_config_t *cfg)
{
	FILE *fp = fopen(path, "r");
	if (!fp) return false;

	char line[512];
	while (fgets(line, sizeof(line), fp))
	{
		char *trimmed = trim_whitespace(line);
		if (*trimmed == '\0' || *trimmed == '#') continue;

		char *eq = strchr(trimmed, '=');
		if (!eq) continue;

		*eq = '\0';
		char *key = trim_whitespace(trimmed);
		char *val = trim_whitespace(eq + 1);

		if (strcmp(key, "port") == 0)
		{
			snprintf(cfg->port, sizeof(cfg->port), "%s", val);
		}
		else if (strcmp(key, "baud") == 0)
		{
			cfg->baud = atoi(val);
		}
		else if (strcmp(key, "sensor_cpu") == 0)
		{
			snprintf(cfg->sensor_cpu, sizeof(cfg->sensor_cpu), "%s", val);
		}
		else if (strcmp(key, "sensor_gpu") == 0)
		{
			snprintf(cfg->sensor_gpu, sizeof(cfg->sensor_gpu), "%s", val);
		}
		else if (strcmp(key, "temp_min") == 0)
		{
			cfg->curve.temp_min = atof(val);
		}
		else if (strcmp(key, "temp_max") == 0)
		{
			cfg->curve.temp_max = atof(val);
		}
		else if (strcmp(key, "pwm_min") == 0)
		{
			int v = atoi(val);
			cfg->curve.pwm_min = (uint8_t)(v < 0 ? 0 : (v > 255 ? 255 : v));
		}
		else if (strcmp(key, "pwm_max") == 0)
		{
			int v = atoi(val);
			cfg->curve.pwm_max = (uint8_t)(v < 0 ? 0 : (v > 255 ? 255 : v));
		}
		else if (strcmp(key, "poll_interval") == 0)
		{
			int sec = atoi(val);
			if (sec > 0) cfg->interval_sec = sec;
		}
	}

	fclose(fp);
	return true;
}


static void print_usage(const char *prog)
{
	printf("Custom PC Fan Controller - Linux Host Daemon\n");
	printf("Usage: %s [OPTIONS]\n\n", prog);
	printf("Options:\n");
	printf("  -c, --config <path>     Config file path (default: %s)\n", DEFAULT_CONFIG_PATH);
	printf("  -p, --port <device>     Serial port (default: /dev/fancontrol)\n");
	printf("  -b, --baud <rate>       Baud rate (default: 38400)\n");
	printf("  -s, --sensor <spec>     Primary hwmon temp path or name:<driver>:<input>\n");
	printf("  -g, --gpu-sensor <spec> Secondary hwmon temp path or name:<driver>:<input>\n");
	printf("  -i, --interval <sec>    Poll interval in seconds (default: 1)\n");
	printf("  --status                Query controller and print RPM/PWM status once\n");
	printf("  --set <ch> <val>        Set specific fan channel PWM (1-4, 0-255)\n");
	printf("  --setall <val>          Set all fans to specified PWM (0-255)\n");
	printf("  --list-hwmon            List available Linux temperature sensors\n");
	printf("  -h, --help              Display this help message\n\n");
}

#define STATUS_FILE_PATH "/run/fancontrold.status"
#define STATUS_FILE_TMP  "/run/fancontrold.status.tmp"

static void write_status_file(double max_temp, uint8_t target_pwm, const char *status_line) {
    FILE *fp = fopen(STATUS_FILE_TMP, "w");
    if (!fp) return;

    fprintf(fp, "temp=%.1f\npwm=%u\nstatus=%s\n",
            max_temp, target_pwm, (status_line && status_line[0]) ? status_line : "NONE");
    fclose(fp);
    rename(STATUS_FILE_TMP, STATUS_FILE_PATH);
}

int main(int argc, char *argv[])
{
	daemon_config_t cfg =
	{
		.port = "/dev/fancontrol",
		.baud = 38400,
		.sensor_cpu = "name:coretemp:temp1_input",
		.sensor_gpu = "name:radeon:temp1_input",
		.interval_sec = 1,
		.curve =
		{
			.temp_min = 38.0,
			.temp_max = 75.0,
			.pwm_min = 60,
			.pwm_max = 255
		}
	};

	if (access(cfg.port, F_OK) != 0)
	{
		snprintf(cfg.port, sizeof(cfg.port), "/dev/ttyUSB0");
	}

	const char *config_path = DEFAULT_CONFIG_PATH;

	for (int i = 1; i < argc - 1; i++)
	{
		if (strcmp(argv[i], "-c") == 0 || strcmp(argv[i], "--config") == 0)
		{
			config_path = argv[i + 1];
			break;
		}
	}

	bool loaded_cfg = load_config_file(config_path, &cfg);

	bool query_status = false;
	bool set_single = false;
	int set_ch = 1, set_val = 128;
	bool set_all = false;
	int setall_val = 128;

	static struct option long_opts[] =
	{
		{"config",      required_argument, 0, 'c'},
		{"port",        required_argument, 0, 'p'},
		{"baud",        required_argument, 0, 'b'},
		{"sensor",      required_argument, 0, 's'},
		{"gpu-sensor",  required_argument, 0, 'g'},
		{"interval",    required_argument, 0, 'i'},
		{"status",      no_argument,       0, 1001},
		{"set",         required_argument, 0, 1002},
		{"setall",      required_argument, 0, 1003},
		{"list-hwmon",  no_argument,       0, 1004},
		{"help",        no_argument,       0, 'h'},
		{0, 0, 0, 0}
	};

	int opt;
	while ((opt = getopt_long(argc, argv, "c:p:b:s:g:i:h", long_opts, NULL)) != -1)
	{
		switch (opt)
		{
			case 'c': break;
			case 'p': snprintf(cfg.port, sizeof(cfg.port), "%s", optarg); break;
			case 'b': cfg.baud = atoi(optarg); break;
			case 's': snprintf(cfg.sensor_cpu, sizeof(cfg.sensor_cpu), "%s", optarg); break;
			case 'g': snprintf(cfg.sensor_gpu, sizeof(cfg.sensor_gpu), "%s", optarg); break;
			case 'i':
			{
				int sec = atoi(optarg);
				if (sec > 0) cfg.interval_sec = sec;
				break;
			}
			case 1001: query_status = true; break;
			case 1002:
			{
				set_single = true;
				if (optind < argc)
				{
					set_ch = atoi(optarg);
					set_val = atoi(argv[optind++]);
				}
				else
				{
					set_val = atoi(optarg);
				}
				break;
			}
			case 1003:
			{
				set_all = true;
				setall_val = atoi(optarg);
				break;
			}
			case 1004:
				hwmon_list_devices();
				return EXIT_SUCCESS;
			case 'h':
				print_usage(argv[0]);
				return EXIT_SUCCESS;
			default:
				print_usage(argv[0]);
				return EXIT_FAILURE;
		}
	}

	setvbuf(stdout, NULL, _IOLBF, 0);

	if (loaded_cfg)
	{
		printf("[INFO] Loaded configuration from %s\n", config_path);
	}
	else
	{
		printf("[WARN] Config file '%s' not found, using built-in defaults.\n", config_path);
	}

	int fd = serial_open(cfg.port, cfg.baud);
	if (fd < 0)
	{
		fprintf(stderr, "[ERROR] Unable to open serial port '%s'. Check permissions or udev rule.\n", cfg.port);
		return EXIT_FAILURE;
	}

	if (!serial_ping(fd))
	{
		fprintf(stderr, "[WARN] Controller did not respond to PING on '%s'. Continuing anyway...\n", cfg.port);
	}
	else
	{
		printf("[INFO] Connected to Custom PC Fan Controller on %s\n", cfg.port);
	}

	if (set_all)
	{
		char cmd[32];
		snprintf(cmd, sizeof(cmd), "SETALL %d", setall_val);
		serial_write_line(fd, cmd);
		printf("[OK] Sent %s to controller.\n", cmd);
		serial_close(fd);
		return EXIT_SUCCESS;
	}

	if (set_single)
	{
		char cmd[32];
		snprintf(cmd, sizeof(cmd), "SET %d %d", set_ch, set_val);
		serial_write_line(fd, cmd);
		printf("[OK] Sent %s to controller.\n", cmd);
		serial_close(fd);
		return EXIT_SUCCESS;
	}

	if (query_status)
	{
		serial_write_line(fd, "STATUS");
		char resp[128];
		if (serial_read_line(fd, resp, sizeof(resp), 1000))
		{
			printf("[STATUS] %s\n", resp);
		}
		else
		{
			printf("[WARN] No response received for STATUS.\n");
		}
		serial_close(fd);
		return EXIT_SUCCESS;
	}

	struct sigaction sa_stop;
	sa_stop.sa_handler = handle_stop_signal;
	sigemptyset(&sa_stop.sa_mask);
	sa_stop.sa_flags = 0;
	sigaction(SIGINT, &sa_stop, NULL);
	sigaction(SIGTERM, &sa_stop, NULL);

	struct sigaction sa_hup;
	sa_hup.sa_handler = handle_sighup;
	sigemptyset(&sa_hup.sa_mask);
	sa_hup.sa_flags = 0;
	sigaction(SIGHUP, &sa_hup, NULL);

	printf("[INFO] Starting FanControl Daemon (Poll interval: %ds)\n", cfg.interval_sec);
	printf("[INFO] Sensors: CPU='%s' | GPU='%s'\n", cfg.sensor_cpu, cfg.sensor_gpu);
	printf("[INFO] Curve: %.1fC - %.1fC => PWM: %u - %u\n",
		cfg.curve.temp_min, cfg.curve.temp_max, cfg.curve.pwm_min, cfg.curve.pwm_max);

	while (g_running)
	{
		if (g_reload)
		{
			g_reload = 0;
			char prev_port[256];
			int prev_baud = cfg.baud;
			snprintf(prev_port, sizeof(prev_port), "%s", cfg.port);

			if (load_config_file(config_path, &cfg))
			{
				printf("[INFO] Reloaded configuration from %s\n", config_path);
				printf("[INFO] Sensors: CPU='%s' | GPU='%s' | Interval: %ds\n",
					cfg.sensor_cpu, cfg.sensor_gpu, cfg.interval_sec);
				printf("[INFO] Curve: %.1fC - %.1fC => PWM: %u - %u\n",
					cfg.curve.temp_min, cfg.curve.temp_max, cfg.curve.pwm_min, cfg.curve.pwm_max);

				if (strcmp(prev_port, cfg.port) != 0 || prev_baud != cfg.baud)
				{
					printf("[INFO] Serial settings changed (%s @ %d), reconnecting...\n",
						cfg.port, cfg.baud);
					serial_close(fd);
					fd = serial_open(cfg.port, cfg.baud);
				}
			}
			else
			{
				fprintf(stderr, "[WARN] Failed to reload '%s', keeping active settings.\n", config_path);
			}
		}
		double max_temp = hwmon_get_max_temp(cfg.sensor_cpu, cfg.sensor_gpu);
		uint8_t target_pwm = curve_calculate_pwm(&cfg.curve, max_temp);
		char cmd[32];
		snprintf(cmd, sizeof(cmd), "SETALL %u", target_pwm);
		if (!serial_write_line(fd, cmd))
		{
			fprintf(stderr, "[WARN] Failed to write to serial port. Attempting reconnect...\n");
			serial_close(fd);
			sleep(2);
			fd = serial_open(cfg.port, cfg.baud);
			continue;
		}
		// Consume the "OK" acknowledgment from SETALL before sending STATUS
                char ack[32];
                serial_read_line(fd, ack, sizeof(ack), 250);

                // Query telemetry
                serial_write_line(fd, "STATUS");
                char status_resp[128];
                if (serial_read_line(fd, status_resp, sizeof(status_resp), 500))
                {
                        write_status_file(max_temp, target_pwm, status_resp);
                        printf("[MONITOR] Max Temp: %.1f°C | Target PWM: %u/255 (%.0f%%) | %s\n",
                                max_temp, target_pwm, (target_pwm / 255.0) * 100.0, status_resp);
                }
                else
                {
                        write_status_file(max_temp, target_pwm, NULL);
                        printf("[MONITOR] Max Temp: %.1f°C | Target PWM: %u/255 (%.0f%%)\n",
                                max_temp, target_pwm, (target_pwm / 255.0) * 100.0);
                }

                sleep(cfg.interval_sec);

	}
	printf("[INFO] Shutting down. Setting safe fan speed (180/255)...\n");
	serial_write_line(fd, "SETALL 180");
	serial_close(fd);
	unlink(STATUS_FILE_PATH);

	return EXIT_SUCCESS;
}
