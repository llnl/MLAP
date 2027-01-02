# Multi-layer Perceptron

A study of the eight Multi-layer Perceptron hyperparameters available in MLAP.

!!! info "What this study is for"
    The purpose of this study was to demonstrate that **MLAP can launch and
    interpret large parametric studies across more than one model type** — not
    to select a production model or to establish how well a neural network can
    predict fuel moisture.

    The MLP runs were carried out in limited time to show the framework's
    versatility. The accuracy reported here could be improved substantially with
    better choices of data and model parameters, and the numbers below should not
    be read as a verdict on neural networks for this problem.

## Relationship to the rest of the assessment

**Random Forest is the baseline throughout this assessment.** The trends in the
other studies were established with Random Forest, and the parameters chosen
there carry over into the MLP runs:

| Study | What it established |
|---|---|
| [Data Sampling](data-sampling.md) | How many reference times and grid points a dataset needs |
| [Historical Data](history.md) | \(t_{max\_history}\) = 32 h and \(t_{history}\) = 4 h as the working baseline |
| [Physical Quantities](physical-quantities.md) | Which atmospheric variables to include |
| [Random Forest Parameters](ml-parameters.md) | Which hyperparameters move the result for the baseline model |

The MLP study sits alongside those rather than extending them. It varies one
model's hyperparameters on fixed data, to show that the same automation handles
a second model family without change.

## Datasets used

All eight studies use the same three datasets as the
[Random Forest study](ml-parameters.md), differing only in spatial sample size,
with \(t_{max\_history} = 32\) h and \(t_{history} = 4\) h:

| Dataset | Reference times | Grid points | Rows |
|---|---|---|---|
| 79 | 1,000 | 1,000 | 1,000,000 |
| 80 | 1,000 | 1,500 | 1,500,000 |
| 81 | 1,000 | 2,002 | 2,002,000 |

Reporting three datasets rather than one matters: an effect that does not
reproduce across all three is not a real effect.

## Baseline configuration

The MLP baseline, taken from `json_train_model_MLP.json` in the repository:
`hidden_layer_sizes` `[15, 15]`, `relu`, `adam`, `alpha` 1e-4, constant learning
rate, `learning_rate_init` 0.001, `max_iter` 500, `shuffle` true, `tol` 1e-3.
Each study varies one parameter from that baseline.

## MLP against Random Forest

On identical data, with scikit-learn's defaults for Random Forest and the baseline
above for the MLP:

| Model | R² (test p95), dataset 81 |
|---|---|
| Random Forest, defaults | **0.8960** |
| MLP, baseline configuration | 0.7918 |

