#!/usr/bin/env python3
"""Working Hours Calculator - total hours worked from clock-in/out times.

Handles lunch breaks, overtime (hours over 8 per day by default), and a
whole week of shifts from a simple text file.

Examples:
    python3 working_hours_calculator.py --in 09:00 --out 18:00 --break 60
    python3 working_hours_calculator.py --in 09:00 --out 18:00 --break 60 --overtime-after 8
    python3 working_hours_calculator.py --file shifts.txt

shifts.txt format (one shift per line):
    2026-12-07 09:00 18:00 60
    # date, clock-in, clock-out, break minutes
"""

import argparse
import sys
from datetime import datetime, timedelta

DEFAULT_OVERTIME_AFTER = 8.0


def parse_time(text):
    try:
        return datetime.strptime(text.strip(), "%H:%M")
    except ValueError:
        raise ValueError(f"Bad time '{text}'. Use HH:MM.")


def shift_hours(clock_in, clock_out, break_minutes=0):
    """Hours worked for one shift, handling overnight shifts."""
    start = parse_time(clock_in)
    end = parse_time(clock_out)
    if end <= start:  # overnight shift, e.g. 22:00 -> 06:00
        end += timedelta(days=1)
    worked = (end - start).total_seconds() / 3600 - break_minutes / 60
    if worked < 0:
        raise ValueError("Break is longer than the shift.")
    return worked


def split_overtime(hours, overtime_after=DEFAULT_OVERTIME_AFTER):
    """Split hours into (regular, overtime) at the overtime threshold."""
    overtime = max(0.0, hours - overtime_after)
    return hours - overtime, overtime


def format_hours(hours):
    whole = int(hours)
    minutes = round((hours - whole) * 60)
    if minutes == 60:
        whole += 1
        minutes = 0
    return f"{hours:.2f}h ({whole}h {minutes:02d}m)"


def report(total, regular, overtime, label="Total"):
    print(f"\n{label}")
    print("-" * 40)
    print(f"Worked:   {format_hours(total)}")
    print(f"Regular:  {format_hours(regular)}")
    print(f"Overtime: {format_hours(overtime)}\n")


def read_shifts(path):
    """Read shifts from a file: 'YYYY-MM-DD HH:MM HH:MM break_minutes'."""
    shifts = []
    with open(path, encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) != 4:
                raise ValueError(f"{path}:{line_no}: expected 'DATE IN OUT BREAK_MINUTES'")
            shift_date, clock_in, clock_out, break_min = parts
            shifts.append((shift_date, shift_hours(clock_in, clock_out, int(break_min))))
    return shifts


def main(argv=None):
    parser = argparse.ArgumentParser(description="Calculate working hours from clock-in/out times.")
    parser.add_argument("--in", dest="clock_in", help="Clock-in time, HH:MM")
    parser.add_argument("--out", dest="clock_out", help="Clock-out time, HH:MM")
    parser.add_argument("--break", dest="break_minutes", type=int, default=0,
                        help="Unpaid break in minutes (default: 0)")
    parser.add_argument("--overtime-after", type=float, default=DEFAULT_OVERTIME_AFTER,
                        help="Hours per day before overtime (default: 8)")
    parser.add_argument("--file", help="File of shifts, one per line")
    args = parser.parse_args(argv)

    try:
        if args.file:
            shifts = read_shifts(args.file)
            if not shifts:
                print("No shifts found in the file.")
                return 1
            total = 0.0
            for shift_date, hours in shifts:
                regular, overtime = split_overtime(hours, args.overtime_after)
                print(f"{shift_date}: {format_hours(hours)} "
                      f"(regular {regular:.2f}h, overtime {overtime:.2f}h)")
                total += hours
            regular, overtime = split_overtime(total, args.overtime_after * max(1, len(shifts)))
            # Weekly overtime is usually per-day; show the simple total split too.
            print(f"\nShifts: {len(shifts)}")
            report(total, total - sum(split_overtime(h, args.overtime_after)[1] for _, h in shifts),
                   sum(split_overtime(h, args.overtime_after)[1] for _, h in shifts), "Week total")
        elif args.clock_in and args.clock_out:
            hours = shift_hours(args.clock_in, args.clock_out, args.break_minutes)
            regular, overtime = split_overtime(hours, args.overtime_after)
            report(hours, regular, overtime,
                   f"Shift {args.clock_in} - {args.clock_out} (break {args.break_minutes}m)")
        else:
            parser.error("Give --in/--out for one shift, or --file for many shifts.")
    except (ValueError, OSError) as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
