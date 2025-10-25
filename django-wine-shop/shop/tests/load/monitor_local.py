"""Local resource monitor for load tests.

Installs: pip install psutil

Usage example (run in a separate terminal while load test runs):
  python shop/tests/load/monitor_local.py --duration 60 --interval 1 --output monitor.csv

This samples CPU and memory usage on the machine where the script runs.
"""
import argparse
import csv
import time

import psutil


def run(duration, interval, output):
    end = time.time() + duration
    rows = []
    while time.time() < end:
        cpu = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory().percent
        ts = time.time()
        rows.append((ts, cpu, mem))
        print(f'{time.strftime("%H:%M:%S")}: CPU={cpu}%, MEM={mem}%')
        time.sleep(interval)

    # write CSV
    with open(output, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['timestamp', 'cpu_percent', 'mem_percent'])
        for r in rows:
            w.writerow(r)
    print('Monitor data saved to', output)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--duration', '-d', type=int, default=30)
    parser.add_argument('--interval', '-i', type=float, default=1.0)
    parser.add_argument('--output', '-o', type=str, default='monitor.csv')
    args = parser.parse_args()
    run(args.duration, args.interval, args.output)


if __name__ == '__main__':
    main()
