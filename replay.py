"""Regenerate the `rollangle` column of Table S1, "Test Data under Steady-State Cornering
Condition", in the Supplementary Materials of Wu, Wang, Li and Zhu, "Vehicle Sideslip Angle
Estimation Using Deep Reinforcement Learning Combined with Unscented Kalman Filter", Sensors 25:
7489 (2025), https://doi.org/10.3390/s25247489, from MATLAB's random stream after rng(21).

One stream of 973 standard normal draws, z = randn(973, 1) after rng(21) (the Mersenne Twister
seeded with 21, MATLAB's ziggurat transform for randn), is read in table order:

    rollangle(row i) = level(i) + 0.2 * z(i)          i = 1 .. 973

level(i) is a step-shaped trace in steps of 0.02 (levels.csv, as runs), held in single precision
before the noise is added (see the README's Technical notes). The table prints each value in at
most 8 characters (Excel's "General" format); a cell counts as reproduced when the generated value
printed the same way gives exactly the published text.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 21 supplies those).
replay.m does the same in MATLAB (its own randn) or GNU Octave (zig_randn_from_state.m).

Run:  python replay.py     (needs only numpy; exits non-zero unless every cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table_s1_steady_state_cornering.csv"
LEVELS = HERE / "levels.csv"
SEED = 21
SCALE = 0.2
N_ROWS = 973

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed):
    """n draws of MATLAB's randn after rng(seed) (Mersenne Twister).  Per draw: two 32-bit words
    a, b; layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52
    (53 bits, signed); accepted when below the layer's bound, else a wedge test with one 53-bit
    uniform (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def excel_general(x, width=8):
    """x as Excel's General format shows it in a cell `width` characters wide: the most decimals
    that fit, rounded half away from zero, trailing zeros dropped."""
    d = Decimal(repr(float(x)))
    for dec in range(10, -1, -1):
        s = str(d.quantize(Decimal(1).scaleb(-dec), rounding=ROUND_HALF_UP))
        if "." in s:
            s = s.rstrip("0").rstrip(".")
        if s == "-0":
            s = "0"
        if len(s) <= width:
            return s
    raise ValueError(x)


def load_levels():
    level = []
    for r in csv.DictReader(open(LEVELS, encoding="utf-8")):
        level += [float(r["level"])] * int(r["rows"])
    return np.array(level)


def generate():
    z = matlab_randn(N_ROWS, SEED)
    level = load_levels()
    level32 = level.astype(np.float32).astype(np.float64)   # levels held in single precision
    return level, z, level32 + SCALE * z


def main():
    rows = list(csv.DictReader(open(TABLE, encoding="utf-8")))
    assert len(rows) == N_ROWS
    level, z, gen = generate()
    out, n_text, n_tol, worst = [], 0, 0, 0.0
    for i, r in enumerate(rows):
        p, g = float(r["rollangle"]), float(gen[i])
        dec = len(r["rollangle"].split(".")[1]) if "." in r["rollangle"] else 0
        d = p - g
        worst = max(worst, abs(d))
        n_tol += abs(d) <= 0.5 * 10.0 ** -dec
        n_text += excel_general(g) == r["rollangle"]
        out.append({"row": r["row"], "pdf_page": r["pdf_page"], "Time": r["Time"],
                    "draw": i, "level": f"{level[i]:g}",
                    "rollangle_published": r["rollangle"], "rollangle_generated": repr(g),
                    "rollangle_diff": "0" if d == 0 else f"{d:.2e}"})
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(f"Table S1 rollangle, rows 1-{N_ROWS}: level + {SCALE} * z, z = MATLAB randn after rng({SEED}), draws 0-{N_ROWS - 1}")
    print(f"first draws z(1:4): {z[0]:.4f} {z[1]:.4f} {z[2]:.4f} {z[3]:.4f}")
    print(f"within half a unit of the last printed digit: {n_tol} of {N_ROWS}")
    print(f"largest |published - generated|: {worst:.2e}")
    print(f"{n_text} of {N_ROWS} cells reproduced (generated value printed as Excel General, 8 characters, equals the published text).")
    sys.exit(0 if n_text == n_tol == N_ROWS else 1)


if __name__ == "__main__":
    main()
