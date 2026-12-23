# Yelp Rating Prediction

Academic project using Python, PySpark RDDs, and XGBoost. Training input contains 455,854 ratings; the supplied local validation set contains 142,044 ratings.

## Implementation

- `competition.py`: rating histories, metadata, smoothed aggregate and preference features, XGBoost regression.
- `competition_blend.py`: blending variant.
- `competition_ablation.py`: feature ablation variant.
- Training history features remove the current row's label. This reduces direct label leakage, but does not establish temporally valid metadata or production generalization.

The scripts are retained source, not retrained or certified in a fresh Spark environment for this publication. Run `python competition.py <input_folder> <test_csv> <output_csv>` in an environment with PySpark, compatible XGBoost, Java, and separately obtained authorized course data. Read each script's entry point for expected auxiliary JSON files. Do not commit the source data or prediction rows.

## Metric Provenance

An earlier independent audit matched existing prediction CSVs to the supplied validation labels by user/business keys:

| Saved output | Rows | RMSE | MAE |
| --- | ---: | ---: | ---: |
| output.csv | 142,044 | 0.9671784830 | 0.7523116959 |
| blend_output.csv | 142,044 | 0.9665315960 | 0.7518737671 |

These scores describe **saved outputs**, not a verified mapping to the current script versions. Comments in scripts may document different experiments. This is not a hidden-test score, leaderboard rank, or measured business impact. Raw CSVs are deliberately not redistributed.

## Contribution

The project is listed on Ruilin Hu's resume. Exact individual/team contribution boundaries and the final submitted code version remain unconfirmed; the portfolio does not claim sole authorship or a personal competition ranking.
