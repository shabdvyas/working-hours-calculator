# Working Hours Calculator

![Python](https://img.shields.io/badge/Python-3.8%2B-blue) ![License](https://img.shields.io/badge/License-MIT-green) ![CLI](https://img.shields.io/badge/Type-CLI-orange)

Calculate hours worked from clock-in and clock-out times — with unpaid breaks, overnight shifts and overtime split out.

## Features
- Single-shift calculation with break minutes
- Overnight shifts (e.g. 22:00 to 06:00) handled automatically
- Regular vs overtime split (8 hours/day by default, adjustable)
- Whole-week totals from a simple shifts file

## How to Run
```bash
python3 working_hours_calculator.py --in 09:00 --out 18:00 --break 60
python3 working_hours_calculator.py --in 09:00 --out 18:00 --break 60 --overtime-after 8
python3 working_hours_calculator.py --file shifts.txt
```

`shifts.txt` format (one shift per line):
```
2026-12-07 09:00 18:00 60
2026-12-08 09:00 17:30 45
```

## Example output
```
Shift 09:00 - 18:00 (break 60m)
----------------------------------------
Worked:   8.00h (8h 00m)
Regular:  8.00h (8h 00m)
Overtime: 0.00h (0h 00m)
```

## Author
Shabd Vyas
