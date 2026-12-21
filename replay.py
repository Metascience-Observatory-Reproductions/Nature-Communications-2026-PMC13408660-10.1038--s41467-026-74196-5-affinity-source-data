"""Regenerate the 800 binding-affinity labels (`*_Y`) in rows 401-500 of the Fig. 3c source data.

One NumPy generator, np.random.default_rng(42), draws 100 standard normals per label column, in
this column order:

    ECloudbind_alpha_Y, ECloudbind_true_Y, dmff_pre_Y, dmff_true_Y,
    psichic_pre_Y, psichic_true_Y, sign_pre_Y, sign_true_Y

Each value is round(mean + sd * z, 4), where mean and sd are np.mean and np.std (ddof=0) of the
same column's first 400 rows. The script computes mean and sd from figure3c_source_data.csv,
checks them against the constants printed in the README, compares every cell, writes
compare.csv and exits non-zero on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# Column order of the draws, with the column letter in both workbooks
# (Summary.xlsx and the Figure 3c sheet of ncomms-Ecloudbind-source-data.xlsx).
COLUMNS = [
    ("ECloudbind_alpha_Y", "W"),
    ("ECloudbind_true_Y", "Z"),
    ("dmff_pre_Y", "I"),
    ("dmff_true_Y", "L"),
    ("psichic_pre_Y", "B"),
    ("psichic_true_Y", "E"),
    ("sign_pre_Y", "P"),
    ("sign_true_Y", "S"),
]

# The constants written into the README program (np.mean / np.std of rows 1-400).
README_CONSTANTS = {
    "ECloudbind_alpha_Y": (5.813924999999999, 1.7717629199119729),
    "ECloudbind_true_Y": (5.813924999999999, 1.7717629199119727),
    "dmff_pre_Y": (5.924452875089645, 1.2919602109334611),
    "dmff_true_Y": (6.300340447425838, 1.4482681632745258),
    "psichic_pre_Y": (5.813925, 1.7717629199119727),
    "psichic_true_Y": (5.813924999999999, 1.7717629199119727),
    "sign_pre_Y": (5.813925003409386, 1.7717629251384954),
    "sign_true_Y": (5.813925003409386, 1.7717629251384954),
}

N_KEEP = 400      # rows 1-400 are kept; rows 401-500 are compared
N_NEW = 100


def main() -> int:
    with open(HERE / "figure3c_source_data.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == N_KEEP + N_NEW

    rng = np.random.default_rng(42)
    out = []
    n_ok = n_all = 0
    const_ok = True
    for draw_block, (col, letter) in enumerate(COLUMNS):
        y = np.array([float(r[col]) for r in rows])
        mean = np.mean(y[:N_KEEP])
        sd = np.std(y[:N_KEEP])
        if (mean, sd) != README_CONSTANTS[col]:
            const_ok = False
            print(f"{col}: mean/sd of rows 1-400 differ from the README constants")
        z = rng.standard_normal(N_NEW)
        gen = mean + sd * z
        ok = np.round(gen, 4) == y[N_KEEP:]
        n_ok += int(ok.sum())
        n_all += N_NEW
        print(f"{col:20s} draws {draw_block * 100:3d}-{draw_block * 100 + 99:3d}  "
              f"mean {mean:.6f}  sd {sd:.6f}  {int(ok.sum())} of {N_NEW} reproduced")
        for i in range(N_NEW):
            r = rows[N_KEEP + i]
            pub = float(r[col])
            d = pub - gen[i]
            out.append({
                "row": r["row"],
                "source_data_xlsx_cell": f"{letter}{r['source_data_xlsx_row']}",
                "summary_xlsx_cell": f"{letter}{r['summary_xlsx_row']}",
                "column": col,
                "draw": draw_block * 100 + i,
                "published": r[col],
                "generated": repr(float(gen[i])),
                "diff": "0" if d == 0 else f"{d:.2e}",
            })

    with open(HERE / "compare.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    print(f"{n_ok} of {n_all} label cells in rows 401-500 reproduced by "
          f"np.random.default_rng(42).standard_normal (round(mean + sd * z, 4))")
    return 0 if (n_ok == n_all and const_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
