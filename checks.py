"""Consistency checks on the Fig. 3c source data that need no random-number generator.

Reads figure3c_source_data.csv (and, where present, figure_comparison.csv written by
make_overlays.py, the saved scans under screen/, and the original workbooks under sources/).
Prints numbered observations.
"""

import csv
import itertools
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "figure3c_source_data.csv")))
RAW = {k: [r[k] for r in rows] for k in rows[0]}
COL = {k: np.array([float(v) for v in vals]) for k, vals in RAW.items()
       if k.endswith(("_Y", "_Y_hat", "_absolute_error"))}
MODELS = ["ECloudbind_alpha", "ECloudbind_true", "dmff_pre", "dmff_true",
          "psichic_pre", "psichic_true", "sign_pre", "sign_true"]
KEEP, NEW = slice(0, 400), slice(400, 500)

# Average.xlsx (Source Data zip, figure3/c/Average.xlsx), sheets MAE and Pearson.
AVERAGE_XLSX = {
    "dmff_true": (1.3017, 0.6042), "dmff_pre": (1.4885, 0.511),
    "sign_true": (1.3089, 0.637), "sign_pre": (1.473, 0.5307),
    "psichic_true": (1.3376, 0.5588), "psichic_pre": (1.4027, 0.4806),
    "ECloudbind_true": (1.2839, 0.6411), "ECloudbind_alpha": (1.3262, 0.6367),
}

n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


def decimals(s):
    return len(s.split(".")[1]) if "." in s else 0


def mae(m, sl):
    return float(np.mean(np.abs(COL[m + "_Y_hat"][sl] - COL[m + "_Y"][sl])))


def pearson(m, sl):
    return float(np.corrcoef(COL[m + "_Y_hat"][sl], COL[m + "_Y"][sl])[0, 1])


# 1. printed precision changes at row 401
obs("Printed precision changes at row 401 in every label and prediction column "
    "(decimal places as stored in the workbook; rows 1-400 vs rows 401-500):")
for m in MODELS:
    for suffix in ("_Y", "_Y_hat"):
        c = m + suffix
        a = [decimals(v) for v in RAW[c][:400]]
        b = [decimals(v) for v in RAW[c][400:]]
        print(f"   {c:24s} rows 1-400: {min(a):2d}-{max(a):2d} decimals   "
              f"rows 401-500: {min(b):2d}-{max(b):2d} decimals, {sum(x == 4 for x in b):3d} of 100 with exactly 4")
print("   (labels in rows 401-500 have at most 4 decimals: a value such as 6.3500 is stored as 6.35)")

# 2. the constants of the recipe are np.mean and np.std (ddof=0) of rows 1-400
obs("The labels in rows 401-500 use the mean and standard deviation of the same column's rows 1-400:")
z = np.random.default_rng(42).standard_normal(800)   # used only to compare ddof choices
for k, m in enumerate(MODELS):
    y = COL[m + "_Y"]
    zz = z[100 * k:100 * k + 100]
    ok0 = int((np.round(y[KEEP].mean() + y[KEEP].std(ddof=0) * zz, 4) == y[NEW]).sum())
    ok1 = int((np.round(y[KEEP].mean() + y[KEEP].std(ddof=1) * zz, 4) == y[NEW]).sum())
    print(f"   {m + '_Y':20s} rows 1-400 mean {y[KEEP].mean():.6f}, sd {y[KEEP].std():.6f}; "
          f"rows 401-500 mean {y[NEW].mean():.6f}, sd {y[NEW].std():.6f}; "
          f"reproduced with np.std ddof=0: {ok0}/100, ddof=1: {ok1}/100")
print("   (this observation uses the generator only to compare the two sd conventions)")

# 3. rows 1-400: six label columns hold the same values in different orders
obs("Rows 1-400 of the PSICHIC, SIGN and E-CloudBind label columns hold one set of 400 values in "
    "six different row orders; the two DMFF label columns hold other values:")
