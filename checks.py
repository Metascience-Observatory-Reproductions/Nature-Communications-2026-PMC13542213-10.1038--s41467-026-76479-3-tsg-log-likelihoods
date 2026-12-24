"""Supporting observations for the Fig. 3F / 3I source data (no generator needed except in 7).

Reads fig3_source_data.csv, fig3_summary_sheet.csv, compare.csv (from replay.py) and
figure_comparison.csv (from make_overlays.py). Needs numpy and scipy.
"""

import csv
import random
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / 'fig3_source_data.csv', encoding='utf-8')))
gen_lines = {(r['file'], int(r['line'])) for r in csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8'))}
GROUPS = [('3F', 'cancer'), ('3F', 'noncancer'), ('3I', 'cancer'), ('3I', 'noncancer')]
MEDIAN_ROW = {('3F', 'cancer'): 22, ('3F', 'noncancer'): 615, ('3I', 'cancer'): 37, ('3I', 'noncancer'): 1218 + 608}


def decimals(text):
    return len(text.split('.')[1]) if '.' in text else 0


def six_decimal(text):
    """A 6-decimal number printed with float noise: 13.4921240000001, 4.2609840000000."""
    d = Decimal(text)
    return decimals(text) >= 13 and abs(d - d.quantize(Decimal('1e-6'))) < Decimal('5e-12')


def group(panel, g):
    return [r for r in rows if r['panel'] == panel and r['group'] == g]


print('1. Layout of each group (lines are 1-based lines of the file)')
for panel, g in GROUPS:
    rs = group(panel, g)
    first, last = int(rs[0]['line']), int(rs[-1]['line'])
    med_line = MEDIAN_ROW[(panel, g)]
    med = float(next(r['value'] for r in rs if int(r['line']) == med_line))
    v = np.array([float(r['value']) for r in rs])
    gen = [r for r in rs if (r['file'], int(r['line'])) in gen_lines]
    other = [r for r in rs if (r['file'], int(r['line'])) not in gen_lines]
    six = sum(six_decimal(r['value']) for r in other)
    below = sum(float(r['value']) < med for r in rs)
    above = sum(float(r['value']) > med for r in rs)
    print(f'   Fig. {panel} {g:9s}: lines {first}-{last} ({len(rs)} rows); generated rows {len(gen)}; other rows {len(other)} '
          f'({six} of them 6-decimal values); median row line {med_line} = {med}; '
          f'file median {np.median(v)}; rows below/above it {below}/{above}')
    if gen:
        gl = sorted(int(r['line']) for r in gen)
        pre = [float(r['value']) for r in other if int(r['line']) < med_line]
        print(f'      generated rows are lines {gl[0]}-{gl[-1]}, after {len(pre)} rows and the median row; of those {len(pre)} rows '
              f'{sum(x < med for x in pre)} lie below the median and {sum(x > med for x in pre)} above; '
              f'the generated rows add {sum(float(r["value"]) < med for r in gen)} below and '
              f'{sum(float(r["value"]) > med for r in gen)} above')
        six_all = [float(r['value']) for r in other if six_decimal(r['value'])]
        print(f'      generated rows span {min(float(r["value"]) for r in gen):.4f}-{max(float(r["value"]) for r in gen):.4f}; '
              f'the {len(pre)} rows before them span {min(pre):.4f}-{max(pre):.4f}')
    else:
        vals = [float(r['value']) for r in rs]
        srt = all(a <= b for a, b in zip(vals[:-2], vals[1:-1]))
        d = {}
        for r in rs:
            d[decimals(r['value'])] = d.get(decimals(r['value']), 0) + 1
        twelve = [float(r['value']) for r in rs if decimals(r['value']) in (10, 11, 12)]
        print(f'      lines {first}-{last - 2} sorted ascending: {srt}; last two lines {rs[-2]["value"]}, {rs[-1]["value"]}; '
              f'printed decimals {dict(sorted(d.items()))}')
        print(f'      the {len(twelve)} rows with 10-12 decimals span {min(twelve):.4f}-{max(twelve):.4f}; '
              f'{sum(x < med for x in twelve)} lie below {med} and {sum(x > med for x in twelve)} above')

six_rows = [float(r['value']) for r in rows if six_decimal(r['value']) and (r['file'], int(r['line'])) not in gen_lines]
print(f'   smallest six-decimal value in either file: {min(six_rows)}')

print('\n2. Precision: the 6-decimal rows carry floating-point noise in the 13th printed decimal')
for panel, g in GROUPS:
    rs = group(panel, g)
    noise = [abs(Decimal(r['value']) - Decimal(r['value']).quantize(Decimal('1e-6'))) for r in rs
             if six_decimal(r['value']) and (r['file'], int(r['line'])) not in gen_lines]
    print(f'   Fig. {panel} {g:9s}: {len(noise)} 6-decimal rows (not generated), largest deviation from 6 decimals {float(max(noise)):.1e}')
cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
diffs = [abs(float(r['published']) - float(r['generated'])) for r in cmp_rows]
exact = sum(r['published'] == f"{float(r['generated']):.13f}" for r in cmp_rows)
print(f'   generated rows: largest |published - generated| {max(diffs):.2e}; {exact} of {len(cmp_rows)} equal in all 13 printed decimals; '
      f'{sum(d <= 5e-13 for d in diffs)} within 5e-13')
near6 = [r for r in cmp_rows if six_decimal(r['published'])]
for r in near6:
    print(f'   generated row that happens to lie within 5e-12 of a 6-decimal number: line {r["line"]} {r["published"]} '
          f'(generated {r["generated"]}, draw {r["draw"]})')

print('\n3. The same 6-decimal values appear in more than one group')
sets = {k: {r['value'] for r in group(*k) if six_decimal(r['value']) and (r['file'], int(r['line'])) not in gen_lines}
        for k in GROUPS}
for i, a in enumerate(GROUPS):
    for b in GROUPS[i + 1:]:
        n = len(sets[a] & sets[b])
        if n:
            print(f'   Fig. {a[0]} {a[1]} and Fig. {b[0]} {b[1]}: {n} identical values')

print('\n4. The workbook\'s summary sheet "Fig3" (fig3_summary_sheet.csv) describes the files including the generated rows')
sheet = {r['Figure'] + ' ' + r['Group']: r for r in csv.DictReader(open(HERE / 'fig3_summary_sheet.csv', encoding='utf-8'))}
names = {('3F', 'cancer'): '3F Onco cancer 2Ln', ('3F', 'noncancer'): '3F Onco noncancer 2Ln',
         ('3I', 'cancer'): '3I TSG cancer 2Ln', ('3I', 'noncancer'): '3I TSG noncancer 2Ln'}
for k, name in names.items():
    v = np.array([float(r['value']) for r in group(*k)])
    q1, q3 = np.percentile(v, [25, 75], method='weibull')
    s = sheet[name]
    calc = {'n': len(v), 'mean': v.mean(), 'median': np.median(v), 'SD': v.std(ddof=1), 'min': v.min(), 'max': v.max(),
            'Q1': q1, 'Q3': q3}
    agree = [f"{c} {s[c]}" for c in calc if abs(float(s[c]) - calc[c]) <= 0.5 * 10 ** -max(decimals(s[c]), 0) + 1e-9]
    differ = [f"{c} sheet {s[c]} vs file {calc[c]:.6g}" for c in calc if f"{c} {s[c]}" not in agree]
    print(f'   {name}: agree: {", ".join(agree)}' + (f'; differ: {", ".join(differ)}' if differ else ''))
print('   (quartiles by the Weibull / SPSS definition, np.percentile method="weibull")')

print('\n5. Wilcoxon rank-sum (Mann-Whitney) test, cancer vs noncancer, two-sided; the figure prints "ns" for 3F and "*" for 3I')
for panel in ['3F', '3I']:
    c = [float(r['value']) for r in group(panel, 'cancer')]
    n = [float(r['value']) for r in group(panel, 'noncancer')]
    p_all = stats.mannwhitneyu(c, n, alternative='two-sided').pvalue
    c_other = [float(r['value']) for r in group(panel, 'cancer') if (r['file'], int(r['line'])) not in gen_lines]
    n_other = [float(r['value']) for r in group(panel, 'noncancer') if (r['file'], int(r['line'])) not in gen_lines]
    if panel == '3I':
        n_other = [float(r['value']) for r in group(panel, 'noncancer') if six_decimal(r['value']) or decimals(r['value']) <= 6]
    p_other = stats.mannwhitneyu(c_other, n_other, alternative='two-sided').pvalue
    print(f'   Fig. {panel}: all rows ({len(c)} vs {len(n)}) P = {p_all:.2g}; '
          f'non-generated 6-decimal rows and median rows only ({len(c_other)} vs {len(n_other)}) P = {p_other:.2g}')

print('\n6. Fig. 3F and 3I as published vs the files (figure_comparison.csv, from make_overlays.py; '
      'axis calibrated on the ticks 5 and 8)')
fc = list(csv.DictReader(open(HERE / 'figure_comparison.csv', encoding='utf-8')))
for panel, g in GROUPS:
    rs = [r for r in fc if r['panel'] == panel and r['group'] == g]
    parts = [f"{r['statistic']} {r['published_figure']} vs {r['file']}" for r in rs]
    lab = next(r['printed_label'] for r in rs if r['statistic'] == 'median')
    agree = sum(r['agree_within_0.05'] == 'True' for r in rs)
    st = {r['statistic']: r for r in rs}
    print(f'   Fig. {panel} {g:9s} (figure vs file): ' + '; '.join(parts) + f'; printed median label {lab}; '
          f'{agree} of {len(rs)} box statistics within 0.05')
    print(f'      published box height {float(st["Q3"]["published_figure"]) - float(st["Q1"]["published_figure"]):.2f}, '
          f'file IQR {float(st["Q3"]["file"]) - float(st["Q1"]["file"]):.2f}; axis top {rs[0]["axis_top"]}, '
          f'file rows above it {rs[0]["file_rows_above_axis_top"]}')
print(f'   calibration: labelled ticks 5-8 read back to within {max(float(r["calibration_error_at_ticks"]) for r in fc)} units')

print('\n7. Fig. 3I noncancer: the 1172 rows with 10-12 decimals are not seed-42 draws mapped from 3.5 or from 6.033')
rs = group('3I', 'noncancer')
twelve = np.sort([float(r['value']) for r in rs if decimals(r['value']) in (10, 11, 12)])
lo, hi = twelve[twelve < 6.033], twelve[twelve > 6.033]
N = 3000


def best_ratio(arr, a, u):
    """Largest number of rows that share one scale b in value = a + b*u (any order, any draws)."""
    r = np.round(((arr[:, None] - a) / u[None, :]).ravel(), 7)
    _, c = np.unique(r, return_counts=True)
    return int(c.max())


for seed in [42, 0, 1, 1234, 2024]:
    r = random.Random(seed)
    streams = {'Python random': np.array([r.random() for _ in range(N)]),
               'NumPy RandomState': np.random.RandomState(seed).random_sample(N),
               'NumPy default_rng': np.random.default_rng(seed).random(N)}
    res = [f'{k} {best_ratio(lo, 3.5, u)}/{best_ratio(hi, 6.033, u)}' for k, u in streams.items()]
    print(f'   seed {seed}: most rows sharing one scale (below/above 6.033, first {N} draws): ' + ', '.join(res))
print(f'   (a match would put hundreds of the {len(lo)} + {len(hi)} rows on one scale; chance pairings give 3-5)')
