"""Write the JSON files for the synthetic data, from the pipeline's own samples, run its steps, and load the results."""
import hashlib
import json
import os
import pickle
import shutil
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

import numpy as np
import pandas as pd
import synthetic_data as synthetic

HERE = Path(__file__).resolve().parent
CODE = HERE.parent / "MachineLearningAutomationPipleline"
OUTPUT = Path(os.environ.get("MLAP_TEST_OUTPUT", HERE / "output"))
RAW, CONFIGS, LOGS = OUTPUT / "synthetic_raw", OUTPUT / "configs", OUTPUT / "logs"
WORKERS = 3                                               # steps at a time, about 400 MB each

VARIABLES = ["HGT", "UMag10", "T2", "RH", "PREC", "SW"]
DATASETS = {901: 30, 902: 10}                             # dataset number: grid points for each reference hour
REFERENCE_HOURS, HISTORY, INTERVAL = 60, 32, 4
LABELS = {1: "Regression", 2: "Binary", 3: "MultiClass"}
MODELS = {1: "RF", 2: "GB", 3: "Linear", 4: "SVM", 5: "MLP"}
COLLECTED = [1, 2, 3]                                     # models trained on both datasets and compared in Step 4
PARAMS = {1: {"n_estimators": 40, "min_samples_leaf": 3, "n_jobs": 2}, 2: {}, 3: {},
          4: {"C": 1.0, "epsilon": 0.005}, 5: {"tol": 1e-7, "batch_size": 50}}       # chosen for 1,440 training rows
VALID_POINTS = 293                                        # land points left after "Nevada" is removed

SCRIPTS = {1: "Step1_ExtractData/Extract_DFM_Data.py", 2: "Step2_PrepareData/Prepare_TrainTest_Data.py",
           3: "Step3_TrainModel/TrainModel.py", 4: "Step4_EvalModels/EvaluateTrainedModels.py"}


# --- configurations ---

def stamp(t):
    return f"{t:%Y-%m-%d_%H}"


def sample(path):
    return json.loads((CODE / path).read_text())


def config(kind, number):
    base = {"Extract": "json_extract_data", "Prep": "json_prep_data_label", "Train": "json_train_model"}
    return CONFIGS / kind / f"{base.get(kind, f'json_{kind.lower()}')}_{number:03d}.json"


def save(kind, number, content):
    config(kind, number).parent.mkdir(parents=True, exist_ok=True)
    config(kind, number).write_text(json.dumps(content, indent=1))


def extract_config(number, points, files, raw=RAW):
    c = sample("Step1_ExtractData/json_extract_data.json")
    c["paths"] = {"data_files_location": str(raw), "extracted_data_base_loc": str(OUTPUT / "01_extracted")}
    c["data_set_defn"] = {
        "data_set_count": number, "max_history_to_consider": HISTORY, "history_interval": INTERVAL,
        "percent_files_to_use": 100 * REFERENCE_HOURS / (files - HISTORY),
        "percent_grid_points_to_use": 100 * points / VALID_POINTS}
    c["nevada_data"] = synthetic.NEVADA
    c["data_in_a_file"]["data_file_to_read"] = f"wrf_{stamp(synthetic.FIRE_HOUR)}.nc"
    c["fire_time_stamps"] = {"Synthetic": {"Ref": stamp(synthetic.FIRE_HOUR), "Start": "2018-11-06_00",
                                           "End": "2018-11-11_00"}}
    return c


def train_config(number, name, params):
    c = sample(f"Step3_TrainModel/json_train_model_{name}.json")
    c["paths"]["trained_model_base_loc"] = str(OUTPUT / "03_models")
    c["models"]["model_count"] = number
    c["models"]["params"] = {**(c["models"]["params"] if name == "MLP" else {}), **params}
    c["features_labels"]["qois_for_training"] = VARIABLES
    c["evaluation"].update(fig_size_x=4, fig_size_y=4, font_size=8)
    return c


def eval_config(number, text):
    return {
        "paths": {"eval_model_base_loc": str(OUTPUT / "04_evaluation"), "sim_dir": str(CONFIGS),
                  "json_extract_base": "Extract/json_extract_data", "json_prep_base": "Prep/json_prep_data_label",
                  "json_train_base": "Train/json_train_model"},
        "collection_options": {
            "json_extract_counts": list(DATASETS),
            "json_prep_train_maps": [{"json_label": [1], "json_train": COLLECTED, "set_info": ["Synthetic"],
                                      "subset_info": [MODELS[m] for m in COLLECTED]}],
            "FM_label_type": "Regression", "metric_names": ["r2_score", "rmse"], "metric_on_sets": ["train", "test"]},
        "evaluation": {"count": number, "identifier_text": text}}


def write_configs(files):
    for number, points in DATASETS.items():
        save("Extract", number, extract_config(number, points, files))
    for number, label_type in LABELS.items():
        c = sample("Step2_PrepareData/json_prep_data_label.json")
        c["paths"]["prepared_data_base_loc"] = str(OUTPUT / "02_prepared")
        c["label_defn"]["label_count"] = number
        c["FM_labels"].update(label_type=label_type, FM_binary_threshold=0.1)
        save("Prep", number, c)
    for number, params in PARAMS.items():
        save("Train", number, train_config(number, MODELS[number], params))
    save("Eval", 1, eval_config(1, "synthetic"))


# --- running the steps ---

