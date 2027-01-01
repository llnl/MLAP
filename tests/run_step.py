"""Run one of the pipeline's scripts on the synthetic data without changing the script.

    python run_step.py StepN/script.py config.json ...

Two things around the script are replaced:
- random numbers start from a fixed seed, so that two runs can be compared
- heatmaps are saved as data (.json) in place of images, so the tests need neither orca nor a browser
"""
import runpy
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
code = Path(__file__).resolve().parent.parent / "MachineLearningAutomationPipleline"
script, *configs = sys.argv[1:]
script = code / script
sys.path[:0] = [str(script.parent)]
sys.path += [str(code / d) for d in ("Step1_ExtractData", "Step2_PrepareData", "Step3_TrainModel")]

import plotly.basedatatypes as figures  # noqa: E402

import Extract_DFM_Data_Helper  # noqa: E402

np.random.seed(7)
Extract_DFM_Data_Helper.generate_seed = lambda: 7
figures.BaseFigure.show = lambda *args, **options: None
figures.BaseFigure.write_image = lambda figure, file, **options: figure.write_json(Path(file).with_suffix(".json"))

sys.argv = [str(script), *configs]
runpy.run_path(str(script), run_name="__main__")
