"""Draw Table S1 (test) and Table S2 (8-DOF) roll angles on Figure 2b of the article, and count
how well the published trace agrees with them.

Figure 2b ("Validation results of steady-state cornering condition: ... (b) body roll angle") is
a raster image (728 x 402 pixels) on page 10 of the article PDF, sources/10.3390--s25247489.pdf.
The axis calibration uses the figure's own labelled ticks, at the plot frame (constants below).

Comparison: the pink "test" line joins the samples in time order, so in each pixel column it
spans from the lowest to the highest value of the line segments that cross that column. For every
pixel column of the plot (outside the legend box) the topmost and bottommost pink pixels are
compared with that span computed from Table S1's rollangle column. The dashed blue "8-DOF" line is
compared with Table S2's rollangle, interpolated linearly in time, in every column where blue
pixels are present. Results go to figure_comparison.csv; the image to
overlays/figure_2b_overlay.png.

Run after replay.py:  python make_overlays.py      (needs numpy, pymupdf, matplotlib)
"""

import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

from replay import SCALE, load_levels, matlab_randn

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--s25247489.pdf"
PAGE = 10                     # 1-based page of Figure 2
ZOOM = 6                      # render at 6 pixels per PDF point

# Axis calibration in the figure image's own pixels (728 x 402), from labelled ticks at the frame:
X0_PX, X0_VAL = 70, 0.0       # x tick "0" (left frame line)
X1_PX, X1_VAL = 696, 10.0     # x tick "10" (right frame line)
Y0_PX, Y0_VAL = 304, -1.0     # y tick "-1" (bottom frame line)
Y1_PX, Y1_VAL = 75, 5.0       # y tick "5" (top frame line)
LEGEND = (438, 552, 80, 152)  # legend box (x from, x to, y from, y to), excluded from the counts
TOL_PX = 3                    # agreement tolerance, pixels (3 px = 0.079 deg on y)
REF_SEEDS = [1, 2, 3, 7, 22, 42, 100, 5489]   # other noise draws over the same levels, for reference


def x_px(t):
    return X0_PX + (np.asarray(t) - X0_VAL) * (X1_PX - X0_PX) / (X1_VAL - X0_VAL)


def y_px(v):
    return Y0_PX + (np.asarray(v) - Y0_VAL) * (Y1_PX - Y0_PX) / (Y1_VAL - Y0_VAL)


def read_table(name, col):
    rows = list(csv.DictReader(open(HERE / name, encoding="utf-8")))
    return np.array([float(r["Time"]) for r in rows]), np.array([float(r[col]) for r in rows])


def figure_image(doc):
    """The Figure 2b image (the right-hand image of the upper pair on page 10) and its bbox."""
    page = doc[PAGE - 1]
    best = None
    for info in page.get_image_info(xrefs=True):
        x0, y0, x1, y1 = info["bbox"]
        if x0 > 300 and y1 < 560 and (best is None or y0 < best[1][1]):
            best = (info["xref"], fitz.Rect(info["bbox"]))
    pix = fitz.Pixmap(doc, best[0])
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[..., :3].astype(int)
    return page, best[1], img


def column_spans(t, v, cols):
    """For each pixel column c, the lowest and highest image row of the polyline through
    (x_px(t), y_px(v)) within [c - 0.5, c + 0.5]."""
    xs, ys = x_px(t), y_px(v)
    lo = np.full(len(cols), np.nan)
    hi = np.full(len(cols), np.nan)
    for j, c in enumerate(cols):
        a, b = c - 0.5, c + 0.5
        seg = np.flatnonzero((np.maximum(xs[:-1], xs[1:]) >= a) & (np.minimum(xs[:-1], xs[1:]) <= b))
        pts = []
        for s in seg:
            xa, xb, ya, yb = xs[s], xs[s + 1], ys[s], ys[s + 1]
            for xc in (max(a, min(xa, xb)), min(b, max(xa, xb))):
                pts.append(ya + (yb - ya) * (xc - xa) / (xb - xa) if xb != xa else ya)
        if pts:
            lo[j], hi[j] = min(pts), max(pts)
    return lo, hi