def write_raw(world, times):
    """Writing takes 15 s, so the files are kept until synthetic_data.py or the list of hours changes."""
    made_by = OUTPUT / "synthetic_raw_made_by.txt"        # not in the folder itself, where Step 1 expects only years
    source = hashlib.sha256((HERE / "synthetic_data.py").read_bytes() + repr(times).encode()).hexdigest()
    if not (RAW.exists() and made_by.exists() and made_by.read_text() == source):
        shutil.rmtree(RAW, ignore_errors=True)
        synthetic.write_hours(RAW, world, times)
        made_by.write_text(source)


def standard_jobs():
    """Every job as name: (jobs it waits for, step, its configurations)."""
    jobs = {f"step1_{d}": ([], 1, [config("Extract", d)]) for d in DATASETS}
    for d, label in ((901, 1), (901, 2), (901, 3), (902, 1)):
        jobs[f"step2_{d}_{label}"] = [f"step1_{d}"], 2, [config("Extract", d), config("Prep", label)]
    for d, label, m in [(901, 1, m) for m in PARAMS] + [(902, 1, m) for m in COLLECTED] + [(901, 2, 1), (901, 3, 1)]:
        jobs[f"step3_{d}_{label}_{m}"] = (
            [f"step2_{d}_{label}"], 3, [config("Extract", d), config("Prep", label), config("Train", m)])
    jobs["step4"] = [f"step3_{d}_1_{m}" for d in DATASETS for m in COLLECTED], 4, [config("Eval", 1)]
    return jobs


def run(name, arguments, **environment):
    """Run a script in its own process. Returns (exit code, log text). The log is kept in logs/."""
    home = OUTPUT / "home"                                # so that nothing is written to the real home folder
    for folder in (LOGS, home):
        folder.mkdir(parents=True, exist_ok=True)
    environment = {**os.environ, "HOME": str(home), "MPLBACKEND": "Agg", "MPLCONFIGDIR": str(home / "matplotlib"),
                   "OMP_NUM_THREADS": "2", **environment}
    command = [sys.executable, *map(str, arguments)]
    started = time.time()
    result = subprocess.run(command, env=environment, cwd=OUTPUT, text=True, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    log = f"$ {' '.join(command)}\n{result.stdout}\nexit code {result.returncode}, {time.time() - started:.1f} s\n"
    (LOGS / f"{name}.txt").write_text(log)
    return result.returncode, log


def run_step(name, step, configs):
    return run(name, [HERE / "run_step.py", SCRIPTS[step], *configs])


def run_jobs(jobs, run_job=run_step, may_fail=()):
    """Run each job as soon as those it waits for are done. Returns the exit codes."""
    jobs, codes, running, failed = dict(jobs), {}, {}, None
    with ThreadPoolExecutor(WORKERS) as pool:
        while jobs or running:
            for name in [n for n, job in jobs.items() if set(job[0]) <= set(codes)]:
                running[pool.submit(run_job, name, *jobs.pop(name)[1:])] = name
            for job in wait(running, return_when=FIRST_COMPLETED).done:
                name, (code, log) = running.pop(job), job.result()
                codes[name] = code
                if code and name not in may_fail:
                    jobs.clear()
                    failed = failed or (name, log)
    if failed:
        raise RuntimeError(f"{failed[0]} stopped with an error:\n" + "\n".join(failed[1].splitlines()[-25:]))
    return codes


# --- loading the results ---

def extracted(number):
    name = f"data_train_test_extracted_{number:03d}"
    return (pd.read_pickle(OUTPUT / "01_extracted" / name / f"{name}_df.pkl"),
            pd.read_csv(OUTPUT / "01_extracted" / name / f"{name}_tab_data.csv").iloc[0])


def prepared(number, label):
    name = f"dataset_{number:03d}_label_{label:03d}_{LABELS[label]}"
    with open(OUTPUT / "02_prepared" / name / f"{name}.pkl", "rb") as f:
        return pickle.load(f)


def trained(number, label, model):
    """A function that loads one of Step 3's files, and the scores."""
    name = f"dataset_{number:03d}_label_{label:03d}_{LABELS[label]}_model_{model:03d}_{MODELS[model]}"
    folder = OUTPUT / "03_models" / name

    def load(part):
        with open(folder / f"{name}_{part}.pkl", "rb") as f:
            return pickle.load(f)
    return load, pd.read_csv(folder / f"{name}_eval.csv")


def score(number, model):
    """R2 on the test rows, worked out here from the saved model. It must also be the score Step 3 wrote down."""
    load, scores = trained(number, 1, model)
    truth = load("labels_test").ravel().astype(float)
    predicted = load("model").predict(load("features_test"))
    r2 = 1 - ((truth - predicted) ** 2).sum() / ((truth - truth.mean()) ** 2).sum()
    if not abs(scores["r2_score_test"][0] - r2) < 1e-3:
        raise ValueError("the saved score is not the score of the saved model")
    return r2


def true_history(table, world, times, name):
    """What Step 1's table should hold: the value exactly 32, 28, ... 4 hours before each row's own hour."""
    hours = np.array([synthetic.hour_index(times[k]) for k in table["FM_time_ind"]])
    values = np.hypot(world["U10"], world["V10"]) if name == "UMag10" else world[name]
    return hours, np.stack([values[hours - lag, table["j_ind"], table["i_ind"]]
                            for lag in range(HISTORY, 0, -INTERVAL)], axis=1)