six = ["psichic_pre", "psichic_true", "sign_pre", "sign_true", "ECloudbind_alpha", "ECloudbind_true"]
for a, b in itertools.combinations(six, 2):
    ya, yb = COL[a + "_Y"][KEEP], COL[b + "_Y"][KEEP]
    sorted_diff = np.abs(np.sort(ya) - np.sort(yb)).max()
    same_row = int((np.abs(ya - yb) < 1e-3).sum())
    print(f"   {a:16s} vs {b:16s}: sorted values differ by at most {sorted_diff:.1e}; "
          f"equal in the same row: {same_row} of 400")
print(f"   dmff_pre vs dmff_true: sorted values differ by up to "
      f"{np.abs(np.sort(COL['dmff_pre_Y'][KEEP]) - np.sort(COL['dmff_true_Y'][KEEP])).max():.3f}")
print("   Row 1 example: psichic_pre_Y = %s, psichic_true_Y = %s, ECloudbind_true_Y = %s"
      % (RAW["psichic_pre_Y"][0], RAW["psichic_true_Y"][0], RAW["ECloudbind_true_Y"][0]))

# 4. absolute error column
obs("The *_absolute_error cells equal |Y_hat - Y| of their row to within 1e-6, except three sign_pre rows:")
for m in MODELS:
    d = np.abs(np.abs(COL[m + "_Y_hat"] - COL[m + "_Y"]) - COL[m + "_absolute_error"])
    bad = [int(i) + 1 for i in np.where(d > 1e-5)[0]]
    print(f"   {m:18s} largest |abs_error - |Y_hat - Y||: rows 1-400 {d[KEEP].max():.1e}, "
          f"rows 401-500 {d[NEW].max():.1e}" + (f"  (rows {bad} differ by {[round(float(d[i - 1]), 3) for i in bad]})" if bad else ""))


# 5. predictions in rows 401-500
def two_lines(m):
    y, h = COL[m + "_Y"][NEW], COL[m + "_Y_hat"][NEW]
    best = None
    for i, j in itertools.combinations(range(100), 2):
        if abs(y[i] - y[j]) < 1:
            continue
        b = (h[j] - h[i]) / (y[j] - y[i])
        k = len(set(np.round(h - b * y, 3)))
        if best is None or k < best[0]:
            best = (k, b)
    k, b = best
    levels = sorted(set(np.round(h - b * y, 2)))
    lab = np.array([levels.index(v) for v in np.round(h - b * y, 2)])
    A = np.column_stack([y] + [(lab == L).astype(float) for L in range(len(levels))])
    coef = np.linalg.lstsq(A, h, rcond=None)[0]
    res = h - A @ coef
    return k, coef, lab, res


obs("The predictions (Y_hat) in rows 401-500 are not generator draws. In 7 of 8 columns they lie "
    "on two (sign_pre: three) parallel straight lines against the reproduced label Y, and the "
    "line is chosen by the label's size: low labels get the upper line (Y_hat above Y), high labels "
    "the lower line. They are not reproduced here (see Not explained):")
for m in MODELS:
    k, coef, lab, res = two_lines(m)
    y = COL[m + "_Y"][NEW]
    if k > 5:
        print(f"   {m:18s} no line structure: {k} distinct offsets among 100 rows")
        continue
    groups = [(y[lab == L].min(), y[lab == L].max(), int((lab == L).sum())) for L in range(len(coef) - 1)]
    g = "; ".join(f"intercept {coef[1 + L]:.4f}: {c} rows, Y {lo:.2f}-{hi:.2f}"
                  for L, (lo, hi, c) in enumerate(groups))
    print(f"   {m:18s} Y_hat = {coef[0]:.5f} * Y + intercept; {g}; largest residual {np.abs(res).max():.1e}")

# 6. MAE and Pearson
obs("MAE and Pearson r of Y_hat against Y, by row range, and the values in Average.xlsx "
    "(the Fig. 3c bar values in the Source Data zip):")
print(f"   {'column':18s} {'Average.xlsx':>14s}  {'MAE 1-400':>9s} {'401-500':>8s} {'1-500':>8s}   "
      f"{'r 1-400':>8s} {'401-500':>8s} {'1-500':>8s}")
