#!/usr/bin/env python3
"""
Linux System Telemetry CLI
Displays real-time CPU load, memory usage, and hardware temperatures.
By: David Lee (UMPSA)
"""

import os
import time
import argparse


def get_cpu_load() -> tuple[float, float, float]:
    """Return 1-, 5-, and 15-minute load averages."""
    return os.getloadavg()


def get_memory_info() -> dict[str, float]:
    """Parse /proc/meminfo for total and available RAM in GB."""
    meminfo = {}
    with open("/proc/meminfo", "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split()
            if parts[0] in ("MemTotal:", "MemAvailable:"):
                meminfo[parts[0].rstrip(":")] = int(parts[1]) / (1024 * 1024)
    total = meminfo.get("MemTotal", 0.0)
    avail = meminfo.get("MemAvailable", 0.0)
    used = total - avail
    return {"total_gb": total, "used_gb": used, "percent": (used / total) * 100 if total else 0.0}


def get_cpu_temp() -> str:
    """Read primary thermal zone temperature if available."""
    thermal_path = "/sys/class/thermal/thermal_zone0/temp"
    if os.path.exists(thermal_path):
        with open(thermal_path, "r", encoding="utf-8") as f:
            temp_c = int(f.read().strip()) / 1000.0
            return f"{temp_c:.1f}°C"
    return "N/A"


def main() -> None:
    parser = argparse.ArgumentParser(description="Real-time Linux telemetry monitor")
    parser.add_argument("-i", "--interval", type=float, default=1.0, help="Refresh interval in seconds")
    parser.add_argument("-n", "--count", type=int, default=5, help="Number of samples (0 for infinite)")
    args = parser.parse_args()

    sample = 0
    try:
        while args.count == 0 or sample < args.count:
            load1, load5, load15 = get_cpu_load()
            mem = get_memory_info()
            temp = get_cpu_temp()
            print(
                f"[{time.strftime('%H:%M:%S')}] "
                f"Load: {load1:.2f}, {load5:.2f}, {load15:.2f} | "
                f"RAM: {mem['used_gb']:.2f}/{mem['total_gb']:.2f} GB ({mem['percent']:.1f}%) | "
                f"Temp: {temp}"
            )
            sample += 1
            if args.count == 0 or sample < args.count:
                time.sleep(args.interval)
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")


if __name__ == "__main__":
    main()