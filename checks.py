"""Consistency checks on Table S1 that need no further generator search.

Run:  python checks.py      (after replay.py; reads figure_comparison.csv from make_overlays.py)
"""

import csv
from pathlib import Path

import numpy as np

from replay import SCALE, SEED, TABLE, excel_general, load_levels, matlab_randn

HERE = Path(__file__).resolve().parent


def read(path):
    return list(csv.DictReader(open(HERE / path, encoding="utf-8")))


def main():
    s1 = read(TABLE)
    s2 = read("supplementary_tables/table_s2.csv")
    t1 = np.array([float(r["Time"]) for r in s1])
    ay = np.array([float(r["ay"]) for r in s1])
    ra = np.array([float(r["rollangle"]) for r in s1])
    t2 = np.array([float(r["Time"]) for r in s2])
    ra2 = np.array([float(r["rollangle"]) for r in s2])
    z = matlab_randn(len(s1), SEED)
    level = load_levels()
    n = 0

    def obs(text):
        nonlocal n
        n += 1
        print(f"{n}. {text}")

    dt = np.round(np.diff(t1), 6)
    obs(f"Table S1 has {len(s1)} rows on PDF pages {s1[0]['pdf_page']}-{s1[-1]['pdf_page']}, Time "
        f"{t1[0]:g} to {t1[-1]:g} s in steps of {dt.min():g} s (all {len(dt)} steps equal: {bool(np.all(dt == dt[0]))}).")

    resid = ra - SCALE * z
    k = np.round(resid / 0.02)
    off = np.abs(resid - 0.02 * k)
    half = np.array([0.5 * 10.0 ** -len(r["rollangle"].split(".")[1]) for r in s1])
    obs(f"rollangle - {SCALE} * z (z = MATLAB randn after rng({SEED}), row i <-> draw i) lies within "
        f"{off.max():.2e} of a multiple of 0.02 in all {len(s1)} rows; the printed values carry 4 to 6 "
        f"decimals, so the half-unit of the last printed digit is 5e-5 to 5e-7. With the level as a double, "
        f"{int(np.sum(off <= half))} of {len(s1)} rows are within that half-unit; the other "
        f"{int(np.sum(off > half))} are within it once the level is held in single precision (replay.py).")

    # reference: the same test with other seeds and other scales
    best = 0
    for s in (1, 2, 3, 7, 20, 22, 42, 5489):
        zz = matlab_randn(len(s1), s)
        r_ = ra - SCALE * zz
        best = max(best, int(np.sum(np.abs(r_ - 0.02 * np.round(r_ / 0.02)) <= 1e-5)))
    for sc in (0.1, 0.19, 0.21, 0.25):
        r_ = ra - sc * z
        best = max(best, int(np.sum(np.abs(r_ - 0.02 * np.round(r_ / 0.02)) <= 1e-5)))
    obs(f"For comparison, with randn after rng(s) for s in 1, 2, 3, 7, 20, 22, 42, 5489, or with rng(21) and "
        f"a scale of 0.1, 0.19, 0.21 or 0.25 instead of 0.2, at most {best} of {len(s1)} rows lie within 1e-5 "
        f"of a multiple of 0.02 (expected by chance: about {len(s1) * 2e-5 / 0.02:.0f}).")

    steps = np.diff(np.round(level / 0.02).astype(int))
    runs = 1 + int(np.sum(steps != 0))
    obs(f"The level (levels.csv) has {runs} runs from {level.min():.2f} to {level.max():.2f} deg; between "
        f"consecutive rows it changes by +0.02 {int(np.sum(steps == 1))} times, by -0.02 "
        f"{int(np.sum(steps == -1))} times and never by more. It stays between {level[t1 < 4.5].min():.2f} and "
        f"{level[t1 < 4.5].max():.2f} deg up to 4.5 s, then rises to {level[-1]:.2f} deg at {t1[-1]:g} s.")

    noise = ra - level
    obs(f"rollangle minus level: mean {noise.mean():.4f}, SD {noise.std(ddof=1):.4f} deg (0.2 x the SD of "
        f"the draws, {z.std(ddof=1):.4f}).")

    ok = sum(excel_general(float(np.float32(level[i])) + SCALE * z[i]) == r["rollangle"]
             for i, r in enumerate(s1))
    lens = sorted({len(r["rollangle"]) for r in s1})
    obs(f"Printed form: {ok} of {len(s1)} generated values, written in Excel's General format in an "
        f"8-character cell, give exactly the published text (published lengths {lens} characters; "
        f"shorter ones end in zeros that General drops).")

    s2i = np.interp(t1, t2, ra2)
    d = level - s2i
    obs(f"Table S2 (8-DOF, {len(s2)} rows every {np.median(np.diff(t2)):g} s), interpolated to Table S1's "
        f"times, differs from the level by mean {d.mean():.3f}, SD {d.std(ddof=1):.3f}, largest "
        f"|difference| {np.abs(d).max():.3f} deg: the level is not the 8-DOF output rounded to 0.02.")

    q = np.abs(ay * 200 - np.round(ay * 200))
    obs(f"Table S1 ay: all {len(ay)} values are multiples of 0.005 (largest deviation {q.max():.1e}); "
        f"the column is not reproduced by any stream tried (search_other_columns.py; screen/).")

    fc = read("figure_comparison.csv")
    for r in fc:
        extra = ""
        if r["same levels, other rng seeds: agree"]:
            extra = (f"; median |offset| {r['median |offset| (px)']} px. The same levels with other noise "
                     f"draws agree in {r['same levels, other rng seeds: agree']} columns (median |offset| "
                     f"{r['other seeds: median |offset| (px)']} px)")
        obs(f"{r['panel']}, {r['plotted']}: {r['agree']} of {r['pixel columns compared']} pixel columns within "
            f"{r['tolerance']} of {r['file values']}{extra}.")


if __name__ == "__main__":
    main()