match500 = match400 = 0
for m in MODELS:
    am, ap = AVERAGE_XLSX[m]
    v = [mae(m, KEEP), mae(m, NEW), mae(m, slice(0, 500)), pearson(m, KEEP), pearson(m, NEW),
         pearson(m, slice(0, 500))]
    match500 += (round(v[2], 4) == am) + (round(v[5], 4) == ap)
    match400 += (round(v[0], 4) == am) + (round(v[3], 4) == ap)
    print(f"   {m:18s} {am:6.4f} {ap:6.4f}   {v[0]:8.4f} {v[1]:8.4f} {v[2]:8.4f}   "
          f"{v[3]:8.4f} {v[4]:8.4f} {v[5]:8.4f}")
print(f"   Average.xlsx equals the rows 1-500 value rounded to 4 decimals in {match500} of 16 cells "
      f"and the rows 1-400 value in {match400} of 16")
print(f"   (the two rounding misses: psichic_true MAE {mae('psichic_true', slice(0, 500)):.7f} printed "
      f"1.3376, ECloudbind_alpha MAE {mae('ECloudbind_alpha', slice(0, 500)):.7f} printed 1.3262)")
same_mae = [m for m in MODELS if round(mae(m, KEEP), 4) == round(mae(m, NEW), 4)]
print(f"   MAE of rows 401-500 equals MAE of rows 1-400 to 4 decimals in {len(same_mae)} of 8 columns: "
      + ", ".join(same_mae))
print(f"   Pearson r of rows 401-500 alone: {min(pearson(m, NEW) for m in MODELS):.3f}-"
      f"{max(pearson(m, NEW) for m in MODELS):.3f}; rows 1-400: "
      f"{min(pearson(m, KEEP) for m in MODELS):.3f}-{max(pearson(m, KEEP) for m in MODELS):.3f}")

# 7. the differences reported in the text and in the panel
obs("The AlphaFold-minus-experimental differences the paper reports (Results text; numbers printed "
    "in Fig. 3c), recomputed from rows 1-500 and from rows 1-400 only:")
pairs = [("PSICHIC", "psichic_pre", "psichic_true", 0.065, 0.078),
         ("DMFF", "dmff_pre", "dmff_true", 0.187, 0.093),
         ("E-CloudBind", "ECloudbind_alpha", "ECloudbind_true", 0.042, 0.004),
         ("SIGN", "sign_pre", "sign_true", 0.164, 0.106)]
for name, af, ex, pm, pp in pairs:
    d500 = (mae(af, slice(0, 500)) - mae(ex, slice(0, 500)),
            pearson(ex, slice(0, 500)) - pearson(af, slice(0, 500)))
    d400 = (mae(af, KEEP) - mae(ex, KEEP), pearson(ex, KEEP) - pearson(af, KEEP))
    print(f"   {name:12s} printed MAE +{pm:.3f}, Pearson -{pp:.3f};  rows 1-500: +{d500[0]:.3f}, "
          f"-{d500[1]:.3f};  rows 1-400: +{d400[0]:.3f}, -{d400[1]:.3f}")
print("   The Fig. 3c caption says 'a deviation of only 0.012 MAE units between sources' for "
      "E-CloudBind; the panel and the Results text print 0.042.")

