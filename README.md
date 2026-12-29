# Reproducing data in "Longer-lived mammals exhibit greater evolutionary conservatism and epigenetic modification at cancer-associated loci" with a random number generator

**Summary**

- The Source Data files for Fig. 3F (oncogenes) and Fig. 3I (tumour suppressor genes, TSGs) list one differential log-likelihood (2ΔLn) per gene for "cancer" and "noncancer" sites. In three of their four groups, the rows after the first 21–36 values are Python `random.uniform` draws after `random.seed(42)`: 569 of 591 rows (3F cancer), 567 of 591 (3F noncancer) and 1,180 of 1,217 (3I cancer), 2,316 rows in all.
- The recipe is the same in each group: one row holds the group's median; then the seed is set to 42, a block of draws is spread uniformly between 3.5 and that median, and a second block between the median and 26 (or 50). The block sizes put exactly as many rows below the median as above it, so the group's median stays the listed value.
- The paper presents the rows as per-gene results: "Each point represents a gene; total numbers of genes per group are indicated below the boxplots" (Fig. 3 legend). The printed n (591 and 1,217) counts the generated rows. Neither the paper nor the authors' GitHub code says that any values were generated.
- The published box plots do not show these files' distributions. The printed medians (5.39, 6.07, 7.24, 6.03) equal the file medians, but the published boxes span 5.00–5.80, 5.57–6.39, 6.87–7.85 and 5.61–6.60, where the files' quartiles are 4.45–15.79, 4.75–26.94, 5.39–16.68 and 4.77–8.95.
- The fourth group (3I noncancer, 1,217 rows, stored sorted) has the same shape (586 rows with 12 decimals on each side of its median 6.033), but no generator tested reproduces it.

## Paper