That gap of more than 10 percentage points is larger than any MLP hyperparameter
effect measured below, with the single exception of choosing a broken solver.
[Why the MLP underperforms Random Forest](#why-the-mlp-underperforms-random-forest)
examines it. The network underfits, but the reason has not been found.

!!! warning "Reading the plots below"
    The bar charts use an automatically scaled y-axis that does not start at
    zero. Apart from the `solver` plot, all of them span less than 0.03 in R², so
    visually large differences are numerically small. Read the tables for
    magnitude.

!!! note "How much equal runs differ"
    The choice of test rows and the start of each training are random, so equal runs
    do not give equal scores. Three of the runs below are the same training by
    accident, because `adam` does not use the
    [`learning_rate`](#effect-of-learning_rate) setting. They differ by 0.010, 0.005
    and 0.005 in R² on datasets 79, 80 and 81. Treat differences of that size as
    noise.

## Effect of `solver`

*Source: `eval_020_MLP_solver`*

| `solver` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| `adam` | 0.7758 | 0.7853 | 0.7918 |
| `sgd` | 0.6588 | 0.6888 | 0.6924 |
| `lbfgs` | 0.6444 | 0.4946 | 0.3364 |

![Effect of solver choice](../assets/fig-sci-mlp-solver.png)

/// caption
R² on the best 95% of test data for three solvers. `lbfgs` scores lower on the
larger datasets, where the other two score higher.
///

`adam` is decisively best, and the failure of `lbfgs` is the striking result: it
falls from 0.64 to 0.34 as the dataset grows.

This page used to explain that by too few iterations. A small test on public data in
January 2027 points to the stopping rule instead. scikit-learn hands `tol` to `lbfgs`
as the size of the gradient at which it stops. With `tol` at 1e-3 and labels near
0.1, the gradients are that small almost from the start. The test trained the
`[15, 15]` baseline with `lbfgs` on the same data as the
[test on unseen periods](data-sampling.md#a-test-on-unseen-periods):

| `tol` | Training rows | Iterations | R² |
|---|---|---|---|
| 1e-3, as in this study | 23,000 to 116,000, 15 runs | 12 to 30 | 0.48 to 0.71 |
| 1e-6 | 23,000 and 58,000, 3 runs | 377 to 392 | 0.78 to 0.80 |

So a larger `max_iter` would probably not have helped. Equal runs that stop this early
also differ by up to 0.22 in R², so the fall with dataset size may be chance, with one
run for each dataset.

**Use `adam`**, or give `lbfgs` a much smaller `tol`.

## Effect of hidden layer sizes

*Source: `eval_018_MLP_hidden_layers`*

| `hidden_layer_sizes` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| `[10, 10]` | 0.7838 | 0.7816 | 0.7849 |
| `[15, 15]` *(baseline)* | 0.7758 | 0.7853 | 0.7918 |
| `[20, 20]` | 0.7906 | 0.7941 | 0.7942 |
| `[25, 25]` | 0.7947 | 0.7890 | 0.7957 |
| `[10, 10, 10]` | 0.7734 | 0.7814 | 0.7861 |
| `[15, 15, 15]` | 0.7902 | 0.7876 | 0.7905 |
| `[20, 20, 20]` | 0.7907 | 0.7987 | 0.7976 |
| `[25, 25, 25]` | 0.7952 | 0.8022 | **0.8027** |

![Effect of hidden layer sizes](../assets/fig-sci-mlp-hidden-layers.png)

/// caption
R² on the best 95% of test data for eight architectures, two and three layers
deep.
///

Larger networks do better, with `[25, 25, 25]` best on all three datasets. But
the whole range spans only about 0.02 in R², and even the best MLP configuration
(0.8027) remains far below an untuned Random Forest (0.8960).

The trend has not flattened at three layers of 25, so wider or deeper networks
might improve further — though closing a 10-point gap by architecture search
alone looks unlikely.

## Effect of `activation`

*Source: `eval_019_MLP_activation`*

| `activation` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| `relu` *(baseline)* | 0.7758 | 0.7853 | 0.7918 |
| `logistic` | 0.7823 | 0.7842 | 0.7769 |
| `tanh` | 0.7889 | 0.7795 | 0.7911 |

![Effect of activation function](../assets/fig-sci-mlp-activation.png)

/// caption
R² on the best 95% of test data for three activation functions.
///

**No reliable winner.** `tanh` leads on dataset 79, `relu` on 81, and `logistic`
on neither — the ordering changes with the dataset. The spread, 0.006 to 0.015, is
not much larger than that of equal runs, so this choice hardly matters at this
network size.

## Effect of `alpha`

*Source: `eval_021_MLP_alpha`*

| `alpha` (L2 penalty) | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| 5e-5 | 0.7835 | 0.7850 | 0.7901 |
| 1e-4 *(baseline)* | 0.7758 | 0.7853 | 0.7918 |
| 2e-4 | 0.7871 | 0.7849 | 0.7846 |

![Effect of L2 regularization strength](../assets/fig-sci-mlp-alpha.png)

/// caption
R² on the best 95% of test data for three L2 penalty strengths.
///

**No effect.** The ordering reverses between datasets 79 and 81, and the spread is
0.011 or less on each dataset. Regularization strength is not a lever here — which is
unsurprising given the network is not overfitting in the first place (see
[below](#why-the-mlp-underperforms-random-forest)).

## Effect of `learning_rate`

*Source: `eval_022_MLP_lr`*

| `learning_rate` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| `constant` *(baseline)* | 0.7758 | 0.7853 | 0.7918 |
| `invscaling` | 0.7858 | 0.7878 | 0.7879 |
| `adaptive` | 0.7843 | 0.7906 | 0.7873 |

![Effect of learning rate schedule](../assets/fig-sci-mlp-learning-rate.png)

/// caption
R² on the best 95% of test data for three learning-rate schedules.
///

**No effect, because `adam` does not use this setting.** scikit-learn applies
`learning_rate` only with the solver `sgd`. The three runs on each dataset are
therefore the same training with different random choices. They differ by 0.010, 0.005
and 0.005, which shows how much equal runs scatter. To study the schedule itself, it
has to be varied together with `solver` set to `sgd`.

## Effect of `learning_rate_init`

*Source: `eval_023_MLP_lr_init`*

| `learning_rate_init` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| 1e-4 | 0.7772 | 0.7815 | 0.7801 |
| 2e-4 | 0.7819 | 0.7798 | 0.7818 |
| 5e-4 | 0.7870 | 0.7876 | **0.7929** |
| 1e-3 *(baseline)* | 0.7758 | 0.7853 | 0.7918 |

![Effect of initial learning rate](../assets/fig-sci-mlp-lr-init.png)

/// caption
R² on the best 95% of test data for four initial learning rates.
///

**The one parameter with a partly consistent signal.** 5e-4 beats the two smaller
values on all three datasets. The baseline, 1e-3, beats them on datasets 80 and 81
but is the lowest of the four on dataset 79.

That single run was probably an unlucky one. The baseline was in effect trained six
times, counting the runs that differ only in the schedule or in an
[iteration limit](#effect-of-max_iter) that was probably never reached. It averages
0.7834, 0.7885 and 0.7888 on the three datasets. The two smaller values are below these
averages everywhere, by 0.002 to 0.009. So smaller first steps seem slightly worse,
which fits a training that stops early rather than one that overshoots.

## Effect of `max_iter`

*Source: `eval_024_MLP_max_iter`*

| `max_iter` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| 50 | 0.7877 | 0.7893 | 0.7900 |
| 100 | 0.7849 | 0.7887 | 0.7865 |
| 200 | 0.7820 | 0.7891 | 0.7895 |
| 500 *(baseline)* | 0.7758 | 0.7853 | 0.7918 |

![Effect of maximum iterations](../assets/fig-sci-mlp-max-iter.png)

/// caption
R² on the best 95% of test data for four iteration caps. Fifty iterations
performs as well as five hundred.
///

**Completely flat — and this is the most diagnostic result of the eight.**
Raising the iteration budget tenfold changes nothing. Training is therefore not
stopping because it ran out of iterations; it is stopping on the convergence
tolerance long before the cap. See
[below](#why-the-mlp-underperforms-random-forest).

## Effect of `shuffle`

*Source: `eval_025_MLP_shuffle`*

| `shuffle` | Dataset 79 | Dataset 80 | Dataset 81 |
|---|---|---|---|
| `true` *(baseline)* | 0.7758 | 0.7853 | 0.7918 |
| `false` | 0.7868 | 0.7866 | 0.7880 |

![Effect of shuffling training samples](../assets/fig-sci-mlp-shuffle.png)

/// caption
R² on the best 95% of test data with per-epoch shuffling on and off.
///

**No effect.** The difference is 0.011 or less and changes sign between datasets.

## Summary of the eight studies

| # | Parameter | Values tested | Best (dataset 81) | Spread | Consistent across datasets? |
|---|---|---|---|---|---|
| 1 | `solver` | `adam`, `sgd`, `lbfgs` | `adam` — 0.7918 | **0.455** | **Yes — decisive** |
| 2 | `hidden_layer_sizes` | 8 architectures | `[25, 25, 25]` — 0.8027 | 0.018 | **Yes** |
| 3 | `learning_rate_init` | 1e-4 … 1e-3 | 5e-4 — 0.7929 | 0.013 | Partly |
| 4 | `activation` | `relu`, `logistic`, `tanh` | `relu` — 0.7918 | 0.015 | No |
| 5 | `alpha` | 5e-5, 1e-4, 2e-4 | 1e-4 — 0.7918 | 0.007 | No |
| 6 | `learning_rate` | constant, invscaling, adaptive | constant — 0.7918 | 0.005 | No, `adam` does not use it |
| 7 | `max_iter` | 50, 100, 200, 500 | 500 — 0.7918 | 0.005 | No |
| 8 | `shuffle` | `true`, `false` | `true` — 0.7918 | 0.004 | No |

Only two of the eight produced an effect that reproduces across all three
datasets. Both are structural — which optimizer runs, and how much capacity the
network has — rather than fine-tuning. The remaining six vary by less than the
scatter between datasets.

The best MLP found anywhere in these studies is **0.8027**, against **0.8960**
for a Random Forest with no tuning at all on the same data.

## Why the MLP underperforms Random Forest

The natural assumption would be overfitting — a network memorising the training
set and generalising poorly. **The data say the opposite.**

Comparing the baseline MLP against Random Forest on dataset 79:

| | Train R² | Test R² | Gap | Train MSE |
|---|---|---|---|---|
| MLP (baseline) | 0.6832 | 0.6807 | **0.0025** | 0.0014 |
| Random Forest | 0.9713 | 0.7978 | 0.1735 | 0.0001 |

The MLP performs **no better on data it was trained on** than on data it has
never seen. It is not overfitting; it is **underfitting badly** — it never fits
the training set in the first place. Random Forest, by contrast, fits training
data almost perfectly and still generalises better despite a large gap.

This pattern holds across every configuration trained with `adam`. Training R² on
dataset 79 spans just **0.676 to 0.701** over 21 configurations, including the
largest `[25, 25, 25]` network. Larger networks gain about 0.02, and nothing else
that was varied moved the training fit. The other two solvers fit the training
data worse still, at 0.55 and 0.52.

#### Does the stopping rule explain it?

`tol` is set to **1e-3**, and the MLP's final training MSE is **0.0014**.
scikit-learn stops training when the loss fails to improve by more than `tol` for
ten iterations in a row. With a tolerance close to the size of the loss itself,
that happens early. It is why fifty iterations match five hundred.

This page used to give the stopping rule as the likely cause of the underfitting. A
small test on public data in December 2026 suggests that it is not, at this size.
It trained the `[15, 15]` baseline three times on each of several datasets, using
the same data as the
[test on unseen periods](data-sampling.md#a-test-on-unseen-periods):

| Training rows | R² with `tol` at 1e-3 | R² with `tol` at 1e-6 |
|---|---|---|
| 23,000 | 0.48 to 0.68 | 0.82 |
| 58,000 | 0.75 to 0.78 | 0.83 |
| 116,000 | 0.78 to 0.79 | — |
| 58,000, each repeated ten times | 0.82 to 0.83 | — |

With `tol` at 1e-3, training ended after 13 to 17 iterations in every case. One
iteration is a pass over all the training rows, so a larger dataset gets more
training from the same number of iterations. With few rows the rule stops the
network much too early. With 578,000 rows per iteration, as in the last line, it
cost almost nothing, and the studies on this page trained on 800,000 to 1.6 million
rows.

**The stopping rule is therefore probably not the main reason for the gap, and what
is remains open.** The public data differs from the data used here, so this is an
indication and not proof.

!!! warning "These eight studies are provisional"
    Until the cause of the underfitting is known, treat the MLP results on this
    page as provisional, and the comparison with Random Forest as one between
    these two configurations rather than between the two methods.

#### Contributing factors

Two further points are worth noting, though neither is known to explain a gap this
large:

**Tree ensembles suit this problem.** The features are 8 history times × 5
quantities, so they are strongly autocorrelated — consecutive history steps carry
nearly the same information. Trees handle correlated features and sharp
thresholds natively, whereas an MLP must learn those interactions from data.

**Scaling matters for one model and not the other.** Random Forest is
[unaffected by the scaler](ml-parameters.md#effect-of-data-scaling), but an MLP is sensitive to
it. The scaler choice was never varied jointly with MLP hyperparameters, so any
interaction between the two is unmeasured.

## Potential future studies with MLP

The MLP is not yet a fair comparison. In rough order of expected value:

| Study | Rationale |
|---|---|
| **Rerun the baseline with `tol` at 1e-6** | Settles whether the stopping rule matters at this size, for the cost of one parameter change. |
| Use `early_stopping` with `validation_fraction` | Stops on validation score rather than a loss-improvement threshold, removing the dependence on an absolute tolerance calibrated to the label scale. |
| Repeat all eight studies afterwards | Their conclusions depend on whatever is holding the network back, so revisit them once that is known. |
| Extend the architecture search | `[25, 25, 25]` was the best and largest tested, and the trend had not flattened. On the public data, a `[256, 256, 128]` network raised R² from 0.82 to 0.86. |
| Vary `scaler_type` jointly with MLP parameters | Scaling is irrelevant for Random Forest but not for an MLP, and the interaction is currently unmeasured. |
| Revisit `lbfgs` with a smaller `tol` | At 1e-3 it stops after a few dozen iterations. On the public data, 1e-6 raised R² from between 0.48 and 0.71 to between 0.78 and 0.80. |
| Repeat each run several times | Most effects measured here are no larger than the difference between [equal runs](#effect-of-learning_rate). |

Until at least the first of these is done, the honest summary is that **Random
Forest outperforms the MLP as configured**, not that it outperforms MLPs on this
problem.

## MLP summary

| Parameter | Recommendation |
|---|---|
| `solver` | `adam` — the only choice that works as configured |
| `hidden_layer_sizes` | Larger helps; `[25, 25, 25]` was best tested |
| `tol` | **Reduce it for small datasets.** At 1e-3, training on tens of thousands of rows ends much too early. At the size of these studies it probably matters little |
| Everything else | No reliable effect measured, though that may change once the cause of the underfitting is known |

