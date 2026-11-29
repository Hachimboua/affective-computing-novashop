# Evaluation summary: dev split

Raters: 1. Messages with ratings in this split: 58.

## Engine vs human ratings

| Variant | V Pearson [95% CI] | V MAE | A Pearson | A MAE | D Pearson | Label acc | Label macro-F1 | Action acc | Action macro-F1 | Action cost |
|---|---|---|---|---|---|---|---|---|---|---|
| kit starter engine (baseline) | 0.293 [-0.051, 0.556] | 0.579 | 0.415 | 0.423 | n/a | 0.293 | 0.133 | 0.362 | 0.089 | 0.897 |
| full engine | 0.872 [0.800, 0.930] | 0.303 | 0.188 | 0.469 | 0.399 | 0.483 | 0.436 | 0.586 | 0.529 | 0.517 |
| full engine without negation | 0.782 [0.622, 0.901] | 0.338 | 0.185 | 0.472 | 0.399 | 0.466 | 0.413 | 0.586 | 0.529 | 0.517 |
| full engine without sarcasm detection | 0.863 [0.786, 0.926] | 0.314 | 0.188 | 0.469 | 0.399 | 0.466 | 0.423 | 0.621 | 0.563 | 0.466 |
| full engine without state smoothing | 0.872 [0.800, 0.930] | 0.303 | 0.188 | 0.469 | 0.399 | 0.483 | 0.436 | 0.552 | 0.514 | 0.534 |

## Agreement between raters

- agreement needs at least two raters

## Confidence calibration (full engine, valence error)

| Confidence | n | Mean abs error |
|---|---|---|
| 0.00-0.25 | 6 | 0.087 |
| 0.25-0.50 | 29 | 0.284 |
| 0.50-0.75 | 21 | 0.411 |
| 0.75-1.00 | 2 | 0.081 |

Spearman(confidence, error): 0.250 (negative is good: more confidence, less error).

Latency (full engine): median 0.332 ms, max 6.875 ms.

Largest errors: see `dev_errors.csv` (fill the `my_category` column yourself).
