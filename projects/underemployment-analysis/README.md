# Graduate Underemployment Analysis

Team ECON 570 project by Ruilin Hu, Waifan Zeng, Vincent Phan, Nick Miravete, and Antonio Xulian Garcia Ramos. The final report describes 1,238 eligible NLSY97 bachelor's-degree respondents. Individual task ownership is not separately documented here.

## Research Question

Do parental schooling and household wealth improve prediction of an occupational underemployment score beyond major, grades, measured ability, and demographic controls?

The analysis uses a continuous score based on supplied occupational education requirements, nested OLS models, repeated cross-validation, and binary-threshold logistic sensitivity checks. In the examined specifications, adding family-background measures did not improve average held-out RMSE. This is not a causal finding and does not establish an absence of family-background effects.

## Files and Provenance

- `analysis.Rmd` is a retained analysis-stage source (`Underemployment_Analysis_second.Rmd`), not a claim that it exactly regenerates every final-report figure.
- The three aggregate CSV tables and website chart come from retained final-report results. They are not rerun for publication.
- Raw workbooks, individual respondent IDs, row-level predictions, imputed records, and intermediate microdata are excluded.

Reproduction requires authorized source workbooks under `data/analysis` and `data/resources`, matching the schema referenced by the R Markdown. With R, rmarkdown, readxl, knitr and the necessary rendering dependencies installed, run `rmarkdown::render('analysis.Rmd')` from this directory after supplying those inputs. This checkout alone cannot reproduce the study without them.

Sample selection, missingness, score construction, and measurement timing limit generalization. Do not use this exploratory work as an individual hiring or eligibility tool.
