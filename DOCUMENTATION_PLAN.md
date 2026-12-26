# MLAP Documentation Plan

Working plan for the MLAP documentation. Rewritten 2026-09-20 to record what is
built and to set out what remains; reviewed 2026-12-26.

## 1. Status

The documentation site is **built and live**. Eighteen pages covering a user
guide, a scientific assessment, the Claude Opus score card, and contributing and
optimization pages.

| | |
|---|---|
| Toolchain | MkDocs + Material theme, plain Markdown in `docs/` |
| Build | `.github/workflows/docs.yml`, `mkdocs build --strict` with link validation |
| Canonical URL | `https://software.llnl.gov/MLAP/` — **not yet live** |
| Live now | `https://pkjha-aero.github.io/Wildfire_ML/` |
| Merged so far | PRs #14–#28 and #30–#41 |

`llnl.github.io/MLAP` redirects to `software.llnl.gov/MLAP` — LLNL serves its
GitHub Pages under a custom domain. Enabling Pages on `LLNL/MLAP` needs
organisation-level access, which the author does not have; the fork publishes in
the meantime.

## 2. Completed

- **Scaffold and deployment** — MkDocs, Material, MathJax, GitHub Action, Pages
- **User guide** — installation, one page per pipeline step, HPC submission
- **JSON reference** — every parameter across all five steps and the driver
- **Scientific assessment** — data sampling, historical data, Random Forest
  parameters, physical quantities, and the MLP study on its own page
- **Design assessment** — independent review of the automation architecture
- **Figures** — 37 assets: 23 from the manuscripts, 14 from the simulation output
- **Presentation** — three-level nested sidebar, integrated page TOC, ReadTheDocs
  code-block styling

## 3. Source material

Local reference material lives in `ForClaude/` at the repo root. It is
**gitignored** and must never be committed.

| Path | Contents |
|---|---|
| `EMS_Paper_2024_10_23_PKJ_Only.docx` | Software paper — complete. 9 tables, 18 figures, appendices A.1–A.5 |
| `AI4ES_Paper_WIP_2026_09_18.docx` | Science paper — work in progress, 28 figures |
| `Wildfire_Results/` | Simulation output, formerly `Wildfire_Scratch` |

Published results archive:
<https://drive.google.com/drive/folders/1Mi1s9He0AsPTgG9OjPES-twJyBbZREdV>

## 4. Provenance approach

Results in the documentation must be traceable to the runs that produced them.

**The identifier is the primary mechanism, not the link.** Every study cites its
evaluation collection — `eval_015_RF_estimator_effect` — and every dataset cites
its `data_set_count`. These are location-independent: they identify a run whether
the archive sits on Google Drive, a DOI, or an LLNL filesystem.

**The archive location is stated once.** A single pointer on the Science overview
page says where the results live. If the location changes, one line changes
rather than twenty.

### Recommendation: move to a DOI when convenient

Google Drive is fine as an interim but is weak for published science:

- Folder links break when permissions, ownership or folder structure change
- No version history, so "the results as of the paper" cannot be pinned
- Not citable — a reviewer cannot cite a Drive URL
- Not archival — it disappears if the account does

**Zenodo** would be the better home: a permanent DOI, versioned, citable in the
AI4ES paper, and free for records up to 50 GB. The 582 MB archive fits
comfortably. Uploading the `Output/Step4_Eval` tree alone — 757 metric CSVs plus
plots — would cover everything the documentation cites.

Until then, the Drive link serves, and the identifiers mean nothing breaks when
it is replaced.

## 5. Outstanding work

The coverage audit of 2026-09-20 listed six gaps. The two manuscripts are fully
accounted for; the gaps were in the source code and simulation output. Reviewed
2026-12-25: four are closed, and the other two are settled or waiting on the author.

| # | Gap | Status |
|---|---|---|
| 1 | Evaluation collections not named in the docs | **Done** — all 27 named; 24 as study sources, 3 listed as exploratory |
| 2 | `Trends/` — 28 plots, 2015–2099 | **Deferred** — needs the author |
| 3 | Per-model config files unmentioned | **Done** — Step 3 page |
| 4 | SVM and MLP hyperparameters not documented | **Done** — JSON reference |
| 5 | `_Helper.py` modules never mentioned | **Done** — Contributing page |
| 6 | `Step2_PrepData` and `Step5_Analyze` outputs unused | **Excluded** by decision |
| 7 | Extraction time and memory in `WildfireDataDefn.xlsx` undocumented | **Done** — see below |
| 8 | Feature counts on the Physical Quantities page | **Done** — see below |
| 9 | Time and memory for Steps 2 and 3 | **Needs new runs** |
| 10 | Installation page omitted `xarray`, `psutil`, `plotly` and `kaleido` | **Done** — now lists them, with the versions that work |
| 11 | Score card explained the `cols_feature` values of datasets 39–42 wrongly | **Done** — a miscount, fixed in the code in February 2024 |
| 12 | The software DOI and OSTI record were not mentioned | **Done** — README and home page |
| 13 | The values on the Step 5 maps are too high | **Warning added** — see below. The maps need to be made again |
| 14 | The sampling advice rests on a random test split | **Caution added** — see below. Needs a full-size test |
| 15 | Statements that did not match the code or the archive | **Done** — sampling order, Python version, missing Step 3 files, MLP training R² |

### 2. Trends — deferred

Twenty-eight plots covering 2015–2020, 2029–2034, 2044–2049 and 2094–2099. They
are listed in the Science overview and mentioned in the score card, but not
explained. `Analyze_RRM.py` reads a trends configuration, which points to E3SM
regionally refined model output. Neither manuscript covers this work. **Needs the
author's input on what it is and whether it belongs in the documentation.**

