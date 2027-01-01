"""Steps 1 to 4, run on the synthetic data."""
import json

import numpy as np
import pandas as pd
import pytest
import synthetic_data as synthetic
from pipeline import (COLLECTED, DATASETS, HISTORY, INTERVAL, MODELS, OUTPUT, REFERENCE_HOURS, extracted, prepared,
                      score, trained, true_history)

LAGS = list(range(HISTORY, 0, -INTERVAL))                 # 32, 28, ... 4 hours before the prediction


# --- Step 1 ---

@pytest.mark.parametrize("number", DATASETS)
def test_step1_size_and_names(results, number):
    table, summary = extracted(number)
    points = summary["num_sampled_grid_points"]
    assert abs(points - DATASETS[number]) <= 1 and len(table) == REFERENCE_HOURS * points
    assert {f"{v}[-{lag}hr]" for v in ("UMag10", "T2", "RH", "PRECIP", "SWDOWN") for lag in LAGS} <= set(table)
    assert summary["num_hist"] == len(LAGS) and summary["cols_feature_mat"] == 5 * len(LAGS)


def test_step1_takes_land_points_only(results, world):
    table, _ = extracted(901)
    assert (world["HGT"][0][table["j_ind"], table["i_ind"]] > 0).all()
    assert not ((table["j_ind"] > 14) & (table["i_ind"] > 15)).any(), "points from the removed corner (Nevada)"


def test_step1_fuel_moisture_is_from_the_right_hour_and_place(results, world):
    table, _ = extracted(901)
    hours = [synthetic.hour_index(results.times[k]) for k in table["FM_time_ind"]]
    for column, fuel in (("FM_10hr", 1), ("FM_100hr", 2)):
        np.testing.assert_allclose(table[column], world["FMC_GC"][hours, table["j_ind"], table["i_ind"], fuel], atol=2e-4)


@pytest.mark.parametrize("name", ["UMag10", "T2", "RH", "PRECIP", "SWDOWN"])
def test_step1_history_is_from_the_right_hours(results, world, name):
    table, _ = extracted(901)
    _, truth = true_history(table, world, results.times, name)
    got = table[[f"{name}[-{lag}hr]" for lag in LAGS]].to_numpy(float)
    np.testing.assert_allclose(got, truth, rtol=1e-3, atol=1e-3)         # 16-bit numbers


# --- Step 2 ---

def test_step2_keeps_fuel_moisture_within_limits(results):
    fuel = prepared(901, 1)["labels"]["FM_10hr"]
    assert fuel.between(0.00001, 0.3).all() and len(fuel) == len(extracted(901)[0])


def test_step2_inputs(results):
    columns = list(prepared(901, 1)["features"])
    assert len(columns) == 1 + 6 * len(LAGS) and columns[0] == "HGT"                 # height, 5 variables and VPD


def test_step2_classes(results):
    fuel = prepared(901, 2)["labels"]
    np.testing.assert_array_equal(fuel["FM_10hr_bin"], np.where(fuel["FM_10hr"] > 0.1, 0, 1))
    assert 20 < fuel["FM_10hr_bin"].sum() < len(fuel) / 2              # the data has some dry rows, but not too many
    classes = prepared(901, 3)["labels"]
    levels = np.array([0.0, 0.03, 0.06, 0.09, 0.12, 0.15, 0.19, 0.23, 0.27, 0.35, 1.0], np.float16)   # as Step 2 compares
    np.testing.assert_array_equal(classes["FM_10hr_MC"], np.searchsorted(levels, classes["FM_10hr"]) - 1)


# --- Step 3 ---

# The synthetic fuel follows a law, so every model must find most of it. The limits are below what each one reaches.
@pytest.mark.parametrize("model, at_least", [(1, 0.9), (2, 0.9), (3, 0.9), (4, 0.9), (5, 0.8)],
                         ids=["RF", "GB", "Linear", "SVM", "MLP"])
def test_step3_models_learn_the_law(results, model, at_least):
    assert score(901, model) > at_least


def test_step3_split(results):
    load, _ = trained(901, 1, 1)
    train, test = load("features_train"), load("features_test")
    assert len(train) + len(test) == len(prepared(901, 1)["labels"])
    assert abs(len(test) / (len(train) + len(test)) - 0.2) < 0.001
    assert train.shape[1] == 1 + 5 * len(LAGS)


@pytest.mark.parametrize("label", [2, 3], ids=["Binary", "MultiClass"])
def test_step3_classes(results, label):
    load, _ = trained(901, label, 1)
    truth = load("labels_test").ravel()
    right = (load("model").predict(load("features_test")) == truth).mean()
    most_common = np.unique(truth, return_counts=True)[1].max() / len(truth)
    assert right > most_common + (1 - most_common) / 3, "hardly better than always guessing the most common class"


# --- Step 4 ---

def test_step4_tables_match_step3(results):
    folder = OUTPUT / "04_evaluation" / "eval_001_synthetic"
    for metric in ("r2_score", "rmse"):
        for rows in ("train", "test"):
            table = pd.read_csv(folder / f"eval_001_synthetic_metrics_{metric}_{rows}.csv")
            assert list(table) == [f"Synthetic, {MODELS[m]}" for m in COLLECTED]
            expected = [[trained(d, 1, m)[1][f"{metric}_{rows}"][0] for m in COLLECTED] for d in DATASETS]
            np.testing.assert_allclose(table, expected, atol=1e-4)
            heatmap = json.loads((folder / f"eval_001_synthetic_heatmap_{metric}_{rows}.json").read_text())
            assert heatmap["layout"]["yaxis"]["title"]["text"] == "Data Set Name"
            assert (folder / f"eval_001_synthetic_barplot_{metric}_{rows}.png").stat().st_size > 1000


def test_step4_describes_its_datasets(results):
    table = pd.read_csv(OUTPUT / "04_evaluation" / "eval_001_synthetic" / "eval_001_synthetic_data_defn.csv")
    assert list(table["data_name"]) == list(DATASETS)
    assert list(table["rows_feature"]) == [len(extracted(d)[0]) for d in DATASETS]
