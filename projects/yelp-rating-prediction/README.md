# Yelp Rating Prediction

Academic project using Python, PySpark RDDs, and XGBoost. Training input contains 455,854 ratings; the supplied local validation set contains 142,044 ratings.

## Implementation

- `competition.py`: rating histories, metadata, smoothed aggregate and preference features, XGBoost regression.
- `competition_blend.py`: user-confirmed final submission, originally named `competition_blend 最好版本.py`; a two-model XGBoost blend with an internally selected weight.
- `competition_ablation.py`: feature ablation variant.
- Training history features remove the current row's label. This reduces direct label leakage, but does not establish temporally valid metadata or production generalization.

The scripts are retained source, not retrained or certified in a fresh Spark environment for this publication. Run `python competition.py <input_folder> <test_csv> <output_csv>` in an environment with PySpark, compatible XGBoost, Java, and separately obtained authorized course data. Read each script's entry point for expected auxiliary JSON files. Do not commit the source data or prediction rows.

## Metric Provenance

An earlier independent audit matched existing prediction CSVs to the supplied validation labels by user/business keys:

| Saved output | Rows | RMSE | MAE |
| --- | ---: | ---: | ---: |
| output.csv | 142,044 | 0.9671784830 | 0.7523116959 |
| blend_output.csv | 142,044 | 0.9665315960 | 0.7518737671 |

Ruilin confirmed that the best-version blending script was the final submitted version. Its recorded RMSE and MAE agree with the independently recomputed `blend_output.csv` metrics above. The public `competition_blend.py` preserves that submitted source byte-for-byte; its hash is recorded in `verified-results.json`.

The other saved output is shown for traceability, not as a major improvement claim: the blend's relative RMSE reduction is only about 0.067%. These are supplied local validation results, not hidden-test scores, a leaderboard rank, or measured business impact. No model was retrained for this update. Raw CSVs are deliberately not redistributed.

## Contribution

Ruilin Hu confirmed independent completion of the project and submission of the best-version blending script. The project covers RDD-based preparation, rating-history and metadata features, regression, blending, and validation. No competition ranking or hidden-grading result has been established.
