# Tests of the pipeline

These tests run Steps 1 to 4 on made-up data and check the results against the right answer, which is known because the data follows a simple drying law. The pipeline's code is run as it is.

[TEST_RECORD.md](TEST_RECORD.md) lists the runs made so far.

## Run them

Use Python 3.10, as the [installation page](../docs/user-guide/installation.md) says.

```bash
conda create -n mlap-v1-tests -c conda-forge python=3.10 pip
conda activate mlap-v1-tests
pip install -r tests/requirements.txt

cd tests
pytest                              # everything, about 2 minutes on a laptop
pytest --ignore=test_archive.py     # without the archived results, about 1 minute
pytest --reuse                      # only the checks, on the results of the last run
```

GitHub runs them on every pull request, without the archive test. The website's page on [testing](../docs/development/testing.md) says what runs there, and lists more ways to run single parts by hand.

The steps run three at a time and need about 1.5 GB of free memory. The output takes about 50 MB in `output/`, with a report of each run in `output/reports/`. Git ignores that folder.

The archive test needs the results archive, which the [main README](../README.md) links to, in `ForClaude/Wildfire_Results/`. Set `MLAP_ARCHIVE` if it is somewhere else. Without it, the test is skipped.

## The made-up data

[synthetic_data.py](synthetic_data.py) writes one file per hour in the layout Step 1 reads: 42 days from 20 October 2018, on a grid of 24 × 20 points. It includes sea, mountains, a corner removed as "Nevada", three periods of rain, and two hot, dry spells lasting days. Every value comes from a fixed seed.

Fuel moisture follows this law exactly, so a good model must find it:

- It moves towards `0.03 + 0.0025 RH − 0.0005 (T − 273.15)`, or 0.28 in rain.
- It closes the gap with a time lag of 1, 10, 100 or 1000 hours.

This is not real weather or real fuel moisture. High scores here say that the code works, not that a model is good.

## What is tested

| File | Checks |
|---|---|
| [test_synthetic_data.py](test_synthetic_data.py) | The data is the same every time, obeys the law, and has the rain and dry spells that other tests need |
| [test_functions.py](test_functions.py) | Single functions: VPD against steam tables, wind speed, history hours, fire window, choice of inputs, misspelled settings, the list of jobs to submit |
| [test_steps_1_to_4.py](test_steps_1_to_4.py) | Step 1 takes the right hours and places. Step 2 makes the right inputs and classes. Five regression models and two Random Forest classifiers learn the law. Step 4's tables match Step 3 |
| [test_archive.py](test_archive.py) | Step 4 gives the archived tables again: 92 columns in 18 Random Forest collections |

**Not covered:** Step 5, the climate script, `Trends/`, batch jobs on a cluster, missing or incomplete input files, and real data. These tests are a start, not a full assessment of the code.

## How the pipeline is run

- [run_step.py](run_step.py) runs each script unchanged, with two things around it replaced: random numbers start from a fixed seed, and heatmaps are saved as data (`.json`) in place of images, so neither `orca` nor a browser is needed.
- [pipeline.py](pipeline.py) writes the configurations, starting from the pipeline's own sample files, runs the steps and loads their results.
- [conftest.py](conftest.py) runs everything once before the tests, and [reporting.py](reporting.py) writes the report.
