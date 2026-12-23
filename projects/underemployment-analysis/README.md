# Graduate Underemployment Analysis

Team ECON 570 project by Ruilin Hu, Waifan Zeng, Vincent Phan, Nick Miravete, and Antonio Xulian Garcia Ramos. The final report describes 1,238 eligible NLSY97 bachelor's-degree respondents. Individual task ownership is not separately documented here.

## Research Question

Do parental schooling and household wealth improve prediction of an occupational underemployment score beyond major, grades, measured ability, and demographic controls?

The analysis uses a continuous score based on supplied occupational education requirements, nested OLS models, repeated cross-validation, and binary-threshold logistic sensitivity checks. In the examined specifications, adding family-background measures did not improve average held-out RMSE. This is not a causal finding and does not establish an absence of family-background effects.

## Files and Provenance

- `analysis.Rmd` now matches the exact R Markdown bytes inside the user-confirmed `final.zip`, including the added HC3 robust-inference analyses. `submission-manifest.json` records archive and file hashes.
- The website's comparison table is transcribed from final-report Table 8; its four figures are extracted directly from the submitted PDF. Models were not rerun for publication.
- [Read the final report public copy](https://ruilin-hu-portfolio.vercel.app/reports/underemployment-final-public.pdf) or [download the source/report-only bundle](https://ruilin-hu-portfolio.vercel.app/downloads/underemployment-final-public.zip). All 33 pages and research results are preserved; respondent IDs are replaced with case labels and PDF metadata is cleared.
- The three retained aggregate CSVs predate this final archive. They agree with the main report's rounded OLS/CV table, but are not represented as files extracted from the final submission.
- Raw workbooks, individual respondent IDs, row-level predictions, imputed records, and intermediate microdata are excluded.

Reproduction requires authorized source workbooks under `data/analysis` and `data/resources`, plus the degree-extension inputs referenced in the final source. With R, rmarkdown, readxl, sandwich, knitr and rendering dependencies installed, run `rmarkdown::render('analysis.Rmd')` from this directory after supplying those inputs. This checkout alone cannot reproduce the study without them. The original final ZIP and its rendered HTML contain row-level survey records and are intentionally not published.

Sample selection, missingness, score construction, and measurement timing limit generalization. Do not use this exploratory work as an individual hiring or eligibility tool.
