# Record of test runs

What was run, with which files, and what came out. Newest first. [README.md](README.md) explains the tests. Paths start from the project folder.

## 1 January 2027, 23:57: first run on GitHub

[Pull request #49](https://github.com/LLNL/MLAP/pull/49) started both checks of `.github/workflows/tests.yml` for the first time. Both passed without warnings ([run 53269090365](https://github.com/LLNL/MLAP/actions/runs/53269090365)).

| Check | Result | Time |
|---|---|---|
| `tests / pipeline` | 37 tests passed, and 18 skipped without the archive | 56 s, of which the tests took 22 s |
| `tests / website` | Strict build without warnings | 13 s |

- **Code tested:** commit `a759a4c` of the pull request. The pipeline and the tests are those of `6abb476`
- **Computer:** GitHub's `ubuntu-24.04`, with Python 3.10.22 and the packages installed anew from `tests/requirements.txt`
- **Files:** the output is in the logs of the run. GitHub deletes them after some time

## 1 January 2027, 23:25: in a fresh copy, as on GitHub

Before GitHub began to run the tests on every pull request, they were run here in the same way: in a new copy of the repository, without the results archive.

- **Code tested:** the pipeline and the tests of commit `6abb476` of branch `development`, unchanged
- **Computer, environment and data:** the same as in the first runs below, but with one step at a time instead of three

| Part | Command in `tests/` | Passed | Failed | Skipped | Time | Report in `tests/output/reports/` |
|---|---|---|---|---|---|---|
| All tests, without the archive | `pytest` | 37 | 0 | 18 | 71 s | `2027-01-01_232516.md` |
| Archived Step 4 tables, with `MLAP_ARCHIVE` set | `pytest test_archive.py` | 18 | 0 | 0 | 36 s | `2027-01-01_232626.md` |

The 18 skipped tests are the ones in the second row.

A dry run of `pip` found all packages in `tests/requirements.txt` for Python 3.10.

### Check of the website's check

Four errors were planted in a temporary copy of the website's files, one at a time, and each copy was built with `mkdocs build --strict` (MkDocs 1.6.1):

| Planted error | Result |
|---|---|
| A page is missing from the navigation | The build fails |
| A link leads to a page that does not exist | The build fails |
| A link leads to a heading that does not exist | The build fails |
| A link to another website is broken | The build passes, because such links are not checked |

Leave out the quiet option `-q`. With it, the build passed in spite of a broken link.

## 1 January 2027: first version of the tests

- **Code tested:** commit `5d87111` of branch `development`, unchanged
- **Computer:** a laptop with an Intel i7-8565U and 16 GB of memory, Ubuntu 24.04
- **Environment:** Python 3.10.22 with the packages in `tests/requirements.txt`
- **Data:** made by `tests/synthetic_data.py`. Only Python packages were downloaded

### Result

| Part | Passed | Failed | Time | Report in `tests/output/reports/` |
|---|---|---|---|---|
| Synthetic data and Steps 1 to 4 | 26 | 0 | 32 s | `2027-01-01_013233.md` |
| Single functions and archived Step 4 tables | 29 | 0 | 83 s | `2027-01-01_013130.md` |

An earlier run of all 55 tests in one go also passed, in 103 s.

**Step 3, R² on test rows:**

| Dataset | Rows | Random Forest | Gradient boosting | Linear | SVM | MLP |
|---|---|---|---|---|---|---|
| 901 | 1,800 | 0.988 | 0.991 | 0.997 | 0.980 | 0.997 |
| 902 | 600 | 0.973 | 0.982 | 0.874 | – | – |

The Random Forest classifiers put 99.7% of test rows in the right one of two classes, and 92% in the right one of ten.

The made-up law is nearly linear, so these scores do not say which model is better on real data.

### Check of the tests themselves

Three mistakes were planted in a temporary copy of the code: wind speed from one component, a wrong VPD constant, and Step 4 always reading training scores. The history, VPD and Step 4 tests failed, and the other 34 passed. The archive test was left out of this run.

### Files used

| Path | Used for |
|---|---|
| `MachineLearningAutomationPipleline/` | The code tested, and its sample JSON files |
| `ForClaude/Wildfire_Results/Output/Step3_Train/*_Regression_model_*_RF_eval.csv` | Archived scores. Only read |
| `ForClaude/Wildfire_Results/Output/Step4_Eval/eval_000_test/` to `eval_017_RF_bootstrap_effect/` | Archived tables to compare with. Only read |

### Files made

All are in `tests/output/` (49 MB), which git ignores. Every run replaces them, except the raw files and the reports. The folder can be deleted at any time.

| Path in `tests/output/` | Content |
|---|---|
| `synthetic_raw/2018/` | 1,008 hourly files, `wrf_YYYY-MM-DD_HH.nc` |
| `configs/` | JSON inputs for every step |
| `01_extracted/` | Step 1 tables for datasets 901 and 902 |
| `02_prepared/` | Step 2 tables: 901 for regression, two classes and ten classes, and 902 for regression |
| `03_models/` | Step 3 models, scores and plots |
| `04_evaluation/eval_001_synthetic/` | Step 4 tables and plots |
| `logs/` | The full output of every step |
| `reports/` | One report per run |
| `home/` | Stands in for the home folder, so that nothing is written to the real one |
| `synthetic_raw_made_by.txt` | Tells whether the raw files are still up to date |
