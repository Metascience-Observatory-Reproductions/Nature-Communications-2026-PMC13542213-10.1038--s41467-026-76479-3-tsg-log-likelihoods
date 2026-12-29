"""Compare the Fig. 3F and 3I box plots in the article PDF with the source-data files.

Reads the vector drawing of Fig. 3 (page 7 of sources/10.1038--s41467-026-76479-3.pdf, the
PMC Open Access copy): for each box its rectangle (quartiles), median line and whisker ends,
and the y-axis ticks with their labels. The y axis is calibrated on the two labelled ticks
farthest apart above the axis break (5 and 8). Nothing is fitted to the data.

From fig3_source_data.csv and compare.csv it recomputes each group's median, quartiles and
1.5 x IQR whisker ends, and writes
  figure_points.csv      the measured box geometry (PDF points and axis units)
  figure_comparison.csv  published vs recomputed statistic, per panel and group
  overlays/figure_3f_replot.png, overlays/figure_3i_replot.png
                         the file's values and boxes replotted beside the measured published
                         boxes (no published pixels: the article is CC BY-NC-ND 4.0)
  sources/overlays_local/figure_3{f,i}_overlay.png
                         the same drawn on the published panels, kept locally only.
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '10.1038--s41467-026-76479-3.pdf'
PAGE = 6   # 0-based; printed page 7
PANELS = {   # panel: (clip in PDF points, file name)
    '3F': (fitz.Rect(355, 176, 470, 296), 'Fig3 BoxPlotData_ln2.cancer.noncancer.Oncogenes.txt'),
    '3I': (fitz.Rect(355, 305, 470, 418), 'Fig3 BoxPlotData_ln2.cancer.noncancer.TSGs.txt'),
}
GROUPS = ['cancer', 'noncancer']          # left box, right box
LABEL = {'cancer': 'cancer-associated sites', 'noncancer': 'cancer-unrelated sites'}


def file_stats(v):
    v = np.sort(np.asarray(v))
    q1, med, q3 = np.percentile(v, [25, 50, 75], method='weibull')   # the workbook's quartiles
    iqr = q3 - q1
    lo = v[v >= q1 - 1.5 * iqr].min()
    hi = v[v <= q3 + 1.5 * iqr].max()
    return {'lower_whisker': lo, 'Q1': q1, 'median': med, 'Q3': q3, 'upper_whisker': hi}


def read_panel(page, clip):
    words = page.get_text('words', clip=clip)
    lines, rects = [], []
    for dr in page.get_drawings():
        for it in dr['items']:
            if it[0] == 'l' and clip.contains(it[1]) and clip.contains(it[2]):
                lines.append((it[1].x, it[1].y, it[2].x, it[2].y))
            if it[0] == 're' and clip.contains(it[1]) and dr.get('fill') is not None:
                rects.append(it[1])
    rects = sorted({(round(r.x0, 2), round(r.y0, 2), round(r.x1, 2), round(r.y1, 2)) for r in rects})
    # y-axis ticks: short horizontal lines left of the axis, each next to a numeric label
    axis_x = min(x0 for x0, y0, x1, y1 in lines if abs(x0 - x1) < 0.01 and abs(y0 - y1) > 50)
    ticks = {}
    for x0, y0, x1, y1 in lines:
        if abs(y0 - y1) < 0.01 and abs(x1 - x0) < 4 and max(x0, x1) <= axis_x + 0.3:
            for w in words:
                if w[4].isdigit() and w[2] < min(x0, x1) + 0.5 and abs((w[1] + w[3]) / 2 - y0) < 2:
                    ticks[int(w[4])] = y0
    boxes = []
    for x0, y0, x1, y1 in rects:
        cx = (x0 + x1) / 2
        med = [l[1] for l in lines if abs(l[1] - l[3]) < 0.01 and abs(l[0] - x0) < 0.1 and abs(l[2] - x1) < 0.1]
        # whiskers: vertical lines through the box centre that start at the box's top or bottom edge
        whisk = [l for l in lines if abs(l[0] - cx) < 0.1 and abs(l[2] - cx) < 0.1 and abs(l[1] - l[3]) > 0.5
                 and (min(abs(l[1] - y0), abs(l[3] - y0)) < 0.05 or min(abs(l[1] - y1), abs(l[3] - y1)) < 0.05)]
        top = min(min(l[1], l[3]) for l in whisk)
        bottom = max(max(l[1], l[3]) for l in whisk)
        label = [w[4] for w in words if x0 - 1 < (w[0] + w[2]) / 2 < x1 + 1 and y0 < (w[1] + w[3]) / 2 < y1]
        boxes.append({'x0': x0, 'x1': x1, 'Q3_y': y0, 'Q1_y': y1, 'median_y': med[0],
                      'upper_whisker_y': top, 'lower_whisker_y': bottom, 'label': label[0] if label else ''})
    axis_top = min(min(y0, y1) for x0, y0, x1, y1 in lines if abs(x0 - axis_x) < 0.01 and abs(x1 - axis_x) < 0.01)
    return ticks, boxes, axis_top


def main():
    rows = list(csv.DictReader(open(HERE / 'fig3_source_data.csv', encoding='utf-8')))
    reproduced = {(r['file'], int(r['line'])) for r in csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8'))
                  if abs(float(r['published']) - float(r['generated'])) <= 1.5e-12}
    doc = fitz.open(PDF)
    page = doc[PAGE]
    pts, comp = [], []
    (HERE / 'overlays').mkdir(exist_ok=True)
    local = HERE / 'sources' / 'overlays_local'
    local.mkdir(parents=True, exist_ok=True)
    for panel, (clip, fname) in PANELS.items():
        ticks, boxes, axis_top = read_panel(page, clip)
        y5, y8 = ticks[5], ticks[8]
        to_val = lambda y: 5 + (y5 - y) * 3 / (y5 - y8)
        to_y = lambda v: y5 - (v - 5) * (y5 - y8) / 3
        tick_err = max(abs(to_val(ticks[t]) - t) for t in ticks if t >= 5)
        vals = {g: [(float(r['value']), (r['file'], int(r['line'])) in reproduced)
                    for r in rows if r['file'] == fname and r['group'] == g] for g in GROUPS}
        stats = {}
        for g, b in zip(GROUPS, sorted(boxes, key=lambda b: b['x0'])):
            fs = file_stats([v for v, _ in vals[g]])
            stats[g] = (b, fs)
            for el in ['lower_whisker', 'Q1', 'median', 'Q3', 'upper_whisker']:
                pub = to_val(b[el + '_y'])
                pts.append({'panel': panel, 'group': g, 'element': el, 'pdf_y': round(b[el + '_y'], 2),
                            'published_value': round(pub, 3)})
                comp.append({'panel': panel, 'group': g, 'n_file': len(vals[g]),
                             'n_reproduced': sum(rep for _, rep in vals[g]), 'statistic': el,
                             'published_figure': round(pub, 2), 'file': round(fs[el], 4),
                             'file_minus_figure': round(fs[el] - pub, 2),
                             'agree_within_0.05': abs(fs[el] - pub) <= 0.05,
                             'printed_label': b['label'] if el == 'median' else '',
                             'axis_top': round(to_val(axis_top), 2),
                             'file_rows_above_axis_top': sum(v > to_val(axis_top) for v, _ in vals[g]),
                             'calibration_error_at_ticks': round(tick_err, 3)})
        title_bits = []
        for g in GROUPS:
            b, fs = stats[g]
            title_bits.append(f"{LABEL[g].split()[0]}: box {to_val(b['Q1_y']):.2f}-{to_val(b['Q3_y']):.2f} "
                              f"published, {fs['Q1']:.2f}-{fs['Q3']:.2f} in file")
        meds = ', '.join(f"{stats[g][0]['label']} / {stats[g][1]['median']:.4f}" for g in GROUPS)
        title = (f"Fig. {panel}: printed medians equal the file medians ({meds}); "
                 f"boxes and whiskers do not\n" + '; '.join(title_bits))

        # --- replot (committed): file values and boxes beside the measured published boxes
        top = max(v for g in GROUPS for v, _ in vals[g])
        fig, ax = plt.subplots(figsize=(7.5, 7.0))
        for i, g in enumerate(GROUPS):
            b, fs = stats[g]
            xc = i * 3.0
            # file values: dashes, red = reproduced by the generator, blue = other rows
            other = [v for v, rep in vals[g] if not rep]
            rep = [v for v, rep in vals[g] if rep]
            ax.hlines(rep, xc - 0.45, xc + 0.45, color='red', lw=0.3, alpha=0.4)
            ax.hlines(other, xc - 0.45, xc + 0.45, color='blue', lw=0.7, alpha=0.9)
            # box recomputed from the file
            ax.add_patch(plt.Rectangle((xc + 0.6, fs['Q1']), 0.8, fs['Q3'] - fs['Q1'], fill=False, ec='black', lw=1.2))
            ax.hlines(fs['median'], xc + 0.6, xc + 1.4, color='black', lw=1.8)
            ax.vlines(xc + 1.0, fs['lower_whisker'], fs['Q1'], color='black', lw=1)
            ax.vlines(xc + 1.0, fs['Q3'], fs['upper_whisker'], color='black', lw=1)
            # published box, measured from the PDF
            pv = {el: to_val(b[el + '_y']) for el in ['lower_whisker', 'Q1', 'median', 'Q3', 'upper_whisker']}
            ax.add_patch(plt.Rectangle((xc + 1.6, pv['Q1']), 0.8, pv['Q3'] - pv['Q1'], fill=True, fc='0.85', ec='0.3', lw=1.2))
            ax.hlines(pv['median'], xc + 1.6, xc + 2.4, color='0.2', lw=1.8)
            ax.vlines(xc + 2.0, pv['lower_whisker'], pv['Q1'], color='0.3', lw=1)
            ax.vlines(xc + 2.0, pv['Q3'], pv['upper_whisker'], color='0.3', lw=1)
            ax.text(xc + 1.0, -0.1 * top, f"{LABEL[g]}\n(n = {len(vals[g]):,} in file;\n{len(rep):,} reproduced)",
                    ha='center', va='top', fontsize=8)
        ax.set_xticks([0, 1, 2, 3, 4, 5])
        ax.set_xticklabels(['file\nvalues', 'file\nbox', 'published\nbox'] * 2, fontsize=7)
        ax.set_xlim(-0.7, 5.7)
        ax.set_ylim(0, top * 1.04)
        ax.set_ylabel('2ΔLn of species' + (' in Oncogenes' if panel == '3F' else ' in TSGs'))
        ax.axhspan(5, to_val(axis_top), color='khaki', alpha=0.25, lw=0)
        ax.plot([], [], color='red', lw=2, label='file row reproduced by random.seed(42); random.uniform()')
        ax.plot([], [], color='blue', lw=2, label='other file row')
        ax.add_patch(plt.Rectangle((0, 0), 0, 0, fill=False, ec='black', label='box from the file (median, Q1-Q3, 1.5 IQR)'))
        ax.add_patch(plt.Rectangle((0, 0), 0, 0, fc='0.85', ec='0.3', label='published box, measured from the PDF'))
        ax.add_patch(plt.Rectangle((0, 0), 0, 0, fc='khaki', alpha=0.4, label='y range of the published panel'))
        ax.legend(fontsize=7, loc='upper center', bbox_to_anchor=(0.5, -0.2), ncol=2, frameon=False)
        ax.set_title(title, fontsize=7.5)
        fig.subplots_adjust(bottom=0.3)
        fig.savefig(HERE / 'overlays' / f'figure_{panel.lower()}_replot.png', dpi=110)
        plt.close(fig)

        # --- local overlay on the published panel (not committed: CC BY-NC-ND)
        zoom = 6
        pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
        img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        fig, axs = plt.subplots(1, 2, figsize=(12, 6.5))
        for a in axs:
            a.imshow(img)
            a.axis('off')
        ax = axs[1]
        px = lambda x: (x - clip.x0) * zoom
        py = lambda y: (y - clip.y0) * zoom
        for g, b in zip(GROUPS, sorted(boxes, key=lambda b: b['x0'])):
            fs = stats[g][1]
            cx = (b['x0'] + b['x1']) / 2
            for v, rep in vals[g]:
                if v >= 5 and to_y(v) > clip.y0:
                    ax.plot([px(b['x0'] - 2), px(b['x0'])], [py(to_y(v))] * 2, color='red' if rep else 'blue', lw=0.4)
            for el in ['Q1', 'median', 'Q3']:
                y = to_y(fs[el])
                if clip.y0 < y < y5 + 3:
                    ax.plot([px(b['x0']), px(b['x1'])], [py(y)] * 2, color='black', lw=1.5, ls='--')
        axs[0].set_title(f'Fig. {panel} as published')
        axs[1].set_title(f'Fig. {panel}: file values (red: generated rows, blue: others) and file quartiles\n'
                         + ', '.join(f"{g} Q1 {stats[g][1]['Q1']:.2f}, Q3 {stats[g][1]['Q3']:.2f}" for g in GROUPS), fontsize=8)
        fig.savefig(local / f'figure_{panel.lower()}_overlay.png', dpi=100)
        plt.close(fig)

    for name, data in [('figure_points.csv', pts), ('figure_comparison.csv', comp)]:
        with open(HERE / name, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, list(data[0]))
            w.writeheader()
            w.writerows(data)
    for c in comp:
        print(c['panel'], c['group'], c['statistic'], 'figure', c['published_figure'], 'file', c['file'], c['printed_label'])


if __name__ == '__main__':
    main()
