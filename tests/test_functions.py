"""Single functions, called directly with small inputs whose answer is known."""
import json
import subprocess
import sys

import numpy as np
import pandas as pd
import pytest
import synthetic_data as synthetic
from pipeline import CODE

import Analyze_Helper as step5
import Extract_DFM_Data_Helper as step1
import Prepare_TrainTest_Data_Helper as step2
import TrainModel_Helper as step3

CELSIUS = np.array([0, 10, 20, 30, 40])
SATURATION = np.array([6.11, 12.28, 23.39, 42.47, 73.85])   # hPa, from steam tables


def saturation_pressure(celsius):
    """Wagner and Pruss (2002), the equation behind modern steam tables, in hPa."""
    t, critical = celsius + 273.15, 647.096
    x = 1 - t / critical
    terms = [(-7.85951783, 1), (1.84408259, 1.5), (-11.7866497, 3), (22.6807411, 3.5), (-15.9618719, 4), (1.80122502, 7.5)]
    return 220640 * np.exp(critical / t * sum(a * x ** power for a, power in terms))


def vpd(celsius, humidity):
    table = pd.DataFrame({"T2[-4hr]": np.array(celsius + 273.15, float), "RH[-4hr]": np.array(humidity, float)})
    return step2.compute_VPD(table, ["T2[-4hr]"], ["RH[-4hr]"])[0]["VPD[-4hr]"].to_numpy(float)


# --- derived variables ---

def test_vpd_matches_published_values():
    np.testing.assert_allclose(saturation_pressure(CELSIUS), SATURATION, rtol=1e-3)      # the two references agree
    for humidity in (0, 40):
        got = vpd(CELSIUS, np.full(5, humidity))
        np.testing.assert_allclose(got, SATURATION * (1 - humidity / 100), rtol=5e-3)
    assert vpd(np.array([25]), np.array([100]))[0] == 0


def test_wind_speed():
    table = pd.DataFrame({"U10[-4hr]": [3.0, 0.0], "V10[-4hr]": [-4.0, 2.0]})
    assert list(step2.compute_wind_mag(table, ["U10[-4hr]"], ["V10[-4hr]"], ["UMag10[-4hr]"])["UMag10[-4hr]"]) == [5, 2]


# --- hours ---

def names(times):
    return [f"wrf_{t:%Y-%m-%d_%H}.nc" for t in times]


def test_history_hours():
    assert step1.get_history_file_indices([40], 32, 4) == [[8, 12, 16, 20, 24, 28, 32, 36]]
    assert step5.get_history_time_stamps("2018-11-08_02", 8, 4) == ["2018-11-07_18", "2018-11-07_22"]


def test_fire_window_is_removed():
    times = synthetic.all_times()
    window = {"Synthetic": {"Ref": "2018-11-08_22", "Start": "2018-11-06_00", "End": "2018-11-11_00"}}
    found = step1.get_fire_time_indices(window, names(times))
    left = step1.remove_data_around_fire(found, names(times))
    assert len(times) - len(left) == 5 * 24 + 1
    assert not any("wrf_2018-11-06_00.nc" <= name <= "wrf_2018-11-11_00.nc" for name in left)


# --- inputs and configuration ---

def test_inputs_are_chosen_by_variable():
    columns = ["HGT", "UMag10[-8hr]", "T2[-8hr]", "UMag10[-4hr]", "T2[-4hr]"]
    assert step3.define_features_to_use(columns, ["T2", "HGT"]) == ["T2[-8hr]", "T2[-4hr]", "HGT"]


@pytest.mark.parametrize("call", [
    lambda: step2.define_labels("Regresion", [], [], []),
    lambda: step3.define_scaler("standard"),
    lambda: step1.downsample_data_files(["a"] * 50, 10, 8, step1.init_random_generator(1), "unifrm"),
    lambda: step5.get_time_region_info(["ERA5"], {"ERA5": []}),
    lambda: step3.get_labels_title_for_plots("Regression", "r2", "test"),
], ids=["label type", "scaler", "sampling", "analysis data", "metric"])
def test_misspelled_settings_are_rejected(call):
    with pytest.raises(ValueError, match="Invalid"):
        call()


def test_submit_script_lists_every_combination(tmp_path):
    c = json.loads((CODE / "SimulationScripts/json_simulate.json").read_text())
    c["execution_options"].update(submit_job=False, run_interactively=False, print_sbatch_command=True)
    (tmp_path / "simulate.json").write_text(json.dumps(c))
    log = subprocess.run([sys.executable, "-B", str(CODE / "SimulationScripts/submit_multiple_runs.py"),
                          str(tmp_path / "simulate.json")], capture_output=True, text=True, check=True).stdout
    commands = [line.split() for line in log.splitlines() if line.strip().startswith("sbatch")]
    runs = {tuple(int(name.split("_")[-1][:3]) for name in command[-3:]) for command in commands}
    assert runs == {(d, label, m) for d in (39, 40, 41) for label in (6, 7) for m in (13, 14)}
    assert len(commands) == 12
