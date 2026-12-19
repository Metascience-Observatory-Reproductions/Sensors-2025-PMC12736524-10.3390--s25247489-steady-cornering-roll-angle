"""Search every column of Tables S1-S14 for the pattern found in Table S1's rollangle column:
value = level + k * draw, with a level that stays constant over neighbouring rows.

If value(i) = level + k * z(i) and the level is the same in rows i and i+1, then
(value(i+1) - value(i)) / (z(i+1) - z(i)) = k exactly. For a window of 200 consecutive rows and
each stream offset, the script rounds these ratios to 4 decimals and counts how many repeat. A
real match gives many repeats at one offset; otherwise the count stays near the median over all
offsets. Streams: MATLAB randn (ziggurat, re-implemented in replay.py) and MATLAB rand (equal to
NumPy's RandomState(seed).random_sample()), seeds below, offsets 0-12,000, windows at the start
and the end of each column. Cells printed as ####### are skipped.

Run:  python search_other_columns.py     (about 10 minutes)
"""

import csv
import glob
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from replay import matlab_randn

HERE = Path(__file__).resolve().parent
SEEDS = [0, 1, 2, 3, 5, 7, 10, 20, 21, 22, 42, 100, 123, 1234, 5489, 12345]
N_STREAM = 12000
WIN = 200


def columns():
    files = [HERE / "table_s1_steady_state_cornering.csv"] + sorted(
        Path(p) for p in glob.glob(str(HERE / "supplementary_tables" / "table_s*.csv")))
    for f in files:
        rows = list(csv.DictReader(open(f, encoding="utf-8")))
        name = "S1" if f.name.startswith("table_s1_") else f.stem.replace("table_", "").upper()
        for col in list(rows[0])[3:]:
            y = np.array([float(r[col]) if "#" not in r[col] else np.nan for r in rows])
            yield name, col, y


def best_offset(y, z):
    dy = np.diff(y)
    dz = sliding_window_view(np.diff(z), len(dy))
    with np.errstate(divide="ignore", invalid="ignore"):
        sl = dy[None, :] / dz
    sl = np.where(np.isfinite(sl) & (np.abs(sl) > 1e-3) & (np.abs(sl) < 20), np.round(sl, 4), np.nan)
    ss = np.sort(sl, axis=1)
    cnt = (ss[:, 1:] == ss[:, :-1]).sum(1)
    k = int(cnt.argmax())
    return k, int(cnt[k]), float(np.median(cnt))


def main():
    cols = list(columns())
    streams = []
    for s in SEEDS:
        streams.append((f"MATLAB randn, rng({s})", matlab_randn(N_STREAM, s)))
        streams.append((f"MATLAB rand, rng({s})", np.random.RandomState(s).random_sample(N_STREAM)))
    hits = 0
    n_tests = 0
    for name, col, y in cols:
        for start in sorted({0, max(0, len(y) - WIN)}):
            win = y[start:start + WIN]
            for label, z in streams:
                n_tests += 1
                off, cnt, med = best_offset(win, z)
                if cnt >= max(3 * med, med + 25):
                    hits += 1
                    print(f"HIT Table {name} {col} rows {start + 1}-{start + len(win)}: {label}, "
                          f"draws from {off}: {cnt} repeated ratios (median over offsets {med:g})")
    print(f"{len(cols)} columns, {n_tests} column-window x stream tests, {len(streams)} streams "
          f"({len(SEEDS)} seeds), offsets 0-{N_STREAM - WIN}: {hits} hits")


if __name__ == "__main__":
    main()