# 8. figure comparison
fc = HERE / "figure_comparison.csv"
if fc.exists():
    t = list(csv.DictReader(open(fc)))
    obs("Fig. 3c compared with the file (make_overlays.py; axes calibrated from the vector tick "
        "labels, bar heights from the vector markers at the bar tops, about +-0.04 MAE and +-0.005 "
        "Pearson):")
    for r in t:
        extra = (f"; highest dot {r['highest_dot_value']} vs file max {r['file_max_absolute_error']} "
                 f"(x{r['highest_dot_over_file_max']})" if r["highest_dot_value"] else "")
        print(f"   {r['panel']:11s} {r['model']:19s} {r['structure']:12s} file {r['file_value_rows_1_500']}  "
              f"plotted {r['plotted_value']}  ({r['plotted_minus_file']}, x{r['plotted_over_file']}){extra}")
    rm = [float(r["plotted_over_file"]) for r in t if r["panel"] == "3c MAE"]
    rd = [float(r["highest_dot_over_file_max"]) for r in t if r["panel"] == "3c MAE"]
    print(f"   MAE bars: plotted/file {min(rm):.3f}-{max(rm):.3f}; highest dots: {min(rd):.3f}-{max(rd):.3f}")
    for panel, tol in (("3c MAE", 0.04), ("3c Pearson", 0.005)):
        d = [abs(float(r["plotted_minus_file"])) for r in t if r["panel"] == panel]
        print(f"   {panel}: {sum(x <= tol for x in d)} of {len(d)} bars within +-{tol} of the rows 1-500 "
              f"value; largest difference {max(d):.3f}")
    for name, af, ex, pm, pp in pairs:
        g = {r["file_columns"]: r for r in t}
        pex = [float(r["plotted_value"]) for r in t if r["panel"] == "3c Pearson" and r["file_columns"] == ex][0]
        paf = [float(r["plotted_value"]) for r in t if r["panel"] == "3c Pearson" and r["file_columns"] == af][0]
        print(f"   {name:12s} Pearson bars as plotted differ by {pex - paf:.3f}; printed above them: {pp:.3f}")

# 9. other values in the Source Data zip
scan = HERE / "screen" / "stream_scan_output.txt"
if scan.exists():
    txt = scan.read_text()
    hits = [l for l in txt.splitlines() if l.startswith("HIT")]
    ncol = re.search(r"columns scanned (\d+)", txt).group(1)
    where = sorted({re.search(r"\('([^']+)', '([^']*)'", h).group(1, 2) for h in hits})
    obs(f"Same-stream search over the whole Source Data zip (screen/stream_scan.py: every numeric "
        f"column of every CSV and XLSX, {ncol} columns, 20-value windows against the first 4,000 "
        f"default_rng(42) normal and uniform draws, |r| > 0.9999): {len(hits)} windows match, all in "
        f"the eight label columns of " + " and ".join(f"{f} [{s}]" for f, s in where) + ".")

# 10. the two workbooks, if the Source Data zip has been unpacked under sources/
src = HERE / "sources" / "moesm5" / "Source Data_rev"
if src.exists():
    import openpyxl
    s = list(openpyxl.load_workbook(src / "figure3" / "c" / "Summary.xlsx").active.iter_rows(values_only=True))
    f = list(openpyxl.load_workbook(src / "ncomms-Ecloudbind-source-data.xlsx")["Figure 3c"].iter_rows(values_only=True))
    same = s == f[1:]
    hdr = [h for h in s[0] if h]
    idx = [i for i, h in enumerate(s[0]) if h]
    csv_ok = all(float(s[k + 1][i]) == float(rows[k][h]) for k in range(500) for i, h in zip(idx, hdr))
    av = openpyxl.load_workbook(src / "figure3" / "c" / "Average.xlsx")
    avg_ok = True
    # each model's row holds its two values in the order True, AlphaFold
    row_names = {"DMFF": "dmff", "SIGN": "sign", "PSICHIC": "psichic", "Ours": "ECloudbind"}
    for sheet, j in (("MAE", 0), ("Pearson", 1)):
        for r in list(av[sheet].iter_rows(values_only=True))[1:]:
            p = row_names[r[0]]
            vals = [v for v in r[1:] if v is not None]
            af = p + ("_alpha" if p == "ECloudbind" else "_pre")
            avg_ok &= vals == [AVERAGE_XLSX[p + "_true"][j], AVERAGE_XLSX[af][j]]
    obs(f"Source workbooks: Summary.xlsx equals sheet 'Figure 3c' of ncomms-Ecloudbind-source-data.xlsx "
        f"below its title row: {same}; figure3c_source_data.csv equals Summary.xlsx in all 12,000 cells: "
        f"{csv_ok}; the Average.xlsx constants above equal the workbook: {avg_ok}")