### 6. Unused simulation output — excluded

`Output/Step2_PrepData` (260 label distributions) and `Output/Step5_Analyze`
(21 fuel maps) are not used; the documentation uses the manuscript's versions of
these figures instead. Excluded by decision, not oversight.

### 7. Extraction time and memory

From the `DataSet` tab, columns T–AH. Timings exist for datasets 15–67.

- **Step 1** — cost table, a fitted estimate and what the figures measure
- **Running on HPC** — choosing a time limit; 25 of 53 runs exceeded 24 hours
- **Optimizations** — memory saved by each version of the reading code
- **Data Sampling, Historical Data** — cost beside accuracy

Left out: the 0.75 s per file (AB–AC) and 0.002 s per read (AJ–AK) columns are
planning estimates, not measurements. The fit replaces them.

For the author to confirm: the machine used, and what `INC` means for datasets
68–78.

### 8. Physical Quantities feature counts

The table under "Is the substitution worth it?" counted elevation as a time-varying
quantity, giving 49, 49 and 41 features. The counts are 41, 41 and 33, so the saving
of 8 features is about 20% rather than 16%. Checked by running the Step 2 and Step 3
scripts on a small synthetic dataset and reading the count from each trained model.
The 49 is the size of the full prepared table, which holds `T2`, `RH` and `VPD`
together; none of the three options trains on all of it.

### 9. Steps 2 and 3 cost

Both scripts print total time and memory, and `TrainModel.py` prints training time,
but none of it is saved to a file and the archive has no logs. Writing these values
to the metrics CSV would let the docs cover training cost, including the
`n_estimators` trade-off.

### 13 and 14. What the public data test showed

In December 2026, Steps 1 to 5 were run on public data: the fuel moisture reanalysis
of Farguell et al. (2024) with NOAA HRRR weather, for 296 hours. The scripts and data
are not in this repository. Three results affect these pages:

- **Step 5 maps.** Step 5 scales its input with the statistics of the hour being
  predicted, not those of the training data. For a dry hour with a true average of
  0.051, a Random Forest predicted 0.126. With the training scaling it predicted 0.053.
- **Sampling.** On periods kept out of training, more hours helped more than more
  grid points, which is the reverse of the random split. The pages now say so and call
  the question open.
- **MLP.** The stopping rule matters on small datasets and probably not at the size of
  the MLP studies. See item 2 in the next section.

## 6. Defects carried forward

1. **Manuscript error — confirmed by the author.** The AI4ES paper states that R²
   rises with temporal sample size. Every metric shows the opposite: test R² falls
   0.8216 → 0.8001 and RMSE rises 0.0288 → 0.0301 as sampled reference times go
   2,000 → 4,999. The documentation states the correct direction. **The
   manuscript still needs the same fix.**

2. **The MLP underfits, and the reason is not known.** Train and test R² are within
   0.0025 of each other. The stopping rule (`tol` of 1e-3) was thought to be the cause.
   A test on public data suggests it is not at this size: the rule costs a lot with
   tens of thousands of training rows and almost nothing with 578,000. All eight MLP
   studies stay marked as provisional. A rerun of the baseline with `tol` at 1e-6
   would settle it.

3. **`features_to_read` → `qois_to_read` rename is incomplete.** The code and
   in-repo configs are correct. Remaining: EMS Appendix A.1 still shows the old
   key; 14 local variable names in `Extract_DFM_Data_Helper.py` and
   `Analyze.py:462` still use it; and all archived Step 1 configs use the old key
   and **will not run** against current code.

4. **EMS Table 6 omits a scaler.** It states four options and lists three; the
   code supports `Standard` as well, which is what the Random Forest
   configuration uses.

5. ~~**Command-line input is commented out.**~~ Fixed: all seven step scripts
   now read their JSON paths from `sys.argv`, with the absolute development
   paths kept commented above for testing and experimentation.

6. **No docstrings.** 0 of 77 functions and classes. Forecloses API autodoc.

7. **Step 1 output cannot be read under pandas 3.** `Extract_DFM_Data_Helper.py:1280`
   stores `FM_ts` as an (n, 1) text array. Under pandas 3.1.2 the file saves without
   error, but Step 2 cannot load it. Under 2.3.3 both steps work. Line 1395 already
   flattens the same array. Step 4 also fails under pandas 3, because its heatmaps
   call `applymap`, which pandas 3 removed. Until both are fixed, use pandas 2.

8. **Step 4 heatmaps depend on `orca`, and plotly 7 breaks Steps 3–5.**
   `TrainModel_Helper.py` sets an `orca` path under the author's LLNL home folder
   (lines 17–18) and writes heatmaps with `engine="orca"` (line 670). `orca` is no
   longer maintained and plotly 7 removed support for it, so the module fails on
   import. Letting `kaleido` write the files worked in a test copy with plotly 6.9
   and 7.3, but current `kaleido` needs Chrome or Chromium. Once items 7 and 8 are
   fixed, the version limits and warnings on the Installation page can go.

Items 3–6 and the wider engineering gaps are covered in `IMPROVEMENT_SCOPE.md`
(gitignored).

## 7. Open questions

- **Grid spacing** — the pages say 3 km. The land point counts in the dataset registry
  match the public 2 km grid over the same area, and not a 3 km one. The grid spacing in
  the header of one raw file would settle it. The pages stay as they are until then.
- **GitHub Pages on `LLNL/MLAP`** — needs an organisation owner. Until then the
  canonical URL stays dark.
- **`Trends/` provenance** — what is this work, and does it belong here?
- **Zenodo DOI** — worth doing before the AI4ES paper cites these results.
