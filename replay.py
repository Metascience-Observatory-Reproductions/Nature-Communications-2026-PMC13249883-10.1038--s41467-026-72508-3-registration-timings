"""Regenerate the 'timings_brain__*' columns of the Source Data workbook with NumPy only.

Recipe (one program, seeded once, drawing in order):

    np.random.seed(42)
    for each dataset (IBSR18, CUMC12, MGH10, LPBA40), for each column below, in order:
        z = standard normal draws, one per generated row
        value = a + b * z, with a, b chosen so that the WHOLE column (the first
                k rows that are not generated, plus the generated rows)
                has exactly the mean and SD printed in the paper's Fig. 4a.

The first k rows of a column are inputs here (taken from registration_timings.csv); every
other row is regenerated and compared with the published value. Writes compare.csv and exits
non-zero unless every regenerated cell equals the published one within TOL.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 1e-8          # absolute; the published cells carry 16 significant digits
SEED = 42

# Mean and SD (n - 1) printed in Fig. 4a of the paper (page 8), per dataset and column.
FIG4A = {
    'timings_brain__ibsr18': {'greedy_cpu_time_s': (119.65, 9.31), 'syn_cpu_time_s': (399.64, 2.58)},
    'timings_brain__cumc12': {'greedy_cpu_time_s': (83.85, 4.08), 'syn_cpu_time_s': (176.64, 7.06)},
    'timings_brain__mgh10': {'greedy_cpu_time_s': (46.75, 0.84), 'syn_cpu_time_s': (98.17, 1.76)},
    'timings_brain__lpba40': {'syn_gpu_time_s': (2.30, 0.12), 'greedy_cpu_time_s': (153.76, 10.04),
                              'syn_cpu_time_s': (272.98, 20.33)},
}

# (sheet, column, number of leading rows that are NOT generated), in stream order.
BLOCKS = [
    ('timings_brain__ibsr18', 'greedy_cpu_time_s', 10),
    ('timings_brain__ibsr18', 'syn_cpu_time_s', 10),
    ('timings_brain__cumc12', 'greedy_cpu_time_s', 10),
    ('timings_brain__cumc12', 'syn_cpu_time_s', 10),
    ('timings_brain__mgh10', 'greedy_cpu_time_s', 0),
    ('timings_brain__mgh10', 'syn_cpu_time_s', 10),
    ('timings_brain__lpba40', 'syn_gpu_time_s', 0),
    ('timings_brain__lpba40', 'greedy_cpu_time_s', 10),
    ('timings_brain__lpba40', 'syn_cpu_time_s', 10),
]
GEN_COLS = ['syn_gpu_time_s', 'greedy_cpu_time_s', 'syn_cpu_time_s']


def solve_ab(x0, u, N, M, S):
    """a, b with value = a + b*u for the generated rows such that the full column
    (retained rows x0 + generated rows) has mean M and SD (n-1) S."""
    g = len(u)
    s0 = float((x0 - M).sum())
    su, suu = float(u.sum()), float((u ** 2).sum())
    rhs = (N - 1) * S ** 2 - float(((x0 - M) ** 2).sum()) - s0 ** 2 / g
    b = (rhs / (suu - su ** 2 / g)) ** 0.5
    a = M + (-s0 - b * su) / g
    return a, b


rows = list(csv.DictReader(open(HERE / 'registration_timings.csv', encoding='utf-8')))
by_sheet = {}
for r in rows:
    by_sheet.setdefault(r['sheet'], []).append(r)

# The whole stream, drawn once.
total = sum(len(by_sheet[s]) - k for s, _, k in BLOCKS)
z_all = np.random.RandomState(SEED).standard_normal(total)

gen = {}   # (sheet, column) -> list of generated values per row (None where not generated)
offset, ok, n = 0, 0, 0
print(f'one stream: np.random.seed({SEED}), {total} standard-normal draws, taken in the order below\n')
for sheet, col, k in BLOCKS:
    recs = by_sheet[sheet]
    N = len(recs)
    pub = np.array([float(r[col]) for r in recs])
    u = z_all[offset:offset + N - k]
    M, S = FIG4A[sheet][col]
    a, b = solve_ab(pub[:k], u, N, M, S)
    g = a + b * u
    diff = pub[k:] - g
    good = int((np.abs(diff) <= TOL).sum())
    gen[(sheet, col)] = [None] * k + [float(v) for v in g]
    print(f'{sheet.split("__")[1]:7s} {col:18s} stream {offset:5d}-{offset + N - k - 1:5d}  '
          f'rows {k + 2}-{N + 1}  a={a:.9f} b={b:.9f}  max|diff|={np.abs(diff).max():.1e}  '
          f'{good} of {N - k} reproduced')
    ok += good
    n += N - k
    offset += N - k
assert offset == total

# compare.csv: one row per sheet row; published / generated / diff for the generated columns.
head = ['sheet', 'sheet_row', 'fixed_id', 'moving_id']
for c in GEN_COLS:
    head += [f'{c}_published', f'{c}_generated', f'{c}_diff']
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(head)
    for sheet, recs in by_sheet.items():
        for i, r in enumerate(recs):
            out = [sheet, r['sheet_row'], r['fixed_id'], r['moving_id']]
            for c in GEN_COLS:
                gv = gen.get((sheet, c))
                if gv is None or gv[i] is None:
                    out += ['', '', '']
                else:
                    d = float(r[c]) - gv[i]
                    out += [r[c], repr(gv[i]), '0' if d == 0 else f'{d:.2e}']
            w.writerow(out)

print(f'\n{ok} of {n} regenerated cells equal the published value (within {TOL:g}).')
sys.exit(0 if ok == n else 1)
