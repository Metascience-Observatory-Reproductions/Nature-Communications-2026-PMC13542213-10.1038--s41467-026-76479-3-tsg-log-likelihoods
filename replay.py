"""Regenerate the Fig. 3F and Fig. 3I source-data rows that equal Python random.uniform draws.

Each of three groups in the two Fig. 3 source-data files ends in a run of rows that equal
Python's `random.uniform` after `random.seed(42)`: first a block of draws between 3.5 and the
group's median (the value listed in the row just before the run), then a block between that
median and an upper bound (26 or 50). The seed is restarted for each group.

Reads fig3_source_data.csv (the two files, transcribed), writes compare.csv
(published, generated, diff for every generated row) and exits non-zero unless every row
listed below is reproduced.

Tolerance. The files print every value with 13 decimals. With the median itself as the block
bound, the draws differ from the files by up to 1.04e-12 (-1e-12 * u in the lower block,
+1e-12 * (1 - u) in the upper block), so a row counts as reproduced when it is within
TOL = 1.5e-12 of the generated value. The script also counts how many rows agree in all 13
printed decimals, and repeats the draws with the bounds median - 1e-12 and median + 1e-12,
which reproduce every printed digit.
"""

import csv
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOL = 1.5e-12
ONCO = 'Fig3 BoxPlotData_ln2.cancer.noncancer.Oncogenes.txt'
TSG = 'Fig3 BoxPlotData_ln2.cancer.noncancer.TSGs.txt'

# (file, group, median row's line, median, upper bound, draws below the median, draws above it)
GROUPS = [
    (ONCO, 'cancer', 22, 5.3919284, 26, 284, 285),        # Fig. 3F, lines 23-591
    (ONCO, 'noncancer', 615, 6.07093271842, 50, 284, 283),  # Fig. 3F, lines 616-1182
    (TSG, 'cancer', 37, 7.24133985, 26, 590, 590),         # Fig. 3I, lines 38-1217
]

rows = list(csv.DictReader(open(HERE / 'fig3_source_data.csv', encoding='utf-8')))
by_line = {(r['file'], int(r['line'])): r for r in rows}

out = []
total_ok = total_n = total_exact2 = 0
print('Fig. 3 source data: Python random.seed(42), then random.uniform(3.5, median) and random.uniform(median, upper)')
for fname, group, med_line, median, upper, n_low, n_high in GROUPS:
    assert by_line[(fname, med_line)]['group'] == group
    assert float(by_line[(fname, med_line)]['value']) == median   # the median row as printed
    random.seed(42)
    gen = [random.uniform(3.5, median) for _ in range(n_low)]
    gen += [random.uniform(median, upper) for _ in range(n_high)]
    ok = exact = 0
    worst = 0.0
    for k, g in enumerate(gen):
        line = med_line + 1 + k
        r = by_line[(fname, line)]
        assert r['group'] == group
        pub = float(r['value'])
        d = pub - g
        ok += abs(d) <= TOL
        exact += r['value'] == f'{g:.13f}'
        worst = max(worst, abs(d))
        out.append({'file': fname, 'panel': r['panel'], 'line': line, 'group': group,
                    'recipe': f'uniform(3.5, {median})' if k < n_low else f'uniform({median}, {upper})',
                    'draw': k, 'published': r['value'], 'generated': repr(g),
                    'diff': '0' if d == 0 else f'{d:.2e}'})
    last = med_line + n_low + n_high
    print(f'  {fname.split(".")[-2]:9s} {group:9s} lines {med_line + 1}-{last}: {ok} of {len(gen)} within {TOL:g} '
          f'(largest |diff| {worst:.2e}; {exact} equal in all 13 printed decimals)')
    total_ok += ok
    total_n += len(gen)
    random.seed(42)
    gen2 = [random.uniform(3.5, median - 1e-12) for _ in range(n_low)]
    gen2 += [random.uniform(median + 1e-12, upper) for _ in range(n_high)]
    total_exact2 += sum(by_line[(fname, med_line + 1 + k)]['value'] == f'{g:.13f}' for k, g in enumerate(gen2))

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f'\nWith bounds median - 1e-12 and median + 1e-12: {total_exact2} of {total_n} rows equal in all 13 printed decimals.')
print(f'\n{total_ok} of {total_n} generated rows reproduced (to within {TOL:g}; compare.csv has every row).')
sys.exit(0 if total_ok == total_n else 1)
