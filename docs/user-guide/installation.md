# Installation

## Requirements

MLAP is pure Python and needs **Python 3.10**. Step 1 stops with an error on 3.11
and newer, because it passes a set to `random.sample`, which no longer accepts one.
Python 3.10 is no longer maintained, so your system may not offer it. `conda` and
`uv` can both install it.

It relies on the scientific Python stack:

| Package | Used for |
|---|---|
| `numpy` | Array handling throughout |
| `pandas` (version 2) | Extracted and prepared data are pandas DataFrames |
| `scikit-learn` | All ML models, scalers, and metrics |
| `matplotlib` | Plots at every step |
| `xarray` | Opening the raw reanalysis files |
| `netCDF4` | Lets `xarray` read those files |
| `psutil` | Reporting memory use |
| `plotly` (below 7) | Step 4 heatmaps; loaded by Steps 3–5 |
| `kaleido` | Loaded with `plotly` by Steps 3–5 |

Install them with:

```bash
pip install numpy "pandas<3" scikit-learn matplotlib xarray netCDF4 psutil "plotly<7" kaleido
```

!!! warning "Newer versions do not work yet"
    With pandas 3, Step 1 saves its output without error, but Step 2 cannot read
    it. With plotly 7, Steps 3, 4 and 5 stop as they start.

!!! warning "Step 4 heatmaps need `orca`"
    This is a separate plotly program that is no longer maintained. It also needs
    the `requests` package, and its path is set on line 17 of
    `Step3_TrainModel/TrainModel_Helper.py`, so change that to your own copy.
    Without it, Step 4 stops at the first heatmap and leaves the remaining metrics
    unprocessed.

## Getting the code

```bash
git clone https://github.com/LLNL/MLAP.git
cd MLAP
```

The pipeline lives in `MachineLearningAutomationPipleline/`:

```text
MachineLearningAutomationPipleline/
├── Step1_ExtractData/
├── Step2_PrepareData/
├── Step3_TrainModel/
├── Step4_EvalModels/
├── Step5_Analyze/
└── SimulationScripts/
```

`Others/` holds archived and miscellaneous code that is not part of the pipeline.

## The scripts are the source of truth

Each pipeline step is a `.py` file, and that file is what runs and what you
edit. The batch scripts submit it directly.

```text
MachineLearningAutomationPipleline/Step1_ExtractData/Extract_DFM_Data.py
```

!!! note "Notebooks in the repository"
    Some steps still carry a `.ipynb` alongside the script, left from how the
    code was first written. They are **not** part of the pipeline and are not
    kept in step with the scripts, so treat them as history rather than as
    something to edit and convert.

## Running a step

Every step takes its JSON input file(s) as command-line arguments. Steps 2 and 3
also need the configuration of the steps before them, so the argument list grows:

```bash
# Step 1 — extract
python Extract_DFM_Data.py json_extract_data.json

# Step 2 — prepare
python Prepare_TrainTest_Data.py json_extract_data.json json_prep_data_label.json

# Step 3 — train
python TrainModel.py json_extract_data.json json_prep_data_label.json json_train_model_RF.json
```

[Step 4](step4-evaluate.md) takes only its own file.
[Step 5](step5-analyze.md) takes the files of Steps 1 to 3 and its own.

For running many cases on a cluster, see [Running on HPC](running-on-hpc.md).

!!! tip "Running a step without arguments, for testing"
    Each script reads its JSON paths from `sys.argv`, which is how the batch
    scripts invoke it. Directly above those lines sits a commented block of
    absolute paths:

    ```python
    # Input file paths for testing and experimentation.
    # Uncomment and edit these to run the script outside the batch system.

    #json_file_extract_data = '/p/lustre2/.../json_extract_data_022.json'

    # Input file paths taken from the command line.
    # This is how the batch scripts invoke this file, and the normal path.

    json_file_extract_data = sys.argv[1]
    ```

    Uncomment and edit them to run a step interactively with fixed inputs.
    Leave the committed copy on `sys.argv`, or batch jobs will silently read
    whichever file the absolute paths point at instead of their arguments.

## Data paths

The JSON files carry absolute paths to input data and output locations, for
example:

```json
"paths": {
    "data_files_location": "/p/vast1/climres/DFM_reanalysis",
    "extracted_data_base_loc": "/p/lustre2/jha3/Wildfire/Wildfire_LDRD_SI/01_WRF_Nelson_Data_Extracted"
}
```

These point at LLNL filesystems. **Change them to your own locations before
running anything.** See the [JSON Reference](json-reference.md) for every path
parameter.

## Trying it without the raw data

The raw hourly files are not part of this repository or of the
[results archive](../science/overview.md#results-archive). To see Steps 1 to 4 at
work without them, use the made-up data of the tests. With Python 3.10, from the main
folder of the repository:

```bash
pip install -r tests/requirements.txt
cd tests
pytest --ignore=test_archive.py
```

This writes 42 days of invented hourly weather and fuel moisture, runs the four steps
on them and checks the results, in about a minute. It needs about 1.5 GB of free
memory, but no `orca`. Afterwards, `tests/output/` holds the made-up files, the JSON
inputs, the datasets, the trained models and the evaluation tables, so you can see
what each step reads and writes.
[`tests/README.md`](https://github.com/LLNL/MLAP/blob/development/tests/README.md)
has the details.