def main():
    doc = fitz.open(PDF)
    page, bbox, img = figure_image(doc)
    h, w = img.shape[:2]
    r, g, b = img[..., 0], img[..., 1], img[..., 2]
    pink = (r > 200) & (g < 150) & (b > 120) & (b < 230)
    blue = (r < 80) & (g < 80) & (b > 180)
    yy, xx = np.mgrid[0:h, 0:w]
    inplot = (xx > X0_PX + 1) & (xx < X1_PX - 1) & (yy > Y1_PX + 1) & (yy < Y0_PX - 1)
    legend = (xx >= LEGEND[0]) & (xx <= LEGEND[1]) & (yy >= LEGEND[2]) & (yy <= LEGEND[3])
    pink &= inplot & ~legend
    blue &= inplot & ~legend

    t1, v1 = read_table("table_s1_steady_state_cornering.csv", "rollangle")
    t2, v2 = read_table("supplementary_tables/table_s2.csv", "rollangle")
    cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    gen = np.array([float(c["rollangle_generated"]) for c in cmp_rows])
    reproduced = np.array([c["rollangle_diff"] == "0" or abs(float(c["rollangle_diff"])) < 5e-6 for c in cmp_rows])

    # --- test trace (Table S1) vs pink pixels, column by column: the middle of the pink line's
    # vertical extent against the middle of the span of Table S1's polyline. The same comparison is
    # made for the same levels with other noise draws (MATLAB randn after rng(s)) as a reference.
    cols = np.arange(int(np.ceil(x_px(t1.min()))), int(np.floor(x_px(t1.max()))) + 1)
    pub_cols, pub_mid = [], []
    for c in cols:
        rows = np.flatnonzero(pink[:, c])
        if LEGEND[0] <= c <= LEGEND[1]:
            rows = rows[rows > LEGEND[3]]
        if len(rows):
            pub_cols.append(c)
            pub_mid.append((rows.min() + rows.max()) / 2)
    pub_cols, pub_mid = np.array(pub_cols), np.array(pub_mid)

    def mid_offsets(v):
        lo, hi = column_spans(t1, v, pub_cols)
        ok = ~np.isnan(lo)
        return pub_mid[ok] - (lo[ok] + hi[ok]) / 2

    d1 = mid_offsets(v1)
    n_cols, agree = len(d1), int(np.sum(np.abs(d1) <= TOL_PX))
    level32 = load_levels().astype(np.float32).astype(np.float64)
    ref = {}
    for s in REF_SEEDS:
        d = mid_offsets(level32 + SCALE * matlab_randn(len(v1), s))
        ref[s] = (int(np.sum(np.abs(d) <= TOL_PX)), float(np.median(np.abs(d))))

    # --- 8-DOF trace (Table S2) vs blue pixels
    cols2 = np.arange(int(np.ceil(x_px(t2.min()))), int(np.floor(x_px(t2.max()))) + 1)
    n_blue = agree2 = 0
    for c in cols2:
        rows = np.flatnonzero(blue[:, c])
        if len(rows) == 0 or LEGEND[0] <= c <= LEGEND[1] and rows.min() < LEGEND[3]:
            continue
        tc = X0_VAL + (c - X0_PX) * (X1_VAL - X0_VAL) / (X1_PX - X0_PX)
        n_blue += 1
        agree2 += abs(rows.mean() - y_px(np.interp(tc, t2, v2))) <= TOL_PX

    tol_deg = TOL_PX * (Y1_VAL - Y0_VAL) / (Y0_PX - Y1_PX)
    ref_counts = [ref[s][0] for s in REF_SEEDS]
    ref_meds = [ref[s][1] for s in REF_SEEDS]
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["panel", "plotted", "file values", "pixel columns compared", "agree", "tolerance",
                     "median |offset| (px)", "same levels, other rng seeds: agree", "other seeds: median |offset| (px)"])
        wr.writerow(["Fig. 2b", "pink 'test' line (middle of the line in each pixel column)",
                     f"Table S1 rollangle, {len(v1)} values ({int(reproduced.sum())} reproduced)",
                     n_cols, agree, f"{TOL_PX} px ({tol_deg:.3f} deg)", f"{np.median(np.abs(d1)):.1f}",
                     f"{min(ref_counts)}-{max(ref_counts)}", f"{min(ref_meds):.1f}-{max(ref_meds):.1f}"])
        wr.writerow(["Fig. 2b", "dashed blue '8-DOF' line (middle of the dash in each pixel column)",
                     f"Table S2 rollangle, {len(v2)} values (none reproduced)",
                     n_blue, agree2, f"{TOL_PX} px ({tol_deg:.3f} deg)", "", "", ""])
    print(f"Fig. 2b test line: {agree} of {n_cols} pixel columns within {TOL_PX} px ({tol_deg:.3f} deg) of Table S1 "
          f"rollangle; median |offset| {np.median(np.abs(d1)):.1f} px")
    print(f"  same levels with randn after rng(s), s in {REF_SEEDS}: {min(ref_counts)}-{max(ref_counts)} columns; "
          f"median |offset| {min(ref_meds):.1f}-{max(ref_meds):.1f} px")
    print(f"Fig. 2b 8-DOF line: {agree2} of {n_blue} pixel columns with blue dashes within {TOL_PX} px of Table S2 rollangle")

    # --- overlay image: crop of the PDF page at the figure's bbox
    # crop to the figure's image rows 50-385 (axes, tick labels and axis titles; the image's white
    # top margin lies under a line of page text)
    clip = fitz.Rect(bbox.x0, bbox.y0 + 50 * bbox.height / h, bbox.x1, bbox.y0 + 385 * bbox.height / h)
    pm = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=clip)
    page_img = np.frombuffer(pm.samples, np.uint8).reshape(pm.height, pm.width, pm.n)[..., :3]
    sx = bbox.width / w * ZOOM
    sy = bbox.height / h * ZOOM
    ox, oy = (bbox.x0 - clip.x0) * ZOOM, (bbox.y0 - clip.y0) * ZOOM

    def to_render(px, py):
        return ox + np.asarray(px) * sx, oy + np.asarray(py) * sy

    fig, axes = plt.subplots(1, 2, figsize=(2 * pm.width / 150, pm.height / 150 + 0.9), dpi=150)
    for ax in axes:
        ax.imshow(page_img)
        ax.set_axis_off()
    axes[0].set_title("Figure 2b as published", fontsize=9)
    X2, Y2 = to_render(x_px(t2), y_px(v2))
    axes[1].plot(X2, Y2, color="#1f5fbf", lw=0.8, label=f"Table S2 rollangle (8-DOF), {len(v2)} values")
    X1, Y1 = to_render(x_px(t1), y_px(gen))
    axes[1].plot(X1, Y1, color="#b00000", lw=0.35, alpha=0.9)
    axes[1].scatter(X1[reproduced], Y1[reproduced], s=0.6, color="#b00000", lw=0,
                    label=f"Table S1 rollangle (test), {int(reproduced.sum())} values reproduced by\n"
                          f"level + 0.2 z, MATLAB rng(21); randn")
    axes[1].legend(loc="lower right", fontsize=7, framealpha=0.95, bbox_to_anchor=(0.99, 0.22), markerscale=8)
    axes[1].set_title(f"Fig. 2b: middle of the 'test' line within ±{tol_deg:.2f} deg of Table S1 in {agree} of {n_cols} "
                      f"pixel columns (other noise draws: {min(ref_counts)}-{max(ref_counts)})\n"
                      f"{int(reproduced.sum())} of {len(v1)} Table S1 rollangle values reproduced by level + 0.2 z, "
                      f"MATLAB rng(21); randn", fontsize=8)
    fig.tight_layout()
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_2b_overlay.png", dpi=150)
    print("wrote overlays/figure_2b_overlay.png and figure_comparison.csv")


if __name__ == "__main__":
    main()
