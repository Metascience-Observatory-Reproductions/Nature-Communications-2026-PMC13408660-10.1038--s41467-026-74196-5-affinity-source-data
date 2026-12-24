# Reproducing data in "An electron-density point-cloud framework for robust protein-ligand interaction prediction" with a random number generator

**Summary**

- The Fig. 3c source data list 500 protein-ligand pairs, each with a binding-affinity label (`Y`), a model prediction (`Y_hat`) and an absolute error for four models on experimental and AlphaFold2 structures. In rows 401-500, all 800 label cells (eight `*_Y` columns × 100 rows) are reproduced exactly by NumPy's `np.random.default_rng(42).standard_normal`.
- The recipe is `round(mean + sd * z, 4)`, where `mean` and `sd` are `np.mean` and `np.std` of the same column's rows 1-400. One generator draws the eight columns one after another (draws 0-799).
- The paper presents these rows as per-complex results behind Fig. 3c ("Source data are provided with this paper"). It says nothing about simulated or added rows.
- The bar values in the source data's `Average.xlsx`, and the AlphaFold-minus-experimental differences printed in Fig. 3c and in the Results text, all match statistics computed from all 500 rows, including the 100 reproduced ones. In rows 401-500, in 7 of 8 columns the predictions lie on two (`sign_pre`: three) parallel straight lines against the reproduced labels; `ECloudbind_alpha_Y_hat` shows no such structure. The MAE of rows 401-500 equals the MAE of rows 1-400 to four decimals in 4 of 8 columns.

## Paper

