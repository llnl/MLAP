# Testing

MLAP has 55 tests. The main ones run Steps 1 to 4 on made-up weather and fuel
moisture, where the right answer is known, and check what comes out. GitHub runs 37
of the 55 on every pull request. You can run all of them by hand.

| File in `tests/` | Tests | What it checks | On a pull request |
|---|---|---|---|
| `test_synthetic_data.py` | 4 | The made-up data is the same every time, follows its law, and has the rain and dry spells that other tests need | Yes |
| `test_functions.py` | 11 | Single functions: VPD against published values, wind speed, the hours of the history, the fire window, the choice of inputs, misspelled settings, and the list of jobs to submit | Yes |
| `test_steps_1_to_4.py` | 22 | Step 1 takes the right hours and places. Step 2 makes the right inputs and classes. The models of Step 3 learn the law. The tables of Step 4 match Step 3 | Yes |
| `test_archive.py` | 18 | Step 4 gives the tables of 18 archived Random Forest collections again | No, it needs the [results archive](../science/overview.md#results-archive) |

**Not covered:** Step 5, the climate script, batch jobs on a cluster, missing or
incomplete input files, and real data.

## What runs on a pull request

Opening a pull request starts two checks, and so does every later push to it. Their
results appear at the bottom of the pull request's page after a minute or two.

| Check | What it does | It fails when |
|---|---|---|
| `tests / pipeline` | Runs Steps 1 to 4 on the made-up data, and then the 37 tests | A step stops, or a result is wrong |
| `tests / website` | Builds this site with `mkdocs build --strict` | A link to another page or heading of this site is broken, or a page is missing from the navigation |

Links to other websites are not checked.

If `pipeline` fails, click on the check and read the end of **Run the tests**. The
logs of all steps can be downloaded from the same run, as `test-output`.

GitHub may hold back the checks on a first contribution until a maintainer approves
them. Both are defined in `.github/workflows/tests.yml`. After the merge, another
workflow, `docs.yml`, builds the site once more and publishes it.

## What you can run by hand

Use Python 3.10, as the [installation page](../user-guide/installation.md) says. Set
up the tests once, from the main folder of the repository:

```bash
pip install -r tests/requirements.txt
```

Then change to `tests/` and choose what to run:

| What | Command in `tests/` | Time on a laptop |
|---|---|---|
| All tests | `pytest` | 2 minutes |
| The same as on a pull request | `pytest --ignore=test_archive.py` | 1 minute |
| Single functions only | `pytest test_functions.py` | 2 seconds |
| The archived tables only | `pytest test_archive.py` | 40 seconds |
| Only the checks, on the results of the last run | `pytest --reuse --ignore=test_archive.py` | 4 seconds |
| The same, but only tests with a certain word in their name | `pytest --reuse -k step2` | 5 seconds |

- **After a change to the pipeline's code,** leave out `--reuse`. It does not run the
  steps again, so it would check the old results.
- **Memory:** the steps run three at a time and need about 1.5 GB of free memory.
- **Archived tables:** these tests look for the archive in `ForClaude/Wildfire_Results/`.
  If your copy is somewhere else, set `MLAP_ARCHIVE` to its folder. Without a copy,
  the tests skip themselves.
- **Results:** everything goes to `tests/output/`, with a report of each run in
  `reports/` and the output of each step in `logs/`. Git ignores this folder, and you
  can delete it at any time.

To check the website in the same way as GitHub does, run this in the main folder:

```bash
pip install -r requirements-docs.txt
mkdocs build --strict
```

To run the two GitHub checks without a pull request, open the **Actions** tab of your
fork, choose **tests**, and press **Run workflow**. GitHub shows this button once
`tests.yml` is on the fork's default branch.

[`tests/README.md`](https://github.com/LLNL/MLAP/blob/v1.1/tests/README.md) explains
the made-up data and how the steps are run without changing their code.
[`tests/TEST_RECORD.md`](https://github.com/LLNL/MLAP/blob/v1.1/tests/TEST_RECORD.md)
lists the runs made so far.
