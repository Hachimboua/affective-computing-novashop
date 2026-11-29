# Evaluation summary: dev split

Raters: 1. Messages with ratings in this split: 58.

## Engine vs human ratings

| Variant | V Pearson [95% CI] | V MAE | A Pearson | A MAE | D Pearson | Label acc | Label macro-F1 | Action acc | Action macro-F1 | Action cost |
|---|---|---|---|---|---|---|---|---|---|---|
| kit starter engine (baseline) | 0.293 [-0.051, 0.556] | 0.579 | 0.415 | 0.423 | n/a | 0.293 | 0.133 | 0.362 | 0.089 | 0.897 |
| full engine | 0.779 [0.623, 0.884] | 0.346 | 0.200 | 0.469 | 0.347 | 0.466 | 0.418 | 0.517 | 0.441 | 0.638 |
| full engine without negation | 0.687 [0.485, 0.842] | 0.382 | 0.197 | 0.472 | 0.347 | 0.448 | 0.394 | 0.517 | 0.439 | 0.638 |
| full engine without sarcasm detection | 0.829 [0.745, 0.897] | 0.342 | 0.200 | 0.469 | 0.347 | 0.448 | 0.407 | 0.569 | 0.495 | 0.569 |
| full engine without state smoothing | 0.779 [0.623, 0.884] | 0.346 | 0.200 | 0.469 | 0.347 | 0.466 | 0.418 | 0.448 | 0.408 | 0.690 |

## Agreement between raters

- agreement needs at least two raters

## Confidence calibration (full engine, valence error)

| Confidence | n | Mean abs error |
|---|---|---|
| 0.00-0.25 | 6 | 0.087 |
| 0.25-0.50 | 28 | 0.341 |
| 0.50-0.75 | 22 | 0.448 |
| 0.75-1.00 | 2 | 0.081 |

Spearman(confidence, error): 0.262 (negative is good: more confidence, less error).

Latency (full engine): median 0.331 ms, max 6.871 ms.

Largest errors: see `dev_errors.csv` (fill the `my_category` column yourself).
