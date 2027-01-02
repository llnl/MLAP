# Data Sampling

The raw dataset spans 21 years of hourly data on a 2 km grid — far more than can
be trained on directly. [Step 1](../user-guide/step1-extract.md) subsamples it in
time and space. How much of each is needed?

Each row of an extracted dataset is one **(reference time, grid point)** pair, so
total rows is the product of the two sample counts. The two axes turn out to
behave quite differently.

## Effect of spatial data size

*Source: `eval_003_spatial_data_effect`*

Four datasets were extracted with the number of sampled reference times held at
2,000 and the number of grid points per time varied from 1,000 to 4,000.
Everything else — 32 h maximum history, 4 h history interval, the same five
quantities of interest — was identical.

| Dataset | Reference times | Grid points | Rows | R² (test p95) | R² (test) |
|---|---|---|---|---|---|
| 39 | 2,000 | 1,000 | 2,000,000 | 0.8549 | 0.7752 |
| 40 | 2,000 | 2,000 | 4,000,000 | 0.8772 | 0.8036 |
| 41 | 2,000 | 3,000 | 6,000,000 | 0.8906 | 0.8216 |
| 42 | 2,000 | 4,000 | 8,000,000 | 0.9005 | 0.8350 |

Accuracy **increases monotonically** with spatial sample size, and the gain is
substantial — 0.8549 to 0.9005 in R², about 4.6 percentage points for four times
the grid points. The gain is decelerating but has not flattened by 4,000 points,
suggesting further sampling would still help.

![Effect of spatial data size](../assets/fig-sci-spatial-data-size.png)

/// caption
Correlation between ground truth and predicted FM for datasets varying in spatial
sample size.
///

More grid points means more of the landscape's topographic variety — mountains,
valleys, coastline — is represented, which is what the model needs to generalize
across the domain.

## Effect of temporal data size

*Source: `eval_002_temporal_data_effect`*

Four datasets were extracted with grid points held at 3,000 and reference times
varied from 2,000 to roughly 5,000.

| Dataset | Reference times | Grid points | Rows | R² (test p95) | R² (test) | RMSE (test) |
|---|---|---|---|---|---|---|
| 41 | 2,000 | 3,000 | 6,000,000 | 0.8906 | 0.8216 | 0.0288 |
| 45 | 3,000 | 3,000 | 9,000,000 | 0.8839 | 0.8131 | 0.0294 |
| 49 | 3,999 | 3,000 | 11,997,000 | 0.8791 | 0.8064 | 0.0296 |
| 53 | 4,999 | 3,000 | 14,997,000 | 0.8744 | 0.8001 | 0.0301 |

Accuracy **decreases monotonically** as more reference times are added, even
though total row count rises from 6 to 15 million.

!!! warning "This contradicts the intuitive expectation"
    More training data is normally assumed to improve accuracy, and it is easy
    to state that without checking. The archive shows the opposite here,
    consistently across every metric: R² falls on train (0.9748 → 0.9718), test
    (0.8216 → 0.8001) and test p95 (0.8906 → 0.8744), while RMSE rises
    (0.0288 → 0.0301).

    Any write-up of this study should carry the direction shown by the data, not
    the expected one.

![Effect of temporal data size](../assets/fig-sci-temporal-data-size.png)

/// caption
Correlation between ground truth and predicted FM for datasets varying in
temporal sample size.
///

### Why the two axes differ

The contrast is the interesting part: adding rows *spatially* helps, adding them
*temporally* hurts.

A plausible reading is that the two kinds of sample are not equivalent. Grid
points drawn at a fixed set of times are spatially correlated — neighbouring
points share weather, and adding them fills in the landscape without making the
prediction problem harder. Additional reference times, by contrast, introduce
genuinely new weather regimes, seasons, and interannual conditions. That enriches
the training set but also makes the *test* set more diverse and harder, and R² is
measured against that harder target.

If so, the falling R² reflects a more demanding evaluation rather than a worse
model — but that interpretation is not established by these runs alone. A direct
test would hold the test set fixed while varying only the training sample.

### A test on unseen periods

