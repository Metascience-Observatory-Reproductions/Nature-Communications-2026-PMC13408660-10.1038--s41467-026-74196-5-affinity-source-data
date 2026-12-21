"""Draw the Fig. 3c source-data values on the published Fig. 3c and count the agreement.

Reads sources/10.1038--s41467-026-74196-5.pdf (page 5, Fig. 3), figure3c_source_data.csv and
compare.csv. Writes overlays/figure_3c_overlay.png and figure_comparison.csv.

Fig. 3c has two bar charts: MAE (left axis 0.0-6.0, with every per-complex absolute error
drawn as a dot) and Pearson (axis 0.0-0.8), each with an Experimental (hatched) and an
AlphaFold (plain) bar per model. The bars and dots are a raster image; the tick labels and the
round markers at the bar tops are vector objects in the PDF.

Axis calibration: the centre of each vector tick label (0.0 and 6.0 on the MAE axis, 0.0 and
0.8 on the Pearson axis), read from the PDF text. Nothing is fitted to the data.
Plotted bar heights: the centres of the vector round markers drawn at the bar tops.
Highest dot per group: the highest dark pixel of the raster within +-3 pt of the bar centre.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1038--s41467-026-74196-5.pdf"
PAGE = 4                      # 0-based: page 5 of the article
CLIP = fitz.Rect(196.5, 194, 404, 326)   # panel c, in PDF points
ZOOM = 6                      # pixels per point

# Bar order left to right in each chart, with the file's column prefix.
MODELS = [("Ours (E-CloudBind)", "ECloudbind"), ("DMFF", "dmff"), ("PSICHIC", "psichic"),
          ("SIGN", "sign")]
SOURCES = [("Experimental", "true"), ("AlphaFold", None)]   # None: 'alpha' for ours, else 'pre'


def file_column(prefix, source):
    if source == "Experimental":
        return f"{prefix}_true"
    return f"{prefix}_alpha" if prefix == "ECloudbind" else f"{prefix}_pre"


def tick_calibration(page):
    """value = a + b * y_pt from the centres of the vector tick labels of each axis."""
    words = page.get_text("words")
    axes = {}
    for name, (x0, x1) in {"MAE": (195, 207), "Pearson": (299, 310)}.items():
        ticks = []
        for w in words:
            if x0 <= w[0] <= x1 and 205 < w[1] < 312:
                try:
                    ticks.append((float(w[4]), (w[1] + w[3]) / 2))
                except ValueError:
                    pass
        ticks.sort()
        (v_lo, y_lo), (v_hi, y_hi) = ticks[0], ticks[-1]
        b = (v_hi - v_lo) / (y_hi - y_lo)
        axes[name] = {"a": v_lo - b * y_lo, "b": b, "ticks": ticks}
    return axes


def bar_markers(page):
    """Centres of the round markers drawn at the bar tops, split into the two charts."""
    pts = []
    for d in page.get_drawings():
        r = d["rect"]
        kinds = [it[0] for it in d["items"]]
        if kinds.count("c") == 4 and 4 < r.width < 6 and CLIP.contains(r):
            pts.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    mae = [p for p in pts if p[0] < 305]
    pear = [p for p in pts if p[0] > 305]
    assert len(mae) == 8 and len(pear) == 8, (len(mae), len(pear))
    return mae, pear


def raster(page):
    """The embedded Fig. 3 image as an array, with its placement on the page."""
    for img in page.get_images(full=True):
        if img[2] == 1636:
            pix = fitz.Pixmap(page.parent, img[0])
            arr = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
            bbox = page.get_image_bbox(img)
            return arr[:, :, :3].astype(int), bbox
    raise RuntimeError("Fig. 3 image not found")


def main():
    rows = list(csv.DictReader(open(HERE / "figure3c_source_data.csv")))
    reproduced = {(r["row"], r["column"]) for r in csv.DictReader(open(HERE / "compare.csv"))
                  if r["diff"] == "0" or abs(float(r["diff"])) <= 5e-5}
    col = {k: np.array([float(r[k]) for r in rows]) for k in rows[0] if k.endswith(("_Y", "_Y_hat", "_absolute_error"))}

    doc = fitz.open(PDF)
    page = doc[PAGE]
    cal = tick_calibration(page)
    mae_pts, pear_pts = bar_markers(page)
    img, bbox = raster(page)
    sx = img.shape[1] / bbox.width
    sy = img.shape[0] / bbox.height
    dark = img.sum(axis=2) < 600

    def val(axis, y):
        return cal[axis]["a"] + cal[axis]["b"] * y

    def ypt(axis, v):
        return (v - cal[axis]["a"]) / cal[axis]["b"]

    table = []
    k = 0
    for model, prefix in MODELS:
        for source, _ in SOURCES:
            c = file_column(prefix, source)
            y, h, e = col[c + "_Y"], col[c + "_Y_hat"], col[c + "_absolute_error"]
            stats = {
                "MAE": (np.mean(np.abs(h - y)), np.mean(np.abs(h[:400] - y[:400]))),
                "Pearson": (np.corrcoef(h, y)[0, 1], np.corrcoef(h[:400], y[:400])[0, 1]),
            }
            for axis, pts in (("MAE", mae_pts), ("Pearson", pear_pts)):
                x, yy = pts[k]
                plotted = val(axis, yy)
                f500, f400 = stats[axis]
                rec = {"panel": f"3c {axis}", "model": model, "structure": source,
                       "file_columns": c, "n_file_rows": 500,
                       "file_value_rows_1_500": f"{f500:.4f}",
                       "file_value_rows_1_400": f"{f400:.4f}",
                       "plotted_value": f"{plotted:.4f}",
                       "plotted_minus_file": f"{plotted - f500:+.4f}",
                       "plotted_over_file": f"{plotted / f500:.3f}",
                       "bar_x_pt": f"{x:.2f}", "marker_y_pt": f"{yy:.2f}"}
                if axis == "MAE":
                    # highest dot of the group in the raster, within +-3 pt of the bar centre
                    xa = int((x - 3 - bbox.x0) * sx)
                    xb = int((x + 3 - bbox.x0) * sx)
                    ya = int((205 - bbox.y0) * sy)
                    yb = int((305 - bbox.y0) * sy)
                    hit = np.where(dark[ya:yb, xa:xb].any(axis=1))[0]
                    top_pt = bbox.y0 + (ya + hit[0]) / sy
                    rec["highest_dot_value"] = f"{val(axis, top_pt):.3f}"
                    rec["file_max_absolute_error"] = f"{e.max():.3f}"
                    rec["highest_dot_over_file_max"] = f"{val(axis, top_pt) / e.max():.3f}"
                else:
                    rec["highest_dot_value"] = rec["file_max_absolute_error"] = ""
                    rec["highest_dot_over_file_max"] = ""
                table.append(rec)
            k += 1

    with open(HERE / "figure_comparison.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)

    # ---------------- overlay image ----------------
    pix = page.get_pixmap(matrix=fitz.Matrix(ZOOM, ZOOM), clip=CLIP)
    base = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]

    def to_px(xp, yp):
        return (xp - CLIP.x0) * ZOOM, (yp - CLIP.y0) * ZOOM

    fig, axs = plt.subplots(1, 2, figsize=(2 * base.shape[1] / 150, base.shape[0] / 150 + 0.9), dpi=150)
    for a in axs:
        a.imshow(base)
        a.set_axis_off()
    axs[0].set_title("Fig. 3c as published", fontsize=9)
    ratios = [float(r["plotted_over_file"]) for r in table if r["panel"] == "3c MAE"]
    axs[1].set_title(
        "Fig. 3c with the source-data values drawn on top (axes calibrated from the tick labels)\n"
        f"MAE bars read {min(ratios):.2f}-{max(ratios):.2f} x the file's MAE; "
        "Pearson bars: see figure_comparison.csv", fontsize=8)
    ax = axs[1]
    k = 0
    for model, prefix in MODELS:
        for source, _ in SOURCES:
            c = file_column(prefix, source)
            e = col[c + "_absolute_error"]
            x, _ = mae_pts[k]
            # each absolute error as a short dash across the group's column
            for i, v in enumerate(e):
                gen = (str(i + 1), c + "_Y") in reproduced
                xp0, yp = to_px(x - 2.2, ypt("MAE", v))
                xp1, _ = to_px(x + 2.2, ypt("MAE", v))
                ax.plot([xp0, xp1], [yp, yp], color="red" if gen else "#1f4fd1",
                        lw=0.35, alpha=0.8 if gen else 0.35, zorder=3 if gen else 2)
            for axis, pts in (("MAE", mae_pts), ("Pearson", pear_pts)):
                rec = [r for r in table if r["panel"] == f"3c {axis}" and r["file_columns"] == c][0]
                xb, _ = pts[k]
                xp, yp = to_px(xb, ypt(axis, float(rec["file_value_rows_1_500"])))
                xl, _ = to_px(xb - 3.6, 0)
                xr, _ = to_px(xb + 3.6, 0)
                ax.plot([xl, xr], [yp, yp], color="black", lw=1.2, zorder=5)
                ax.plot(xp, yp, marker="D", mfc="none", mec="black", ms=5, mew=1.0, zorder=6)
            k += 1
    from matplotlib.lines import Line2D
    handles = [
        Line2D([], [], color="red", lw=1, label="absolute error, rows 401-500 (labels reproduced by default_rng(42))"),
        Line2D([], [], color="#1f4fd1", lw=1, alpha=0.6, label="absolute error, rows 1-400"),
        Line2D([], [], color="black", marker="D", mfc="none", lw=1.2,
               label="MAE / Pearson recomputed from all 500 rows"),
    ]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.13), ncol=3, fontsize=6,
              frameon=False)
    (HERE / "overlays").mkdir(exist_ok=True)
    fig.savefig(HERE / "overlays" / "figure_3c_overlay.png", dpi=150, bbox_inches="tight")
    print("wrote overlays/figure_3c_overlay.png and figure_comparison.csv")
    for r in table:
        print(f"{r['panel']:11s} {r['model']:19s} {r['structure']:12s} file {r['file_value_rows_1_500']}"
              f"  plotted {r['plotted_value']}  ratio {r['plotted_over_file']}"
              + (f"  highest dot {r['highest_dot_value']} / file max {r['file_max_absolute_error']}"
                 if r['highest_dot_value'] else ""))


if __name__ == "__main__":
    main()
