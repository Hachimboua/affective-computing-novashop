# Evaluation summary: test split

Raters: 1. Messages with ratings in this split: 30.

## Engine vs human ratings

| Variant | V Pearson [95% CI] | V MAE | A Pearson | A MAE | D Pearson | Label acc | Label macro-F1 | Action acc | Action macro-F1 | Action cost |
|---|---|---|---|---|---|---|---|---|---|---|
| kit starter engine (baseline) | 0.527 [0.285, 0.752] | 0.497 | n/a | 0.383 | n/a | 0.400 | 0.182 | 0.167 | 0.048 | 1.100 |
| full engine | 0.635 [0.413, 0.796] | 0.396 | 0.453 | 0.348 | 0.298 | 0.367 | 0.390 | 0.467 | 0.504 | 0.700 |
| full engine without negation | 0.496 [0.204, 0.721] | 0.460 | 0.448 | 0.349 | 0.298 | 0.367 | 0.340 | 0.467 | 0.511 | 0.667 |
| full engine without sarcasm detection | 0.622 [0.399, 0.789] | 0.416 | 0.453 | 0.348 | 0.298 | 0.400 | 0.410 | 0.400 | 0.469 | 0.767 |
| full engine without state smoothing | 0.635 [0.413, 0.796] | 0.396 | 0.453 | 0.348 | 0.298 | 0.367 | 0.390 | 0.400 | 0.472 | 0.767 |

## Agreement between raters

- agreement needs at least two raters

## Confidence calibration (full engine, valence error)

| Confidence | n | Mean abs error |
|---|---|---|
| 0.00-0.25 | 6 | 0.378 |
| 0.25-0.50 | 16 | 0.330 |
| 0.50-0.75 | 7 | 0.563 |
| 0.75-1.00 | 1 | 0.384 |

Spearman(confidence, error): 0.209 (negative is good: more confidence, less error).

Latency (full engine): median 0.312 ms, max 6.550 ms.

Largest errors: see `test_errors.csv` (fill the `my_category` column yourself).
