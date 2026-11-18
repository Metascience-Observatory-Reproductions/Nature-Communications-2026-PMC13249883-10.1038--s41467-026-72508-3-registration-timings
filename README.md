# Reproducing data in "Adaptive Riemannian optimization for multi-scale diffeomorphic matching" with a random number generator

**Summary**

- 5,666 cells in nine columns of the Source Data workbook's four `timings_brain__*` sheets (per-pair registration run times for IBSR18, CUMC12, MGH10 and LPBA40) equal the output of one seeded NumPy generator, `np.random.seed(42)`, to within 3e-13 (the cells carry 16 digits).
- The nine columns are consecutive stretches of a single stream of 5,666 normal draws (positions 0 to 5,665, no gaps). Each column is `a + b * z`, where `a` and `b` are set so that the whole column has exactly the mean and SD printed in the paper's Fig. 4a.
- The paper presents these as runtimes: Fig. 4a "shows summary statistics of speedup (runtime of ANTs divided by runtime of our method) and runtimes (in seconds)". It does not say they are simulated or generated.
- All 20 timing columns of the four sheets have a mean and SD equal to the Fig. 4a entries to within 1e-9. Not reproduced: the ten leading rows of seven of the generated columns, and eleven other columns (see "Not explained").

## Paper

Rohit Jena, Pratik Chaudhari, James C. Gee. "Adaptive Riemannian optimization for multi-scale diffeomorphic matching". *Nature Communications* 17, article 4774 (2026). DOI: [10.1038/s41467-026-72508-3](https://doi.org/10.1038/s41467-026-72508-3). Europe PMC: [PMC13249883](https://europepmc.org/article/PMC/PMC13249883).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

The supplementary file `41467_2026_72508_MOESM4_ESM.xlsx` is labelled "Source Data" in the article's XML, and the Data availability section says "Source data are provided with this paper." Its sheets `timings_brain__ibsr18` (306 rows), `timings_brain__cumc12` (132), `timings_brain__mgh10` (90) and `timings_brain__lpba40` (1,560) list one registration per row (`fixed_id`, `moving_id`) with the columns `ants_time_s`, `greedy_gpu_time_s`, `syn_gpu_time_s`, `greedy_cpu_time_s` and `syn_cpu_time_s`. The row counts equal the n quoted in the Fig. 2 caption ("IBSR18 (n = 306), CUMC12 (n = 132), MGH10 (n = 90), and LPBA40 (n = 1560)").

What the paper says about these times:

- Results, "Runtime compared to ANTs": "We evaluate the efficiency of FireANTs compared to ANTs by running both algorithms on the CPU with 32 threads, with identical multi-scale optimization settings." and "The runtimes on all five brain datasets (IBSR18, CUMC12, MGH10, LPBA40, and OASIS) are shown in Fig. 4a."
- Fig. 4 caption: "a shows summary statistics of speedup (runtime of ANTs divided by runtime of our method) and runtimes (in seconds) for the five brain MRI datasets."
- Fig. 4a is a table of mean ± SD (page 8 of the PDF): for example IBSR18, ANTs 324.39 ± 16.67, "Ours (asymmetric)" CPU 119.65 ± 9.31, GPU 1.06 ± 0.04. Its columns correspond to `ants_time_s`, `greedy_cpu_time_s`, `greedy_gpu_time_s`, and for "Ours (symmetric)" `syn_cpu_time_s`, `syn_gpu_time_s` (the column mapping is confirmed by check 2 below). The OASIS row has no sheet in the workbook.

The article does not mention simulated, synthetic or randomly generated timings.

## Finding

The generating recipe, in the form the authors probably used (Python/NumPy). `replay.py` implements it with NumPy only:

```python
import numpy as np
np.random.seed(42)
# datasets in the order IBSR18, CUMC12, MGH10, LPBA40; within a dataset, columns in the order below
for sheet, column, k in BLOCKS:               # k = leading rows that are not drawn (0 or 10)
    z = np.random.standard_normal(n_rows - k) # consecutive draws from the one stream
    # choose a, b so that the whole column (k kept rows + generated rows) has mean M and SD S of Fig. 4a
    column[k:] = a + b * z
```

- **Distribution.** Standard normal draws, mapped affinely, one `(a, b)` per column. `a` and `b` are not free parameters of the match: they are the solution of the condition that the whole column has mean M and SD S, given the kept rows and the draws. They agree with the fit found by the detector to 9 decimals in all nine columns (`replay.py` prints them).
- **Stream positions.** IBSR18 `greedy_cpu_time_s` 0-295, `syn_cpu_time_s` 296-591; CUMC12 592-713 and 714-835; MGH10 836-925 and 926-1005; LPBA40 `syn_gpu_time_s` 1006-2565, `greedy_cpu_time_s` 2566-4115, `syn_cpu_time_s` 4116-5665. No stream positions are skipped, so one program drew them in this order.
- **Rows.** In `greedy_cpu_time_s` and `syn_cpu_time_s` of the IBSR18, CUMC12 and LPBA40 sheets and `syn_cpu_time_s` of MGH10, sheet rows 2-11 (the first ten data rows) are not from the stream; rows 12 to the end are. In MGH10 `greedy_cpu_time_s` and LPBA40 `syn_gpu_time_s` every row is.
- **Derived columns.** None. Each generated column is its own block of the stream.
- **Disclosure.** The paper does not say the values were simulated.

Run `python replay.py`; it prints one line per block and ends with:

```
5666 of 5666 regenerated cells equal the published value (within 1e-08).
```

## Published vs generated values

Built from `compare.csv`; the first and last regenerated row of each block (full 16-digit values for all 5,666 cells are in `compare.csv`).

<table>
<thead><tr><th rowspan="2">sheet</th><th rowspan="2">column</th><th rowspan="2">stream positions</th><th rowspan="2">sheet row (fixed_id, moving_id)</th><th colspan="3">values (seconds)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th></tr></thead>
<tbody>
<tr><td>ibsr18</td><td>greedy_cpu_time_s</td><td>0-295 (first)</td><td>12 (0, 11)</td><td>124.464370</td><td>124.464370</td><td>4.26e-14</td></tr>
<tr><td>ibsr18</td><td>greedy_cpu_time_s</td><td>0-295 (last)</td><td>307 (17, 16)</td><td>113.252179</td><td>113.252179</td><td>-4.26e-14</td></tr>
<tr><td>ibsr18</td><td>syn_cpu_time_s</td><td>296-591 (first)</td><td>12 (0, 11)</td><td>402.072381</td><td>402.072381</td><td>-5.68e-14</td></tr>
<tr><td>ibsr18</td><td>syn_cpu_time_s</td><td>296-591 (last)</td><td>307 (17, 16)</td><td>398.399449</td><td>398.399449</td><td>0</td></tr>
<tr><td>cumc12</td><td>greedy_cpu_time_s</td><td>592-713 (first)</td><td>12 (0, 11)</td><td>85.709282</td><td>85.709282</td><td>-1.42e-14</td></tr>
<tr><td>cumc12</td><td>greedy_cpu_time_s</td><td>592-713 (last)</td><td>133 (11, 10)</td><td>85.399586</td><td>85.399586</td><td>0</td></tr>
<tr><td>cumc12</td><td>syn_cpu_time_s</td><td>714-835 (first)</td><td>12 (0, 11)</td><td>176.097416</td><td>176.097416</td><td>5.68e-14</td></tr>
<tr><td>cumc12</td><td>syn_cpu_time_s</td><td>714-835 (last)</td><td>133 (11, 10)</td><td>178.153975</td><td>178.153975</td><td>0</td></tr>
<tr><td>mgh10</td><td>greedy_cpu_time_s</td><td>836-925 (first)</td><td>2 (0, 1)</td><td>47.908977</td><td>47.908977</td><td>7.11e-15</td></tr>
<tr><td>mgh10</td><td>greedy_cpu_time_s</td><td>836-925 (last)</td><td>91 (9, 8)</td><td>45.096334</td><td>45.096334</td><td>0</td></tr>
<tr><td>mgh10</td><td>syn_cpu_time_s</td><td>926-1005 (first)</td><td>12 (1, 2)</td><td>97.172002</td><td>97.172002</td><td>0</td></tr>
<tr><td>mgh10</td><td>syn_cpu_time_s</td><td>926-1005 (last)</td><td>91 (9, 8)</td><td>98.862588</td><td>98.862588</td><td>2.84e-14</td></tr>
<tr><td>lpba40</td><td>syn_gpu_time_s</td><td>1006-2565 (first)</td><td>2 (1, 2)</td><td>2.403405</td><td>2.403405</td><td>-8.88e-16</td></tr>
<tr><td>lpba40</td><td>syn_gpu_time_s</td><td>1006-2565 (last)</td><td>1561 (40, 39)</td><td>2.245839</td><td>2.245839</td><td>-8.88e-16</td></tr>
<tr><td>lpba40</td><td>greedy_cpu_time_s</td><td>2566-4115 (first)</td><td>12 (1, 12)</td><td>143.975886</td><td>143.975886</td><td>0</td></tr>
<tr><td>lpba40</td><td>greedy_cpu_time_s</td><td>2566-4115 (last)</td><td>1561 (40, 39)</td><td>150.152880</td><td>150.152880</td><td>0</td></tr>
<tr><td>lpba40</td><td>syn_cpu_time_s</td><td>4116-5665 (first)</td><td>12 (1, 12)</td><td>268.743228</td><td>268.743228</td><td>5.68e-14</td></tr>
<tr><td>lpba40</td><td>syn_cpu_time_s</td><td>4116-5665 (last)</td><td>1561 (40, 39)</td><td>244.140500</td><td>244.140500</td><td>-5.68e-14</td></tr>
</tbody></table>

## Supporting observations (`python checks.py`)

1. **Row counts.** The four sheets have 306, 132, 90 and 1,560 rows, equal to the n quoted in the paper.
2. **Fig. 4a is the mean and SD of these columns.** For all 20 columns of the four sheets (5 per dataset), the mean and the SD (n - 1) equal the Fig. 4a entries to within 1e-9; the largest deviation is 1.1e-13 for a mean and 7.1e-15 for an SD. Measured times printed to two decimals would match only to about ±0.005. This holds for the 11 columns that no generator reproduces as well.
3. **The kept rows and `(a, b)`.** For the seven columns with ten kept rows, `a` is within 2.8e-05 (relative) of the mean of those rows and `b` within 1.6e-03 of their SD.
4. **No repeated values in generated columns.** None of the nine generated columns has a repeated value. `ants_time_s` has repeats (LPBA40: 79 of 1,560; IBSR18: 2; CUMC12: 1) and LPBA40 `greedy_gpu_time_s` has one.
5. **The ten leading rows differ from the rest in the other columns too.** For example MGH10 `syn_gpu_time_s` has mean 2.16 in sheet rows 2-11 and 1.07 in rows 12-91; LPBA40 `ants_time_s` has 368.4 and 226.4.
6. **Screen of the remaining columns.** The saved `rngdetect screen` run under `screen/` (input `screen/unclaimed_columns.csv`: rows 12 to the end of the 11 columns that are not reproduced, plus the first ten rows of MGH10 `greedy_cpu_time_s` as a control; 134 sequences, every indexed generator and seed) found no match other than the control, which is the already-reproduced MGH10 `greedy_cpu_time_s` block (stream position 836).

## Not explained

- **70 cells: the ten leading rows of seven columns.** Not reproduced by any generator found. One possibility, not tested, is that they are values of a different origin from the rows below them (for example measured run times). The paper does not say.
- **11 columns without a generator match:** `ants_time_s`, `greedy_gpu_time_s` (all four sheets) and `syn_gpu_time_s` (IBSR18, CUMC12, MGH10). Their mean and SD equal the Fig. 4a entries exactly (check 2), and they change level between `fixed_id` groups, but the saved screen found no generator behind them (check 6). They may have been produced by a different procedure or seed.
- **Why LPBA40's `syn_gpu_time_s` is drawn from the stream but the same column of the other three sheets is not.** Not explained.
- **Repeated 16-digit values in `ants_time_s`** (check 4). Not explained.
- **The OASIS row of Fig. 4a** has no sheet in the workbook and was not checked.
- Other sheets of the workbook were screened by the automated screen (11,967 sequences; the nine matches are all in the four timing sheets) and were not otherwise examined here.

## Open checks

- Whether an earlier version of this work (a preprint by the first author) contains the same runtime table or per-pair times. Not retrieved for this write-up.
- The printed speedups (for example IBSR18 asymmetric GPU 305.76) are close to, but not equal to, the ratio of the printed means (324.39 / 1.06 = 306.03). Not investigated.
- A second screen that split these columns by `fixed_id` group (230 sequences) timed out and is not reported, so a different draw order or per-group seeds are not excluded.
- Whether the authors' code repository or logs hold per-pair timings.

## Technical notes

- Generator name in the detector: `numpy_legacy:normal:even`, seed 42: the legacy `RandomState` Mersenne Twister, with normals from its polar (Marsaglia) method, which produces draws in pairs; "even" means the first draw taken is the first of a pair. The stream is the same however the draws are split across calls (the generator keeps the spare value), so a single `standard_normal(5666)` is equivalent to successive calls.
- `a` and `b` follow from the mean and SD conditions: with `g` generated rows, `N` rows in all, `x0` the kept rows, `s0 = sum(x0 - M)`, `b = sqrt(((N-1)S² - sum((x0-M)²) - s0²/g) / (sum(z²) - sum(z)²/g))` and `a = M + (-s0 - b·sum(z))/g`.
- The tolerance in `replay.py` is 1e-8 absolute; the actual largest difference is 2.3e-13.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-11).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__cumc12], column 'greedy_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(83.85142614, 3.87877699, 714)` | — | 592–713 | 122 of 122 |
| F1B2 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__cumc12], column 'syn_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(176.3821252, 7.56506448, 836)` | — | 714–835 | 122 of 122 |
| F2B1 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__ibsr18], column 'greedy_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(119.782844514, 9.424989218, 296)` | — | 0–295 | 296 of 296 |
| F2B2 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__ibsr18], column 'syn_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(399.67328749, 2.66684498, 592)` | — | 296–591 | 296 of 296 |
| F3B1 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__lpba40], column 'syn_gpu_time_s' | `np.random.seed(42)`, then `np.random.normal(2.2951776726, 0.1208979285, 2566)` | — | 1006–2565 | 1560 of 1560 |
| F3B2 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__lpba40], column 'greedy_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(153.847098952, 9.912693505, 4116)` | — | 2566–4115 | 1550 of 1550 |
| F3B3 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__lpba40], column 'syn_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(273.74597306, 20.61298081, 5666)` | — | 4116–5665 | 1550 of 1550 |
| F4B1 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__mgh10], column 'greedy_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(46.490158463, 0.915071321, 926)` | — | 836–925 | 90 of 90 |
| F4B2 | 41467_2026_72508_MOESM4_ESM.xlsx [timings_brain__mgh10], column 'syn_cpu_time_s' | `np.random.seed(42)`, then `np.random.normal(98.164125114, 1.775066486, 1006)` | — | 926–1005 | 80 of 80 |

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
| `registration_timings.csv` | the four `timings_brain__*` sheets of the Source Data workbook, transcribed (all rows, all columns) |
| `replay.py` | regenerates the 5,666 cells with NumPy and compares them; writes `compare.csv` |
| `compare.csv` | published, generated and diff per cell for `syn_gpu_time_s`, `greedy_cpu_time_s`, `syn_cpu_time_s` |
| `checks.py` | checks that need no generator (mean and SD against Fig. 4a, repeats, leading rows) |
| `screen/` | saved `rngdetect screen` output and input files for the columns not reproduced |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "R.J. and J.C.G. were supported by the National Institutes of Health (NIH) through grants R01-HL133889, U24-MH114827, RF1-MH124605, R01-EB031722, and U24-NS135568."
