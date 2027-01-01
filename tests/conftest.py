"""Runs Steps 1 to 4 on the synthetic data once, then lets every test look at the results."""
import os
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pipeline as p  # noqa: E402
import synthetic_data as synthetic  # noqa: E402

pytest_plugins = ["reporting"]

# For tests that call the pipeline's functions directly. Nothing is written to the real home folder.
(p.OUTPUT / "home").mkdir(parents=True, exist_ok=True)
os.environ.update(HOME=str(p.OUTPUT / "home"), MPLBACKEND="Agg")
sys.dont_write_bytecode = True
sys.path += [str(p.CODE / d) for d in ("Step1_ExtractData", "Step2_PrepareData", "Step3_TrainModel", "Step5_Analyze")]


def pytest_addoption(parser):
    parser.addoption("--reuse", action="store_true",
                     help="test the results already in output/ instead of running the steps again")


@pytest.fixture(scope="session")
def world():
    return synthetic.make_world()


@pytest.fixture(scope="session")
def results(request, world):
    times = synthetic.all_times()
    if not request.config.getoption("--reuse"):
        for name in ("configs", "logs", "01_extracted", "02_prepared", "03_models", "04_evaluation"):
            shutil.rmtree(p.OUTPUT / name, ignore_errors=True)
        p.write_raw(world, times)
        p.write_configs(len(times))
        p.run_jobs(p.standard_jobs())
    return SimpleNamespace(times=times)
