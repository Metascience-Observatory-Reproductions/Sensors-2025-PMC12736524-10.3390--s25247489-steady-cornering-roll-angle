"""Read the step-shaped level of Table S1's rollangle column off the published values.

For every row, published - 0.2 * z (z = MATLAB randn after rng(21), in row order) is rounded to
the nearest multiple of 0.02; consecutive equal levels are written to levels.csv as runs
(level, rows). Also prints how far each published - 0.2 * z lies from that multiple, against the
half-unit of the printed last digit.

Run:  python derive_levels.py
"""

import csv
from pathlib import Path

import numpy as np

from replay import N_ROWS, SCALE, SEED, TABLE, matlab_randn

HERE = Path(__file__).resolve().parent
STEP = 0.02


def main():
    rows = list(csv.DictReader(open(TABLE, encoding="utf-8")))
    p = np.array([float(r["rollangle"]) for r in rows])
    half = np.array([0.5 * 10.0 ** -len(r["rollangle"].split(".")[1]) for r in rows])
    z = matlab_randn(N_ROWS, SEED)
    resid = p - SCALE * z
    k = np.round(resid / STEP).astype(int)
    off = resid - k * STEP
    print(f"published - {SCALE} * z: distance to the nearest multiple of {STEP}: "
          f"max {np.abs(off).max():.2e}; within the half-unit of the printed digit in "
          f"{int(np.sum(np.abs(off) <= half * (1 + 1e-6)))} of {N_ROWS} rows (half-unit 5e-6 to 5e-7)")
    runs = []
    for kk in k:
        if runs and runs[-1][0] == kk:
            runs[-1][1] += 1
        else:
            runs.append([kk, 1])
    with open(HERE / "levels.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["level", "rows"])
        for kk, n in runs:
            w.writerow([f"{kk * STEP:.2f}".replace("-0.00", "0.00"), n])
    steps = np.diff(k)
    print(f"{len(runs)} runs; levels {k.min() * STEP:.2f} to {k.max() * STEP:.2f}; "
          f"row-to-row changes: {int(np.sum(steps == 1))} up by 0.02, {int(np.sum(steps == -1))} down by 0.02, "
          f"{int(np.sum(np.abs(steps) > 1))} larger")
    print("wrote levels.csv")


if __name__ == "__main__":
    main()