[Step 3](../user-guide/step3-train.md) scores a model on a random part of its own
dataset. Almost every hour in the test set therefore also has rows in the training
set. Such a score shows how well a model fills in grid points for hours it has
seen, not how well it predicts a new date.

A small test run in December 2026 separates the two. It used public data: the fuel
moisture reanalysis of
[Farguell et al. (2024)](https://www.mdpi.com/2571-6255/7/10/358), with weather
from NOAA's HRRR model. A Random Forest of 30 trees was trained on 296 hours with
about 250 grid points each, and on parts of that dataset. Every variant was scored
on the same rows in two ways: on a random 20%, as in the studies above, and on
periods of about ten months kept out of training.

| Training data | Rows | R², random split | R², unseen periods |
|---|---|---|---|
| All hours, 250 points each | 72,000 | 0.847 | **0.782** |
| Half the hours, 250 points | 36,000 | 0.855 | 0.773 |
| A quarter of the hours, 250 points | 18,000 | **0.865** | 0.758 |
| All hours, 125 points | 36,000 | 0.833 | 0.779 |
| All hours, 62 points | 18,000 | 0.819 | 0.777 |

The random split repeats the pattern in the archive: adding hours lowers the score
and adding points raises it. On unseen periods, adding hours helps, and by more
than adding points does. Four times the hours raises R² by 0.024, against 0.005 for
four times the points.

!!! warning "Treat the sampling advice as open"
    This test is far smaller than the studies above, which used 2,000 hours or
    more. It covers one dataset and one model, and its weather comes from a
    different source. It shows that the choice of test set can reverse the
    conclusion, not what the full-size answer is. The scripts are not in this
    repository yet.

!!! note "Consistency check"
    Dataset 41 (2,000 times × 3,000 grid points) appears in both studies and
    reports an identical R² of 0.8906 in each, confirming the two collections are
    measuring the same thing.

## What each axis costs

Extraction time and memory for the same seven datasets, from the dataset registry:

| Dataset | Reference times | Grid points | Extraction time | Memory | R² (test p95) |
|---|---|---|---|---|---|
| 39 | 2,000 | 1,000 | 11.1 h | 8.8 GB | 0.8549 |
| 40 | 2,000 | 2,000 | 19.1 h | 16.5 GB | 0.8772 |
| 41 | 2,000 | 3,000 | 26.6 h | 23.5 GB | 0.8906 |
| 42 | 2,000 | 4,000 | 34.1 h | 29.0 GB | 0.9005 |
| 45 | 3,000 | 3,000 | 39.6 h | 35.1 GB | 0.8839 |
| 49 | 3,999 | 3,000 | 52.6 h | 46.9 GB | 0.8791 |
| 53 | 4,999 | 3,000 | 65.3 h | 58.6 GB | 0.8744 |

Starting from dataset 41, adding 1,000 grid points (2 million rows) costs 7.5 hours
and raises R² by 0.0099. Adding 1,000 reference times (3 million rows) costs 13.0
hours and lowers it by 0.0067.
See [Time and memory](../user-guide/step1-extract.md#time-and-memory) for what the
figures measure and how to estimate other datasets.

## Sampling order

[Step 1](../user-guide/step1-extract.md#spatial-sampling) samples times first and
then grid points for each time (`"sample_first": "time"`). The reverse order,
`"space"`, is accepted as a setting but was never written in this repository.

The archived configurations do not record the order, because the option was added
in May 2024, after they were written. No study here compares the two, so the effect
of sampling order has not been measured.

## Practical guidance

- For a model that will predict **new dates**, favour reference times. The studies
  above point to grid points, but they test on hours already seen in training, and
  the [test on unseen periods](#a-test-on-unseen-periods) gave the opposite answer.
  Repeat that test at your own size before committing to a large extraction.
- To fill in **grid points for hours already sampled**, favour grid points. There
  the spatial axis showed clear, continuing returns, and it costs less per row.
- Around **6 million rows** (2,000 times × 3,000 points) reaches R² ≈ 0.89, which
  is close to what the largest datasets studied here achieve.
- Small datasets are not disqualifying. The history studies below use 1 million
  rows and land at R² ≈ 0.87.
