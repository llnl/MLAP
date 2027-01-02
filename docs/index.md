# Machine Learning Automation Pipeline (MLAP)

MLAP is a software framework for predicting wildfire **fuel moisture** (FM) from
historical atmospheric conditions. It provides a computationally cheap
alternative to transport-based methods, making it practical to assess many
scenarios rather than a handful.

Accurate FM prediction matters because fuel moisture governs ignition risk, rate
of spread, and the potential for a fire to intensify — which in turn drives
planning and protection decisions for wildlands, populations, and infrastructure.

Every stage is driven by a JSON input file, so large parametric studies can be
run and interpreted without hand-editing code.

!!! info "Built for wildfire, designed more generally"
    The quantities throughout this documentation are wildfire's, but the
    structure is not specific to it: MLAP relates a target variable to the
    history of driving variables preceding it on a spatiotemporal grid. Other
    atmospheric-science problems of that shape can use the same machinery with
    different variables — see
    [Applicability beyond wildfire](claude-score-card.md#applicability-beyond-wildfire)
    for what transfers unchanged and what would need code.

## The pipeline

![Stages in the machine learning automation pipeline](assets/fig-mlap-stages.png)

/// caption
The stages of MLAP. The upper path trains on *randomized* data; the lower path
applies a trained model to *prescribed* data to produce fuel maps.
///

| Step | Purpose | Guide |
|---|---|---|
| 1 | Extract a subsampled training set from 21 years of raw data | [Extract Data](user-guide/step1-extract.md) |
| 2 | Build features and labels for regression or classification | [Prepare Data](user-guide/step2-prepare.md) |
| 3 | Train ML models and compute metrics | [Train Models](user-guide/step3-train.md) |
| 4 | Compare many models across many datasets | [Evaluate Models](user-guide/step4-evaluate.md) |
| 5 | Predict FM at a chosen time and region | [Analyze and Predict](user-guide/step5-analyze.md) |

New users should start with [Installation](user-guide/installation.md), then work
through the steps in order. The [JSON Reference](user-guide/json-reference.md)
documents every input parameter in one searchable place.

## How the prediction is framed

FM at a reference time \(t_{ref}\) and location \((x, y)\) is related to the
time history of atmospheric quantities preceding it. Two parameters define that
history: `max_history_to_consider` (\(t_{max\_history}\), how far back to look)
and `history_interval` (\(t_{history}\), how often to sample within that window).

![Relating FM to atmospheric history](assets/fig-history-schematic.png)

/// caption
MLAP relates instantaneous FM at \(t_{ref}\) to the history of atmospheric
parameters back to \(t_{max\_history}\), sampled every \(t_{history}\).
///

For example, with \(t_{max\_history} = 48\) hours and \(t_{history} = 4\) hours,
atmospheric data are taken at \(t_{ref}-4, t_{ref}-8, \ldots, t_{ref}-48\).

The work focuses on **10-hour dead fuel moisture**, which is the most widely
measured category and correlates well with overall wildfire potential. The 1-hour,
100-hour, and 1000-hour categories can be studied the same way.

## Source data

Training data is an hourly FM and atmospheric reanalysis product covering most
of California and parts of Nevada at **2 km spatial and 1 hour temporal
resolution, spanning 2000–2020 (21 years)**.

It is the output of a fuel moisture data assimilation system combining a coupled
atmosphere–fire model with observations from Remote Automatic Weather Stations
(Farguell et al., 2024).

![Raw data schematic](assets/fig-raw-data-schematic.png)

/// caption
Historical atmospheric data for California, 2000–2020. Each slice is one hour;
the red arrow is time and the color bar shows FM.
///

## What you get out

The end product is a fuel map at a chosen time and region, produced by applying a
trained model to prescribed data.

![Fuel map schematic](assets/fig-fuel-map-schematic.png)

/// caption
A fuel map obtained from a trained ML model at a prescribed time over a
prescribed region.
///

!!! warning "The values on this map are too high"
    It shows what a fuel map looks like and is not an estimate to use.
    [Step 5](user-guide/step5-analyze.md#example-output) explains why.

Predictions are not limited to the training domain. A trained model can be
applied to weather data outside the temporal and spatial range it was trained on
— including forecasts and other climate scenarios — provided the required
atmospheric variables are available and mapped in the extract step.

## Scientific results

The [Science with MLAP](science/overview.md) section documents what the
simulations show: how prediction accuracy responds to data sampling, history
parameters, ML hyperparameters, and the choice of physical quantities.

## Claude Opus score card

!!! success "Independently reviewed — 9.5/10 for automation design"

    MLAP's naming conventions exist to keep large parametric studies
    interpretable long after they are run. An independent review by
    **[Claude Opus 5](https://www.anthropic.com/claude/opus)** tested that
    claim directly: given the source code and the results archive, and no access
    to the machine that produced them, could every number be traced back to the
    configuration that generated it?

    - **~8,600 output files** across 27 evaluation collections — every artifact
      traceable to its dataset, label, and model from filenames alone
    - **Two collections built for different purposes lead to the same run** —
      dataset 41 reports the same R² of 0.8906 in both, because the naming points
      each of them to the same trained model
    - **The output answered a question it was never designed for** — diagnosing
      the MLP shortfall needed metrics no study had been set up to produce, and
      all of them were already there
    - **Fourteen parameter studies** existing only as output, never written up,
      were recovered in full

    The review scores each criterion, states what would close the remaining
    gap, and reads the same evidence for
    [what it says about the author](claude-score-card.md#deciphering-the-authors-architecting-and-research-skills).

    [Read the score card](claude-score-card.md){ .md-button .md-button--primary }

## Project, repository, and authorship

MLAP is developed by **Pankaj K. Jha** at **Lawrence Livermore National
Laboratory (LLNL)**.

| | |
|---|---|
| **Author** | Pankaj K. Jha |
| **Institution** | Lawrence Livermore National Laboratory (LLNL) |
| **Main repository** | <https://github.com/LLNL/MLAP> |
| **Documentation site** | **[Not yet live]** <https://software.llnl.gov/MLAP/> |
| **Development mirror** | **[Live and up-to-date]** <https://pkjha-aero.github.io/Wildfire_ML/> |
| **Release ID** | LLNL-CODE-2001016 |
| **Release title** | Machine Learning Automation Pipeline (MLAP), v 1.0 |
| **DOI** | [10.11578/dc.20250630.1](https://doi.org/10.11578/dc.20250630.1) ([OSTI record](https://www.osti.gov/biblio/code-157408)) |
| **Releases** | [v1.1 and v1.0](https://github.com/LLNL/MLAP/releases) |
| **License** | MIT |
| **Contact** | pankaj.psu@gmail.com (primary), jha3@llnl.gov |

### Citing MLAP

Jha, P. K. (2024). *Machine Learning Automation Pipeline* [Computer software].
<https://doi.org/10.11578/dc.20250630.1>

```bibtex
@misc{jha2024mlap,
  author       = {Jha, Pankaj K.},
  title        = {Machine Learning Automation Pipeline},
  year         = {2024},
  howpublished = {Computer software, LLNL-CODE-2001016},
  doi          = {10.11578/dc.20250630.1},
  url          = {https://www.osti.gov/biblio/code-157408}
}
```

`CITATION.cff` in the repository holds the same details for reference managers.

!!! note "Two documentation URLs"
    **`software.llnl.gov/MLAP`** is the canonical home. LLNL serves its GitHub
    Pages under that domain, so `llnl.github.io/MLAP` redirects there. It is
    **not yet live** — GitHub Pages has still to be enabled on the main
    repository, which needs organisation-level access.

    **`pkjha-aero.github.io/Wildfire_ML`** is the author's development mirror,
    built from the same sources. It is **live and current**, and is where the
    documentation can be read today.

!!! note "Sponsorship"
    This work was performed under the auspices of the U.S. Department of Energy
    by Lawrence Livermore National Laboratory under Contract DE-AC52-07NA27344
    and was supported by the LLNL-LDRD Program under Project No. 22-SI-008.