Xiaoxiao Zhang, Meng Li, Xin Tong, Weixiao Chen, Gaoming Liu, Pingfen Zhu, Juan Du, Yue Sun, Xiao Wang and Xuming Zhou, "Longer-lived mammals exhibit greater evolutionary conservatism and epigenetic modification at cancer-associated loci", *Nature Communications* 17, article 9468 (2026). DOI: [10.1038/s41467-026-76479-3](https://doi.org/10.1038/s41467-026-76479-3). Europe PMC: [PMC13542213](https://europepmc.org/article/PMC/PMC13542213).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at https://doi.org/10.1038/s41467-026-76479-3 and download the "Source data" file under Supplementary information (`41467_2026_76479_MOESM4_ESM.zip`, 920 MB; the same file is in the PMC Open Access copy, PMC13542213). Inside its folder `Source Data` are two tab-separated text files with no header row, one line per gene: group (`cancer` or `noncancer`) and value.
   - `Fig3 BoxPlotData_ln2.cancer.noncancer.Oncogenes.txt` (Fig. 3F): group `cancer`, lines 23–591; group `noncancer`, lines 616–1182.
   - `Fig3 BoxPlotData_ln2.cancer.noncancer.TSGs.txt` (Fig. 3I): group `cancer`, lines 38–1217.

   The authors' GitHub repository (https://github.com/XiaoxiaoZhang57/cancer_m6A_program, folder `data`) holds byte-identical copies. `fig3_source_data.csv` in this repository transcribes both files completely (file, panel, line, group, value as printed), so you can check it against the originals.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2026-PMC13542213-10.1038--s41467-026-76479-3-tsg-log-likelihoods.git
   cd Nature-Communications-2026-PMC13542213-10.1038--s41467-026-76479-3-tsg-log-likelihoods
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses Python's own `random` module (`random.seed`, `random.uniform`, a Mersenne Twister whose seeded stream has been the same since Python 3.2). NumPy, SciPy, PyMuPDF and matplotlib are for `checks.py` and `make_overlays.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Fig. 3 source data: Python random.seed(42), then random.uniform(3.5, median) and random.uniform(median, upper)
     Oncogenes cancer    lines 23-591: 569 of 569 within 1.5e-12 (largest |diff| 1.04e-12; 25 equal in all 13 printed decimals)
     Oncogenes noncancer lines 616-1182: 567 of 567 within 1.5e-12 (largest |diff| 1.03e-12; 25 equal in all 13 printed decimals)
     TSGs      cancer    lines 38-1217: 1180 of 1180 within 1.5e-12 (largest |diff| 1.04e-12; 63 equal in all 13 printed decimals)

   With bounds median - 1e-12 and median + 1e-12: 2316 of 2316 rows equal in all 13 printed decimals.

   2316 of 2316 generated rows reproduced (to within 1.5e-12; compare.csv has every row).
   ```
   Success means the last line reads `2316 of 2316 generated rows reproduced` and the exit status is 0. It writes `compare.csv`, with the published value, the generated value and their difference for every row. With the median itself as the block bound, the draws differ from the files by up to 1.04 × 10⁻¹² (see "Finding"), so a row counts as reproduced when it is within 1.5 × 10⁻¹² of the draw. With the bounds median − 10⁻¹² and median + 10⁻¹², all 2,316 rows agree in all 13 printed decimals.
5. **Check it by hand, without this repository's code.** Paste this into any Python 3 session:
   ```python
   import random
   random.seed(42)
   for i in range(3):
       print(f'{random.uniform(3.5, 7.24133985):.11f}')   # Fig. 3I, TSGs file, cancer
   random.seed(42)
   for i in range(2):
       print(f'{random.uniform(3.5, 5.3919284):.11f}')    # Fig. 3F, Oncogenes file, cancer
   ```
   It prints `5.89231296223`, `3.59357373519`, `4.52897814873`, `4.70974971972` and `3.54731855811`. The files list:

   | printed above | file, line | value in the file |
   |---|---|---|
   | 5.89231296223 | TSGs, line 38 | 5.8923129622278 |
   | 3.59357373519 | TSGs, line 39 | 3.5935737351931 |
   | 4.52897814873 | TSGs, line 40 | 4.5289781487324 |
   | 4.70974971972 | Oncogenes, line 23 | 4.7097497197229 |
   | 3.54731855811 | Oncogenes, line 24 | 3.5473185581112 |

## Dataset

The two files are the per-gene values behind Fig. 3F and Fig. 3I. Their names give the panel and the gene set; the groups `cancer` and `noncancer` are the panels' "cancer-associated sites" and "cancer-unrelated sites"; the row counts (591 and 1,217 per group) are the panels' printed n. The workbook `Figure1,4 and FigS source-data.xlsx` in the same zip has a sheet `Fig3` with each panel's n, mean, median, SD, quartiles and whiskers; its rows `3F Onco cancer 2Ln`, `3F Onco noncancer 2Ln`, `3I TSG cancer 2Ln` and `3I TSG noncancer 2Ln` are the statistics of these files, generated rows included (`fig3_summary_sheet.csv`; observation 4).

What the paper says:

- Fig. 3 legend: "Each point represents a gene; total numbers of genes per group are indicated below the boxplots." Panel F: "Differential log-likelihood values between cancer-associated and cancer-unrelated sites in longer-lived versus shorter-lived species in oncogenes." Panel I: "Differential log-likelihood values between cancer-associated and cancer-unrelated sites in longer-lived versus shorter-lived species in TSGs." And: "Source data are provided as a Source Data file."
- Results: "In tumor suppressor genes, cancer-associated sites showed a more pronounced difference in selection between longer- and shorter-lived species than did cancer-unrelated sites (Fig. 3G–I), and selection at sites within tumor suppressor genes (TSGs) was positively associated with lifespan. By contrast, oncogenes exhibited no consistent lifespan-related differences in selection for either cancer-associated or cancer-unrelated sites (Fig. 3D–F)."
- Methods, "Calculating ω using the branch model": the branch model of PAML "was used to calculate the selection of longer-lived and shorter-lived species."
- Data availability: "Source data are provided with this paper as a Source Data file." Code availability: "All custom code required to reproduce the analyses reported in this study is available on GitHub at https://github.com/XiaoxiaoZhang57/cancer_m6A_program".
- The paper's random sampling concerns control sites ("we randomly sampled nearby, cancer-unrelated positions in the human genome"). No sentence says that per-gene values were simulated or generated. The authors' GitHub repository has no script that draws random numbers for Fig. 3.

## Finding

The complete program, in the order of the draws:

```python
import random

# Fig. 3F, file "Fig3 BoxPlotData_ln2.cancer.noncancer.Oncogenes.txt"
# group "cancer": lines 1-21 hold other values, line 22 holds the median 5.3919284
median = 5.3919284
random.seed(42)
onco_cancer = []
for i in range(284):                       # lines 23-306, below the median
    onco_cancer.append(random.uniform(3.5, median))
for i in range(285):                       # lines 307-591, above the median
    onco_cancer.append(random.uniform(median, 26))

# group "noncancer": lines 592-614 hold other values, line 615 holds the median 6.07093271842
median = 6.07093271842
random.seed(42)
onco_noncancer = []
for i in range(284):                       # lines 616-899, below the median
    onco_noncancer.append(random.uniform(3.5, median))
for i in range(283):                       # lines 900-1182, above the median
    onco_noncancer.append(random.uniform(median, 50))

# Fig. 3I, file "Fig3 BoxPlotData_ln2.cancer.noncancer.TSGs.txt"
# group "cancer": lines 1-36 hold other values, line 37 holds the median 7.24133985
median = 7.24133985
random.seed(42)
tsg_cancer = []
for i in range(590):                       # lines 38-627, below the median
    tsg_cancer.append(random.uniform(3.5, median))
for i in range(590):                       # lines 628-1217, above the median
    tsg_cancer.append(random.uniform(median, 26))

# the rows as the files print them
for v in onco_cancer:
    print(f'cancer\t{v:.13f}')
for v in onco_noncancer:
    print(f'noncancer\t{v:.13f}')
for v in tsg_cancer:
    print(f'cancer\t{v:.13f}')
```

- **Distribution.** Uniform on [3.5, median] and on [median, 26] (cancer groups) or [median, 50] (3F noncancer). The lower bound 3.5 lies below every six-decimal row of the two files (smallest 3.844246, observation 1).
- **Stream positions.** Each group restarts the seed, so all three groups begin with the same draws (positions 0–283 or 0–589 for the lower block, then the next 283–590 for the upper block).
- **Block sizes.** In each group the rows before the median row split 11/10, 11/12 and 18/18 below/above the median; the blocks (284/285, 284/283, 590/590) bring both sides to 295 or 608, so the median of all 591 or 1,217 rows is the listed median row (observation 1).
- **The median rows.** 5.3919284, 6.07093271842 and 7.24133985 are printed with 7, 11 and 8 decimals, unlike the 6-decimal rows around them. They are not the medians of the rows before them (5.390456, 6.074086, 7.243161).
- **Precision.** All values are printed with 13 decimals. The files' 6-decimal rows print as, for example, 6.1963820000019, up to 4.0 × 10⁻¹² away from 6 decimals. With the median as the block bound, the generated rows are within 1.04 × 10⁻¹² of the draws, but only 113 of 2,316 agree in the 13th decimal (observation 2). The differences are −10⁻¹² × u in the lower block and +10⁻¹² × (1 − u) in the upper block: drawn with `uniform(3.5, median - 1e-12)` and `uniform(median + 1e-12, upper)`, all 2,316 rows agree in all 13 printed decimals (`replay.py`).
- The paper does not say that these values were simulated.

"How to reproduce" above shows how to run it and check it.

## Published vs generated values

The first two and the last row of each block, from `compare.csv` (all 2,316 rows are there):

| panel, file | group | recipe (draws) | file line | published | generated | diff |
|---|---|---|---|---|---|---|
| Fig. 3F, Oncogenes | cancer | `uniform(3.5, 5.3919284)` (draws 0-283) | 23 | 4.7097497197229 | 4.709749719723547 | -6.47e-13 |
| Fig. 3F, Oncogenes | cancer | `uniform(3.5, 5.3919284)` (draws 0-283) | 24 | 3.5473185581112 | 3.547318558111212 | -1.20e-14 |
| Fig. 3F, Oncogenes | cancer | `uniform(3.5, 5.3919284)` (draws 0-283) | 306 | 3.9994386406371 | 3.999438640637378 | -2.78e-13 |
| Fig. 3F, Oncogenes | cancer | `uniform(5.3919284, 26)` (draws 284-568) | 307 | 15.4596277879755 | 15.459627787974966 | 5.33e-13 |
| Fig. 3F, Oncogenes | cancer | `uniform(5.3919284, 26)` (draws 284-568) | 308 | 24.0491676302555 | 24.049167630255454 | 4.62e-14 |
| Fig. 3F, Oncogenes | cancer | `uniform(5.3919284, 26)` (draws 284-568) | 591 | 18.4901117744326 | 18.490111774432194 | 4.05e-13 |
| Fig. 3F, Oncogenes | noncancer | `uniform(3.5, 6.07093271842)` (draws 0-283) | 616 | 5.1439232771893 | 5.143923277189924 | -6.24e-13 |
| Fig. 3F, Oncogenes | noncancer | `uniform(3.5, 6.07093271842)` (draws 0-283) | 617 | 3.5643009689143 | 3.564300968914348 | -4.80e-14 |
| Fig. 3F, Oncogenes | noncancer | `uniform(3.5, 6.07093271842)` (draws 0-283) | 899 | 4.1786848498375 | 4.178684849837786 | -2.86e-13 |
| Fig. 3F, Oncogenes | noncancer | `uniform(6.07093271842, 50)` (draws 284-566) | 900 | 27.5316813206854 | 27.531681320684857 | 5.44e-13 |
| Fig. 3F, Oncogenes | noncancer | `uniform(6.07093271842, 50)` (draws 284-566) | 901 | 45.8415203475132 | 45.84152034751314 | 6.39e-14 |
| Fig. 3F, Oncogenes | noncancer | `uniform(6.07093271842, 50)` (draws 284-566) | 1182 | 10.7071568677631 | 10.707156867762183 | 9.17e-13 |
| Fig. 3I, TSGs | cancer | `uniform(3.5, 7.24133985)` (draws 0-589) | 38 | 5.8923129622278 | 5.892312962228399 | -5.99e-13 |
| Fig. 3I, TSGs | cancer | `uniform(3.5, 7.24133985)` (draws 0-589) | 39 | 3.5935737351931 | 3.5935737351931594 | -5.95e-14 |
| Fig. 3I, TSGs | cancer | `uniform(3.5, 7.24133985)` (draws 0-589) | 627 | 3.6073764453521 | 3.607376445352147 | -4.71e-14 |
| Fig. 3I, TSGs | cancer | `uniform(7.24133985, 26)` (draws 590-1179) | 628 | 23.2040749100641 | 23.204074910064 | 9.95e-14 |
| Fig. 3I, TSGs | cancer | `uniform(7.24133985, 26)` (draws 590-1179) | 629 | 10.6524119321465 | 10.652411932145686 | 8.14e-13 |
| Fig. 3I, TSGs | cancer | `uniform(7.24133985, 26)` (draws 590-1179) | 1217 | 16.6255911948900 | 16.625591194889527 | 4.73e-13 |

## Figure 3 compared with the source data

`make_overlays.py` reads the vector drawing of Fig. 3F and 3I in the article PDF (page 7): each box's rectangle, median line and whisker ends, and the y-axis ticks. The axis is calibrated on the labelled ticks 5 and 8; the ticks 6 and 7 then read back within 0.034 units. The box statistics are recomputed from the files (quartiles as in the workbook's `Fig3` sheet; whiskers at the most extreme values within 1.5 × IQR). The panels draw no individual points.

| panel | group | rows in file (generated) | published box Q1–Q3 (whiskers) | file box Q1–Q3 (whiskers) | printed median / file median | box statistics within 0.05 |
|---|---|---|---|---|---|---|
| 3F | cancer | 591 (569) | 5.00–5.80 (4.79–6.22) | 4.45–15.79 (3.50–26.00) | 5.39 / 5.3919 | 0 of 5 |
| 3F | noncancer | 591 (567) | 5.57–6.39 (5.39–6.82) | 4.75–26.94 (3.50–50.00) | 6.07 / 6.0709 | 0 of 5 |
| 3I | cancer | 1,217 (1,180) | 6.87–7.85 (6.51–8.36) | 5.39–16.68 (3.50–25.99) | 7.24 / 7.2413 | 1 of 5 |
| 3I | noncancer | 1,217 (0) | 5.61–6.60 (5.24–7.13) | 4.77–8.95 (3.51–12.52) | 6.03 / 6.0330 | 0 of 5 |

- **Medians.** The numbers printed in the boxes equal the file medians rounded to 2 decimals in all four groups. The drawn median lines sit at 5.33, 5.96, 7.27 and 6.08, which is 0.03–0.11 from the printed numbers.
- **Boxes and whiskers.** None of the published boxes or whiskers is the file's. The published boxes are 0.80–0.99 units tall; the file's IQRs are 11.35, 22.19, 11.29 and 4.18. The published axes stop at 8.67 (3F) and 8.83 (3I); in the files 245, 274, 560 and 316 rows lie above those values.
- **Counts.** The printed n (591, 591, 1,217, 1,217) equals the number of rows, generated rows included.
- **Significance.** The figure prints "ns" for 3F and "*" for 3I. A two-sided Wilcoxon rank-sum test on the files gives P = 5.8 × 10⁻⁹ for 3F and 3.5 × 10⁻³⁷ for 3I; the paper's branch-model section describes a confidence-interval criterion, not a test on these rows (observation 5).

## Figure overlays

The article is licensed CC BY-NC-ND 4.0, which does not allow sharing adapted material, so the overlays drawn on the published panels stay in the local, uncommitted `sources/` folder. The images below contain no part of the published figure: for each group they show the file's values (red: rows the generator reproduces; blue: other rows) as short dashes, the box recomputed from the file, and the published box redrawn from the coordinates measured in the PDF.

![Fig. 3F: the Oncogenes file's values and box, beside the published box measured from the PDF](overlays/figure_3f_replot.png)

Replot of Fig. 3F of Zhang et al. 2026 (CC BY-NC-ND 4.0) from the source-data file and the measured box coordinates.

![Fig. 3I: the TSGs file's values and box, beside the published box measured from the PDF](overlays/figure_3i_replot.png)

Replot of Fig. 3I of Zhang et al. 2026 (CC BY-NC-ND 4.0) from the source-data file and the measured box coordinates.

## Supporting observations (`python checks.py`)

1. **Layout.** In each generated group the file lists 21, 23 or 36 six-decimal values, then the median row, then the generated rows. Those six-decimal values span 3.95–25.84 (3I cancer), 4.04–25.84 (3F cancer) and 3.97–44.59 (3F noncancer); the generated rows fill 3.50–26.00 and 3.50–50.00. Each group ends with equal counts below and above its median (295/295 and 608/608).
2. **Precision.** The six-decimal rows deviate from 6 decimals by up to 1.9 × 10⁻¹² (3F cancer, 3I cancer), 2.9 × 10⁻¹² (3F noncancer) and 4.0 × 10⁻¹² (3I noncancer). The generated rows are within 1.04 × 10⁻¹² of the draws; 1,175 of 2,316 are within 5 × 10⁻¹³, and 113 agree in all 13 decimals (with the bounds median ± 10⁻¹², all 2,316 do). One generated row (3I line 810, 10.2123020000042) happens to lie within 4.2 × 10⁻¹² of a six-decimal number.
3. **Shared values.** 8 six-decimal values appear in both the 3F and the 3I cancer groups, and 6 in both noncancer groups (for example 44.590784).
4. **The workbook's `Fig3` sheet** gives, for all four groups, the n, mean, median, SD, minimum, maximum, Q1 and Q3 of these files with the generated rows included (all 32 agree to the printed digits).
5. **Rank-sum tests.** All rows: P = 5.8 × 10⁻⁹ (3F) and 3.5 × 10⁻³⁷ (3I). Only the six-decimal and median rows (22 vs 24, 37 vs 45 rows): P = 0.62 (3F) and 0.037 (3I).
6. **Figure comparison:** the table above.
7. **3I noncancer** (no match): its 1,172 rows with 10–12 decimals split 586/586 around its median 6.033 and span 3.51–12.00. No scale maps them from 3.5 or 6.033 onto the first 3,000 draws of Python `random`, NumPy `RandomState` or NumPy `default_rng` for seeds 42, 0, 1, 1234 or 2024 (at most 3–5 rows share a scale; a match would put hundreds on one).

## Not explained

- **Fig. 3I noncancer.** The group has the same structure as the other three: 42 six-decimal rows (13–14 printed decimals), a median row 6.033, and 1,172 rows printed with up to 12 decimals, 586 below and 586 above 6.033, between 3.508 and 11.998. Unlike the others, the file stores the group sorted, followed by two unsorted rows (12.521406 and 44.590784). No generator or seed tested reproduces the 1,172 rows (observation 7; sorting removes the draw order the screen needs). They may be draws from a generator or seed not tested, or other values.
- **The median rows** (5.3919284, 6.07093271842, 7.24133985, 6.033): where they come from. They are not the medians of the six-decimal rows listed before them.
- **The published boxes.** Which values the box plots in Fig. 3F and 3I were drawn from: they agree with the files only at the medians.
- **Panels 3A–3E, 3G and 3H.** Their per-gene values are not in the Source Data zip; only the `Fig3` summary rows are. Fig. 3C has no per-gene file either.

## Open checks

- Whether the authors hold the per-gene PAML log-likelihoods for all 591 oncogenes and 1,217 TSGs.
- Search the 3I noncancer rows with more generators and seeds, including draws taken before sorting with other bounds.
- The other Source Data files (Figs. 1, 2 and 4, Supplementary figures) were not screened: one CPU screen of the 115 numeric columns of `Figure1,4 and FigS source-data.xlsx` stopped at its 600 s limit, and the site-level files are hundreds of MB.
- No earlier version of the work was found: a Europe PMC search for the title and for preprints by Xuming Zhou returned only this article. The authors' GitHub copy of both files is unchanged since its first commit (21 January 2026).

## Technical notes

- `random.uniform(a, b)` returns `a + (b - a) * random.random()`; `random.random()` takes two 32-bit outputs of the Mersenne Twister per draw (53-bit doubles). The kit label is `python_random:uniform`.
- The replay kit (`rngdetect_replay_kit/`, "Generator details" below) read line 1 of the TSGs file as a header, so it names the value column '13.4921240000001' and its cell B38 is line 38. Its tolerance is about 10⁻¹⁰ of each value, looser than `replay.py`'s 1.5 × 10⁻¹².
- The screen matched only the 3I cancer group (the only file in its corpus). The 3F groups were found by fitting the same recipe and confirmed with `rngdetect screen` on the two columns (`screen/fig3f_oncogenes_screen.json`: `python_random:uniform`, seed 42, offsets 0 and 284 in both columns).

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | , column '13.4921240000001' | `random.seed(42)`, then 590 × `3.5 + 3.74133985 * random.random()` | — | 0–589 | 590 of 590 |
| F1B2 | , column '13.4921240000001' | `random.seed(42)`, then 1180 × `7.24133985 + 18.75866015 * random.random()` | — | 590–1179 | 590 of 590 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `fig3_source_data.csv` | both Fig. 3 source-data files, transcribed (3,616 rows: file, panel, line, group, value as printed) |
| `fig3_summary_sheet.csv` | sheet `Fig3` of `Figure1,4 and FigS source-data.xlsx`, transcribed |
| `replay.py` | regenerates the 2,316 rows and compares each; writes `compare.csv` |
| `compare.csv` | published, generated and difference for every generated row |
| `checks.py` | the supporting observations |
| `make_overlays.py` | reads Fig. 3F and 3I from the article PDF; writes `figure_points.csv`, `figure_comparison.csv` and `overlays/` |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_points.csv` | box, median and whisker positions measured on the published panels |
| `figure_comparison.csv` | published vs recomputed box statistics per panel and group |
| `overlays/` | the two replots |
| `screen/` | the Fig. 3F columns as screened, and the `rngdetect screen` output for them |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This project was granted by the National Natural Science Foundation of China (No. 32270437), Investigation of Nationally Protected Wildlife Species in Tongren Region, Guizhou Province (GZKPC-2025-01), the Institute of Zoology, Chinese Academy of Sciences (2023IOZ0104), the Innovative Talents International Cooperative Training Project of China Scholarship Council (No. CXXM20230124) and the Prevention and Control of Emerging and Major Infectious Diseases-National Science and Technology Major Project (2026ZD01911000)."
