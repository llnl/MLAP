"""Step 4 on the archived Step 3 results must give the archived Step 4 tables again.

Needs the results archive (Wildfire_Results on Google Drive, linked in the main README) in ForClaude/, or wherever
MLAP_ARCHIVE points. Skipped without it. Only reads the archive.
"""
import json
import os
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from pipeline import HERE

import TrainModel_Helper as step3

ARCHIVE = Path(os.environ.get("MLAP_ARCHIVE", HERE.parent / "ForClaude/Wildfire_Results")) / "Output"
pytestmark = pytest.mark.skipif(not ARCHIVE.is_dir(), reason="the results archive is not on this computer")
COLUMNS = {0: 8, 1: 4, 2: 1, 3: 1, 4: 2, 5: 8, 6: 8, 7: 8, 8: 8, 9: 8, 10: 8, 11: 4, 12: 6, 13: 4, 14: 4, 15: 5, 16: 3, 17: 2}


@pytest.fixture(scope="module")
def runs():
    found = defaultdict(dict)                             # (label, model): {dataset: its scores}
    for f in (ARCHIVE / "Step3_Train").rglob("*_eval.csv"):
        m = re.fullmatch(r"dataset_(\d+)_label_(\d+)_Regression_model_(\d+)_RF_eval", f.stem)
        if m and f.stat().st_size:
            found[int(m[2]), int(m[3])][int(m[1])] = pd.read_csv(f).iloc[0].to_dict()
    return found


@pytest.mark.parametrize("number", COLUMNS)
def test_step4_gives_the_archived_tables(number, runs, tmp_path):
    folder = next((ARCHIVE / "Step4_Eval").glob(f"eval_{number:03d}_*"))
    datasets = list(pd.read_csv(folder / f"{folder.name}_data_defn.csv")["data_name"])
    tables = {re.search(r"_metrics_(.+)_(train|test|test_p90|test_p95)$", f.stem).groups(): pd.read_csv(f)
              for f in sorted(folder.glob("*_metrics_*.csv"))}
    first = next(iter(tables.values()))
    assert first.shape == (len(datasets), COLUMNS[number])

    # The collection's own JSON is not in the archive, so find which label and model each column came from
    wanted = [(d, f"{metric}_{rows}", table.to_numpy()[k]) for (metric, rows), table in tables.items()
              for k, d in enumerate(datasets)]

    def matches(run, column):
        return sum(abs(runs[run].get(d, {}).get(score, np.inf) - values[column]) < 1.01e-4 for d, score, values in wanted)
    pairs = [max(runs, key=lambda run: matches(run, column)) for column in range(first.shape[1])]

    flat = tmp_path / "models"                            # Step 4 expects the layout of Step 3's output
    for label, model in set(pairs):
        (tmp_path / f"train_{model:03d}.json").write_text(json.dumps(
            {"paths": {"trained_model_base_loc": str(flat)}, "models": {"model_name": "RF"}}))
        for d in datasets:
            name = f"dataset_{d:03d}_label_{label:03d}_Regression_model_{model:03d}_RF"
            (flat / name).mkdir(parents=True, exist_ok=True)
            pd.DataFrame([runs[label, model][d]]).to_csv(flat / name / f"{name}_eval.csv", index=False)
    for (metric, rows), archived in tables.items():
        again = step3.gather_metrics_for_all_label_train_pairs(
            pairs, list(first), str(tmp_path / "train"), datasets, "Regression", metric, rows, str(tmp_path), "again")
        np.testing.assert_allclose(again, archived, atol=1.01e-4)