Yujian Liu, Yutong Wang, Qingquan Wang, Meitang Peng, Yuan Chen, Yuechuan Lin, Dongxu Shen, Xiaoli Liu, Shidang Xu, Bin Liu. "An electron-density point-cloud framework for robust protein-ligand interaction prediction". *Nature Communications* 17, 7424 (2026). [doi:10.1038/s41467-026-74196-5](https://doi.org/10.1038/s41467-026-74196-5) · [Europe PMC](https://europepmc.org/article/PMC/PMC13408660)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's Source Data file (`41467_2026_74196_MOESM5_ESM.zip`, linked as "Source Data" on the [article page](https://doi.org/10.1038/s41467-026-74196-5); also at <https://pmc-oa-opendata.s3.amazonaws.com/PMC13408660.1/41467_2026_74196_MOESM5_ESM.zip>). In it, open `Source Data_rev/ncomms-Ecloudbind-source-data.xlsx`, sheet `Figure 3c`: the headers are in row 2 and the 500 data rows in rows 3-502. The reproduced cells are rows 403-502 of the eight label columns B, E, I, L, P, S, W and Z (`psichic_pre_Y`, `psichic_true_Y`, `dmff_pre_Y`, `dmff_true_Y`, `sign_pre_Y`, `sign_true_Y`, `ECloudbind_alpha_Y`, `ECloudbind_true_Y`). The same 500 rows are in `Source Data_rev/figure3/c/Summary.xlsx`, `Sheet1`, rows 2-501 (reproduced cells: rows 402-501). `figure3c_source_data.csv` in this repository transcribes all 500 rows and 24 columns of that sheet, with both workbooks' row numbers.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13408660-10.1038--s41467-026-74196-5-affinity-source-data.git
   cd Nature-Communications-2026-PMC13408660-10.1038--s41467-026-74196-5-affinity-source-data
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's `default_rng` (PCG64 with the ziggurat normal sampler), whose output for a given seed has been stable since NumPy 1.17.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   ECloudbind_alpha_Y   draws   0- 99  mean 5.813925  sd 1.771763  100 of 100 reproduced
   ECloudbind_true_Y    draws 100-199  mean 5.813925  sd 1.771763  100 of 100 reproduced
   dmff_pre_Y           draws 200-299  mean 5.924453  sd 1.291960  100 of 100 reproduced
   dmff_true_Y          draws 300-399  mean 6.300340  sd 1.448268  100 of 100 reproduced
   psichic_pre_Y        draws 400-499  mean 5.813925  sd 1.771763  100 of 100 reproduced
   psichic_true_Y       draws 500-599  mean 5.813925  sd 1.771763  100 of 100 reproduced
   sign_pre_Y           draws 600-699  mean 5.813925  sd 1.771763  100 of 100 reproduced
   sign_true_Y          draws 700-799  mean 5.813925  sd 1.771763  100 of 100 reproduced
   800 of 800 label cells in rows 401-500 reproduced by np.random.default_rng(42).standard_normal (round(mean + sd * z, 4))
   ```
   Success is the last line `800 of 800 ...` and exit status 0. It writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a Python session:
   ```python
   import numpy as np
   z = np.random.default_rng(42).standard_normal(800)
   print(round(5.813924999999999 + 1.7717629199119729 * z[0], 4))  # ECloudbind_alpha_Y, row 401
   print(round(5.813924999999999 + 1.7717629199119729 * z[1], 4))  # ECloudbind_alpha_Y, row 402
   print(round(5.813925 + 1.7717629199119727 * z[400], 4))         # psichic_pre_Y, row 401
   print(round(5.813925 + 1.7717629199119727 * z[401], 4))         # psichic_pre_Y, row 402
   print(round(5.924452875089645 + 1.2919602109334611 * z[200], 4)) # dmff_pre_Y, row 401
   ```
   It prints `6.3538`, `3.9713`, `5.4957`, `6.1626`, `6.3606`. In sheet `Figure 3c` of `ncomms-Ecloudbind-source-data.xlsx` these are cells W403 (6.3538), W404 (3.9713), B403 (5.4957), B404 (6.1626) and I403 (6.3606).

## Dataset

The Fig. 3c caption: "Structural robustness across experimental and AF2 predictions. For every model, paired bars report mean absolute error (MAE, left) and Pearson correlation coefficient (Pearson, right). E-CloudBind attains both the lowest MAE and the highest Pearson on experimental as well as AF2 structures, with a deviation of only 0.012 MAE units between sources."

The Results text: "each ligand-target pair was re-evaluated by substituting the protein structure with its corresponding AlphaFold2 prediction, allowing quantification of performance shifts". It reports that PSICHIC showed "an MAE increase of 0.065 and a decline of 0.078 in Pearson correlation coefficient", DMFF "MAE increasing by 0.187 and Pearson correlation coefficient decreasing by 0.093", and E-CloudBind "only a modest increase in MAE of 0.042 and a negligible reduction in Pearson correlation coefficient of 0.004".

Data availability: "Source data are provided with this paper."

The sheet has one block of three columns per model and structure source: `<model>_<source>_Y_hat` (prediction), `<model>_<source>_Y` (label) and `<model>_<source>_absolute_error`. `true` is the experimental structure; `pre` (`alpha` for E-CloudBind, "Ours" in the figure) is the AlphaFold2 structure. The paper's random elements (a random train/test split, random coordinate corruption in Fig. 4f, molecular dynamics) do not concern these labels.

## Finding

```python
import csv

import numpy as np

rng = np.random.default_rng(42)

# Each label column: 100 normal draws scaled by the mean and standard deviation
# (np.mean, np.std) of that column's rows 1-400, rounded to 4 decimals.
labels = {}

# ECloudbind_alpha_Y (E-CloudBind, AlphaFold2 structures), rows 401-500: draws 0-99
labels["ECloudbind_alpha_Y"] = np.round(5.813924999999999 + 1.7717629199119729 * rng.standard_normal(100), 4)

# ECloudbind_true_Y (E-CloudBind, experimental structures): draws 100-199
labels["ECloudbind_true_Y"] = np.round(5.813924999999999 + 1.7717629199119727 * rng.standard_normal(100), 4)

# dmff_pre_Y (DMFF, AlphaFold2): draws 200-299
labels["dmff_pre_Y"] = np.round(5.924452875089645 + 1.2919602109334611 * rng.standard_normal(100), 4)

# dmff_true_Y (DMFF, experimental): draws 300-399
labels["dmff_true_Y"] = np.round(6.300340447425838 + 1.4482681632745258 * rng.standard_normal(100), 4)

# psichic_pre_Y (PSICHIC, AlphaFold2): draws 400-499
labels["psichic_pre_Y"] = np.round(5.813925 + 1.7717629199119727 * rng.standard_normal(100), 4)

# psichic_true_Y (PSICHIC, experimental): draws 500-599
labels["psichic_true_Y"] = np.round(5.813924999999999 + 1.7717629199119727 * rng.standard_normal(100), 4)

# sign_pre_Y (SIGN, AlphaFold2): draws 600-699
labels["sign_pre_Y"] = np.round(5.813925003409386 + 1.7717629251384954 * rng.standard_normal(100), 4)

# sign_true_Y (SIGN, experimental): draws 700-799
labels["sign_true_Y"] = np.round(5.813925003409386 + 1.7717629251384954 * rng.standard_normal(100), 4)

# Write rows 401-500
with open("rows_401_500_labels.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["row"] + list(labels))
    for i in range(100):
        writer.writerow([401 + i] + [labels[name][i] for name in labels])
```

- **Distribution.** Normal, with each column's own mean and standard deviation of rows 1-400 (population formula, `np.std` with `ddof=0`; the sample formula reproduces at most 5 of 100 per column, `checks.py` observation 2). Six of the eight columns hold the same 400 values in rows 1-400, so they share a mean of 5.813925 and an sd of 1.771763; the two DMFF columns have their own.
- **Stream positions.** One generator, seeded once with 42, draws 100 values per column in the order above: draws 0-799 with no gap.
- **Rounding.** Four decimals; trailing zeros are not stored (6.3500 is stored as 6.35).
- **Derived columns.** Each `*_absolute_error` cell in rows 401-500 equals `|Y_hat - Y|` of its row to within 2e-15. The `Y_hat` predictions in rows 401-500 are not draws from this stream and are not reproduced (see "Not explained").
- The paper does not say that any rows were simulated or added.

To run and check it, see "How to reproduce".

## Published vs generated values

From `compare.csv` (first two and last row of each column; published as stored, generated rounded to 4 decimals; cells in `ncomms-Ecloudbind-source-data.xlsx`, sheet `Figure 3c`):

<table>
<tr><th rowspan="2">column (cells)</th><th rowspan="2">draws</th><th colspan="2">row 401</th><th colspan="2">row 402</th><th colspan="2">row 500</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td><code>ECloudbind_alpha_Y</code> (W403:W502)</td><td>0-99</td><td>6.3538</td><td>6.3538</td><td>3.9713</td><td>3.9713</td><td>4.2096</td><td>4.2096</td></tr>
<tr><td><code>ECloudbind_true_Y</code> (Z403:Z502)</td><td>100-199</td><td>5.1439</td><td>5.1439</td><td>8.1158</td><td>8.1158</td><td>5.5243</td><td>5.5243</td></tr>
<tr><td><code>dmff_pre_Y</code> (I403:I502)</td><td>200-299</td><td>6.3606</td><td>6.3606</td><td>7.7429</td><td>7.7429</td><td>6.3482</td><td>6.3482</td></tr>
<tr><td><code>dmff_true_Y</code> (L403:L502)</td><td>300-399</td><td>8.802</td><td>8.8020</td><td>4.0789</td><td>4.0789</td><td>5.2798</td><td>5.2798</td></tr>
<tr><td><code>psichic_pre_Y</code> (B403:B502)</td><td>400-499</td><td>5.4957</td><td>5.4957</td><td>6.1626</td><td>6.1626</td><td>3.165</td><td>3.1650</td></tr>
<tr><td><code>psichic_true_Y</code> (E403:E502)</td><td>500-599</td><td>8.2304</td><td>8.2304</td><td>7.4</td><td>7.4000</td><td>2.6691</td><td>2.6691</td></tr>
<tr><td><code>sign_pre_Y</code> (P403:P502)</td><td>600-699</td><td>6.7271</td><td>6.7271</td><td>4.7907</td><td>4.7907</td><td>5.4576</td><td>5.4576</td></tr>
<tr><td><code>sign_true_Y</code> (S403:S502)</td><td>700-799</td><td>7.7858</td><td>7.7858</td><td>5.3797</td><td>5.3797</td><td>5.8829</td><td>5.8829</td></tr>
</table>

All 800 cells: `compare.csv`.

## Figure 3c compared with the source data

Fig. 3c is a raster image in the PDF; its tick labels and the round markers at the bar tops are vector objects. `make_overlays.py` calibrates each axis from the centres of its tick labels (0.0 and 6.0; 0.0 and 0.8), reads each bar's height from its marker, and compares it with the statistic recomputed from all 500 rows (`figure_comparison.csv`, `checks.py` observation 8). Reading accuracy is about ±0.04 MAE units and ±0.005 Pearson.

| panel | bars | file values | bars within tolerance | tolerance |
|---|---|---|---|---|
| Fig. 3c MAE | 8 | 8 MAEs from 500 rows each | 0 of 8 | ±0.04 |
| Fig. 3c Pearson | 8 | 8 Pearson r from 500 rows each | 1 of 8 | ±0.005 |

- **MAE.** Every bar reads 1.120-1.137 times the file's MAE (for example E-CloudBind experimental: file 1.2839, bar 1.4446). The highest dot of each group reads 1.113-1.121 times the file's largest absolute error. Bars and dots are both higher than the file by a near-constant factor. The tick labels may not line up with the raster's own scale, but the image has no tick marks to check this against.
- **Pearson.** The experimental bars read within -0.034 to +0.021 of the file. The AlphaFold bars of DMFF, PSICHIC and SIGN read 0.057-0.091 lower than the file. As plotted, those three pairs of bars differ by 0.160, 0.134 and 0.181, while the numbers printed above them (and the file) give 0.093, 0.078 and 0.106.
- The numbers printed in the panel (MAE differences 0.042, 0.187, 0.065, 0.164; Pearson 0.004, 0.093, 0.078, 0.106) equal the differences computed from all 500 rows of the file.

## Figure overlays

Short red dashes: absolute errors of rows 401-500 (the rows whose labels are reproduced). Blue dashes: rows 1-400. Black diamond and bar: MAE or Pearson recomputed from all 500 rows, at the tick-label calibration.

![Fig. 3c: published, and with the source data values drawn on top](overlays/figure_3c_overlay.png)

Fig. 3c of Liu et al. 2026 (CC BY 4.0), with the source data values drawn on top.

## Supporting observations

`python checks.py` prints these, numbered:

1. **Precision changes at row 401.** In rows 1-400 the labels have 0-2 decimals (PSICHIC, E-CloudBind) or float32-style long decimals (DMFF, SIGN), and the predictions have up to 7 decimals or float32-style values. In rows 401-500 every label has at most 4 decimals (84-94 of 100 per column have exactly 4) and every prediction has 11-17 decimals.
2. **The constants are the rows 1-400 statistics** of the same column (`np.std` with `ddof=0`).
3. **Six label columns share one set of values.** Rows 1-400 of the PSICHIC, SIGN and E-CloudBind label columns hold the same 400 values (to 4.6e-07) in six different row orders, with 0-8 rows agreeing in place. For example, row 1 has `psichic_pre_Y` 5.22, `psichic_true_Y` 6.6 and `ECloudbind_true_Y` 6.66.
4. **Absolute errors** equal `|Y_hat - Y|` in every row to within 1e-6, except `sign_pre` rows 12, 34 and 99 (off by 0.2, 0.1, 0.1).
5. **Predictions in rows 401-500.** In 7 of 8 columns, `Y_hat` = slope × `Y` + one of two intercepts (three for `sign_pre`), with residuals of at most 1.2e-05. The intercept depends on the size of the label: labels below a cut-off (about 5.1 for `ECloudbind_true`, 4.2 for `sign_pre`, 6.1-7.0 for `psichic_pre`, `psichic_true` and `sign_true`, 7.5-7.8 for DMFF) get the higher intercept. Slopes run from 0.281 (`sign_pre`) to 0.960 (`ECloudbind_true`). `ECloudbind_alpha` shows no such structure.
6. **Fig. 3c bar values.** `Average.xlsx` equals the statistics of all 500 rows, rounded to 4 decimals, in 14 of 16 cells, and those of rows 1-400 in 8 of 16. The MAE of rows 401-500 equals that of rows 1-400 to 4 decimals for `ECloudbind_alpha`, `dmff_true`, `psichic_true` and `sign_pre`. Pearson r is 0.583-0.963 in rows 401-500 and 0.477-0.641 in rows 1-400.
7. **Reported differences.** From all 500 rows: PSICHIC +0.065 MAE / -0.078 Pearson, DMFF +0.187 / -0.093, E-CloudBind +0.042 / -0.004, SIGN +0.164 / -0.106, the same as the paper. From rows 1-400 only: +0.055 / -0.081, +0.184 / -0.094, +0.042 / -0.004, +0.162 / -0.103. The caption's "0.012 MAE units" for E-CloudBind differs from the 0.042 in the panel and the text.
8. **Figure comparison**, summarised above.
9. **No other values from this stream in the Source Data.** A same-stream search over every numeric column of every CSV and XLSX in the Source Data zip (807 columns, `screen/stream_scan.py`, output in `screen/stream_scan_output.txt`) finds `default_rng(42)` draws 0-3999 only in the eight label columns of the Fig. 3c sheet (in both workbooks).
10. **Source workbooks.** `Summary.xlsx` equals the `Figure 3c` sheet of `ncomms-Ecloudbind-source-data.xlsx`, and `figure3c_source_data.csv` equals `Summary.xlsx` in all 12,000 cells (run with the Source Data zip unpacked under `sources/moesm5/`).

## Not explained

- **Predictions and absolute errors in rows 401-500** (1,600 cells). The predictions lie on parallel lines against the reproduced labels (observation 5), but the rule behind the slopes, intercepts and cut-offs was not recovered, so these cells are not reproduced. The screen matched 298 of them in short runs within its fit tolerance; those are this line structure, not exact draws. `ECloudbind_alpha_Y_hat` in rows 401-500 shows no line structure. Its source was not found.
- **Rows 1-400.** No generator match was found for them. The `rngdetect` screen tested 524 sequences from this sheet against 26,489 generator streams (1,104 seeds) and matched only rows 401-500. The same-stream search (observation 9) finds no `default_rng(42)` draws there. A separate CPU screen of rows 1-400 alone was started but stopped at its time limit before finishing, so it is not part of this evidence.
- **Fig. 3c scale.** The MAE bars and dots read about 1.11-1.14 times the file's values at the tick-label calibration, and three AlphaFold Pearson bars read 0.057-0.091 below the file's values (observation 8). The image has no tick marks of its own to tell a misplaced tick label from a different plotted value.
- The caption's "0.012 MAE units" is not obtained from any row range checked here.

## Open checks

- Whether rows 1-400 match the authors' released predictions (GitHub `Liuyujian0408/DPI`, Zenodo 10.5281/zenodo.19851869, figshare 10.6084/m9.figshare.30343492); these were not downloaded.
- The article text does not state how many protein-ligand pairs Fig. 3c uses; whether it is 400 or 500 was not settled.
- Whether the "_rev" Source Data replaced an earlier version without rows 401-500.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `default_rng(42)` is NumPy's `Generator` on the PCG64 bit generator; `standard_normal` uses the ziggurat method. The eight columns take consecutive blocks of 100 draws.
- The draw order (`ECloudbind_alpha`, `ECloudbind_true`, `dmff_pre`, `dmff_true`, `psichic_pre`, `psichic_true`, `sign_pre`, `sign_true`) is the order of the column names under Python's `sorted()` (upper-case `E` first). The sheet itself lists the columns as PSICHIC, DMFF, SIGN, E-CloudBind.
- The "Generator details" section below is written by the kit for every generator family; its note on NumPy's legacy polar method does not apply here, since `default_rng` uses the ziggurat method. Its blocks F1B9-F1B28 are the screen's matches in the `Y_hat` and `absolute_error` columns, which reproduce 0 cells exactly (see "Not explained").
- The replay kit's per-block fits (`5.813925 + 1.77176 z` and so on) are these constants, rounded. The kit marks its `sign_pre_Y` block as `ceil()`; with the exact rows 1-400 statistics, plain rounding to 4 decimals reproduces all 800 cells.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813925, 1.77176, 500)` | — | 400–499 | 100 of 100 |
| F1B2 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813923, 1.77176, 600)` | — | 500–599 | 100 of 100 |
| F1B3 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.924453, 1.291961, 300)` | — | 200–299 | 100 of 100 |
| F1B4 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(6.30034, 1.448268, 400)` | — | 300–399 | 100 of 100 |
| F1B5 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813875, 1.771763, 700)` | — | 600–699 | 100 of 100 |
| F1B6 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813927, 1.771759, 800)` | — | 700–799 | 100 of 100 |
| F1B7 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813925, 1.771764, 100)` | — | 0–99 | 100 of 100 |
| F1B8 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(5.813925, 1.771763, 200)` | — | 100–199 | 100 of 100 |
| F1B9 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.438293135106509, 1.1153531633124494, 273)` | — | 253–272 | 0 of 20 |
| F1B10 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.5138322830324051 + -0.17660953396431492 * rng.standard_normal(273)` | — | 253–272 | 0 of 20 |
| F1B11 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(4.619861709331561, 0.49908002674299656, 693)` | — | 674–692 | 0 of 19 |
| F1B12 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(1.194071537013984, 1.2726691699134238, 693)` | — | 674–692 | 0 of 19 |
| F1B13 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.600429911835364, 1.1927362787869806, 400)` | — | 382–399 | 0 of 18 |
| F1B14 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.30007265531104 + -0.2555395689756278 * rng.standard_normal(400)` | — | 382–399 | 0 of 18 |
| F1B15 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.438297777523551, 1.1153606822198345, 292)` | — | 275–291 | 0 of 17 |
| F1B16 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.5138315045777544 + -0.17661105084190276 * rng.standard_normal(292)` | — | 275–291 | 0 of 17 |
| F1B17 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.438297255355272, 1.1153670283871844, 244)` | — | 228–243 | 0 of 16 |
| F1B18 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.5138306541624382 + -0.17661240208779325 * rng.standard_normal(244)` | — | 228–243 | 0 of 16 |
| F1B19 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.438288647744964, 1.115362750792811, 217)` | — | 202–216 | 0 of 15 |
| F1B20 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.5138326168320537 + -0.17661125994804178 * rng.standard_normal(217)` | — | 202–216 | 0 of 15 |
| F1B21 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(4.619860860179696, 0.4990850522450719, 628)` | — | 616–627 | 0 of 12 |
| F1B22 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(1.1940692453650659, 1.2726820858888885, 628)` | — | 616–627 | 0 of 12 |
| F1B23 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(6.933354222122487, 1.0155819485188635, 796)` | — | 784–795 | 0 of 12 |
| F1B24 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `1.1194167684847183 + -0.7561896759175906 * rng.standard_normal(796)` | — | 784–795 | 0 of 12 |
| F1B25 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(6.545424755852187, 0.5514729894398018, 548)` | — | 538–547 | 0 of 10 |
| F1B26 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `0.7315072193059678 + -1.2202848904164338 * rng.standard_normal(548)` | — | 538–547 | 0 of 10 |
| F1B27 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `0.7315122994007206 + -1.2202710523783213 * rng.standard_normal(564)` | — | 554–563 | 0 of 10 |
| F1B28 | Source Data zip, figure3/c/Summary.xlsx | `rng = np.random.default_rng(42)`, then `rng.normal(7.600422595773556, 1.192740687720566, 365)` | — | 355–364 | 0 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `figure3c_source_data.csv` | the 500 rows × 24 columns of the Fig. 3c source data, with the row numbers of both workbooks |
| `replay.py` | regenerates the 800 labels and compares every cell; writes `compare.csv` |
| `compare.csv` | published, generated (exact) and diff for every reproduced cell |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads Fig. 3c from the article PDF, writes `figure_comparison.csv` and `overlays/figure_3c_overlay.png` |
| `figure_comparison.csv` | bar heights read from Fig. 3c against the file's statistics |
| `overlays/figure_3c_overlay.png` | Fig. 3c as published and with the file's values drawn on top |
| `screen/` | the same-stream search over the Source Data zip (`stream_scan.py`) and its output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs the article PDF in sources/
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was funded by the National Natural Science Foundation of China (52373136), the Guangdong Basic and Applied Basic Research Foundation (2024B1515020048), the Science and Technology Projects in Guangzhou (2024A04J3809), and the Science and Technology Projects in Guangzhou (2024D03J0004)."
