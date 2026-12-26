import { BarChart3, BrainCircuit, TrendingUp } from "lucide-react";
import type { Project } from "@/types/portfolio";

const source = "https://github.com/ruilinBig4st/ruilin-hu-portfolio/tree/master/projects";

export const academicProjects: Project[] = [
  {
    slug: "yelp-rating-prediction",
    title: "Yelp Rating Prediction",
    eyebrow: "Machine Learning / Recommendation",
    icon: TrendingUp,
    stack: ["Python", "PySpark RDDs", "XGBoost", "Feature Engineering"],
    businessValue: "Independently built a Yelp rating predictor with 455,854 training ratings, achieving RMSE 0.9665 and MAE 0.7519 on 142,044 supplied validation ratings.",
    highlights: [
      "Combined Spark RDD feature preparation with a two-model XGBoost blend to predict user-business ratings.",
      "Used row-excluded training aggregates to reduce direct target leakage in historical features.",
      "Achieved validation RMSE 0.9665 and MAE 0.7519; results were verified from saved predictions matched to supplied rating labels."
    ],
    overview: "An independently completed rating-prediction project combining Spark RDD feature preparation with a two-model XGBoost blend. The submitted version achieved RMSE 0.9665 and MAE 0.7519 on 142,044 supplied validation ratings.",
    role: "Independently completed Spark RDD feature preparation, XGBoost regression, blending experiments, and validation. My final submission uses the two-model blend published here as competition_blend.py.",
    challenge: "Sparse user-business histories require useful fallback features, while aggregate rating features can accidentally include the training label they are supposed to predict.",
    solution: "Used keyed RDD aggregations, smoothed history features, metadata fallbacks, and row-excluded training statistics. Blended two XGBoost regressors, with the blend weight selected on an internal training split. Separate evaluation compares predictions with the supplied validation labels.",
    results: ["Achieved RMSE 0.9665 and MAE 0.7519 on 142,044 supplied validation ratings after training on 455,854 ratings.", "Delivered and submitted the independently developed two-model XGBoost blending version, with Spark RDD-based data preparation.", "Validation metrics were recomputed from saved predictions and agree with the submitted script's recorded results. They are not hidden-test scores or a competition ranking."],
    details: ["Original data, review text, user records, IDs and prediction rows are not redistributed.", "The provided scripts include baseline, blending, and ablation variants; these were not retrained during publication.", "Metadata timing and the supplied validation design limit claims about future production performance.", "This is rating prediction, not a deployed recommendation service or measured business uplift."],
    links: [{ label: "GitHub Source & Notes", href: `${source}/yelp-rating-prediction` }],
    screenshots: []
  },
  {
    slug: "fungi-image-classification",
    title: "Fungal Image Classification",
    eyebrow: "Deep Learning / Model Evaluation",
    icon: BrainCircuit,
    stack: ["Python", "TensorFlow / Keras", "Transfer Learning", "scikit-learn"],
    businessValue: "Compared five pretrained CNN architectures for a five-class image-recognition task, emphasizing class-balanced evaluation and the limits of model-selection evidence.",
    highlights: ["Implemented class-wise train/validation/test splitting, preprocessing, augmentation, and early stopping.", "Compared ResNet50, ResNet101, DenseNet201, EfficientNetB0, and VGG16.", "Recorded macro precision, recall, F1, and multiclass AUC rather than relying on accuracy alone."],
    overview: "An academic transfer-learning study for five fungal image classes. The saved notebook makes model comparisons inspectable, including the gap between training and held-out evaluation.",
    role: "Academic implementation covering preprocessing, five pretrained model configurations, training, and comparative metric reporting. The published notebook and Python export preserve the analysis workflow for technical review.",
    challenge: "Class imbalance and overfitting can make accuracy misleading. Image-level splitting also cannot establish independence between patients or acquisition sources.",
    solution: "Compared pretrained CNNs with a common preprocessing pipeline, per-class splits, early stopping, and macro-averaged metrics. Published code and a compact saved-results summary rather than raw image data.",
    results: ["ResNet50 recorded test macro F1 0.8241 and multiclass AUC 0.9468 in the saved notebook.", "Five architectures were evaluated on an image-level split; no external or patient-level validation was established.", "The original notebook ranks models by test F1; these results are descriptive, not an unbiased final model-selection estimate."],
    details: ["Metrics come from existing notebook outputs; training was not repeated for this website.", "The public notebook has execution outputs and machine-specific metadata removed.", "Raw images and trained weights are not included; obtain the dataset separately before running.", "This is an educational classification experiment, not a diagnostic tool."],
    links: [{ label: "GitHub Source & Results", href: `${source}/fungi-image-classification` }],
    screenshots: [{ title: "Saved Model Comparison", description: "Macro F1 extracted from the existing notebook outputs. Image-level test results, not external validation.", kind: "dashboard", src: "/project-images/fungi-model-comparison.png" }]
  },
  {
    slug: "graduate-underemployment-analysis",
    title: "Graduate Underemployment Analysis",
    eyebrow: "Econometrics / Statistical Analysis",
    icon: BarChart3,
    stack: ["R", "R Markdown", "OLS / Logit", "HC3 Inference", "Repeated Cross-validation"],
    businessValue: "Tested whether family-background variables add predictive value beyond education and measured ability in a selected sample of 1,238 bachelor's-degree holders.",
    highlights: ["Analyzed an occupational education-requirement score using nested OLS specifications.", "Compared in-sample fit with repeated held-out validation and binary-threshold sensitivity checks.", "Distinguished predictive association from causation and documented the limits of a bachelor's-only sample."],
    overview: "A team econometrics project using NLSY97-derived data to study occupational underemployment. The central finding is a useful negative result: additional family-background measures did not consistently improve held-out prediction in the examined specifications.",
    role: "Team project coauthored by Ruilin Hu, Waifan Zeng, Vincent Phan, Nick Miravete, and Antonio Xulian Garcia Ramos. Public materials describe the shared analysis; a separate individual task breakdown has not been established.",
    challenge: "Underemployment depends on an operational definition, missing predictor values, and sample selection. Better in-sample fit does not necessarily mean better generalization.",
    solution: "Defined a continuous occupational score, compared nested models with five repetitions of five-fold validation, and learned imputation from training folds only. Added HC3 robust inference, major-by-family interaction checks, and Logit outcomes at five occupational thresholds.",
    results: ["Final report describes 1,238 eligible bachelor's-degree respondents.", "Parental schooling and baseline household wealth did not improve average held-out RMSE in the examined specifications.", "The finding does not establish that family background has no influence, and it is not intended for individual hiring decisions."],
    details: ["R Markdown is taken directly from the user-confirmed final.zip submission; the publication manifest records its SHA-256 hash.", "The report public copy replaces respondent IDs with case labels. Original workbooks, microdata, and the rendered notebook containing individual rows are not redistributed.", "Reproduction requires separately obtained source workbooks and the degree-extension inputs referenced by the final source.", "The selected sample, occupational score definition, and temporal measurement limit generalization. Findings are neither causal estimates nor individual employment recommendations."],
    links: [
      { label: "Read Final Report", href: "/reports/underemployment-final-public.pdf" },
      { label: "Public Project Bundle", href: "/downloads/underemployment-final-public.zip" },
      { label: "GitHub Analysis & Notes", href: `${source}/underemployment-analysis` }
    ],
    screenshots: [
      { title: "Occupational Score Distribution", description: "Figure 1 from the submitted report. The score describes occupational requirements, not an individual's probability of underemployment.", kind: "dashboard", src: "/project-images/underemployment-score-distribution.png" },
      { title: "Family-Background Contrasts", description: "Figure 3 from the submitted report. These intervals are conventional t-based intervals, not the added HC3 results.", kind: "dashboard", src: "/project-images/underemployment-family-contrasts.png" },
      { title: "Education & Measured-Ability Associations", description: "Figure 2 from the submitted report shows Model C's adjusted major, GPA, and ASVAB coefficients with conventional OLS t intervals.", kind: "dashboard", src: "/project-images/underemployment-education-coefficients.png" },
      { title: "Occupational Cutoff Sensitivity", description: "Figure 4 from the submitted report. Changing the cutoff changes the outcome definition, so losses across cutoffs are not directly comparable.", kind: "dashboard", src: "/project-images/underemployment-threshold-sensitivity.png" }
    ],
    caseStudy: {
      metrics: [{ value: "1,238", label: "Primary-sample respondents" }, { value: "5 x 5", label: "Repeated cross-validation" }, { value: "5", label: "Occupational cutoffs" }, { value: "33", label: "Final report pages" }],
      researchQuestion: "Does family background add predictive information beyond education and measured ability?",
      methods: [
        { title: "Construct a defensible outcome", body: "Convert the supplied occupational BA-or-higher requirement share into a continuous score: 1 - share / 100. Check occupation crosswalks and exclude invalid-range values. A score of 0.75 is not a 75% probability of being underemployed." },
        { title: "Compare nested specifications", body: "Model 0 is a training-fold mean benchmark. A adds education, measured ability and demographic controls; B adds parental schooling; C adds transformed household wealth. Keep the same 1,238 respondents across the main comparisons." },
        { title: "Separate prediction from inference", body: "Repeat five-fold validation five times on shared folds, with training-fold imputation. Compare RMSE, MAE and held-out R-squared; supplement OLS with HC3 robust standard errors and family-block Wald tests." },
        { title: "Challenge the result", body: "Check binary Logit outcomes at 40%, 45%, 50%, 55% and 60% BA-requirement cutoffs, complete cases, and major-by-family interactions. Keep degree-extension associations separate from the primary sample and avoid causal claims." }
      ],
      table: {
        caption: "Submitted report, Table 8. Same respondents and validation folds across models.",
        columns: ["Specification", "Training R-squared", "CV RMSE", "CV MAE", "CV R-squared"],
        rows: [["0: Mean benchmark", "0.0000", "0.3619", "0.3262", "0.0000"], ["A: Core predictors", "0.0397", "0.3611", "0.3226", "0.0047"], ["B: + Parental schooling", "0.0437", "0.3616", "0.3225", "0.0020"], ["C: + Household wealth", "0.0445", "0.3622", "0.3232", "-0.0015"]],
        note: "RMSE and MAE use continuous 0-1 score units; lower is better. CV values average five repetitions of five-fold validation. Repetitions reuse respondents and are not five independent samples."
      },
      findings: [
        { title: "Better training fit did not translate into better predictions", body: "Training R-squared rose from 0.0397 in A to 0.0445 in C, but held-out RMSE rose from 0.3611 to 0.3622. Model C's negative CV R-squared means slightly greater squared error than the mean benchmark. Extra variables were not justified by these prediction results." },
        { title: "Uncertain family coefficients are not evidence of no family influence", body: "The final report's HC3 six-term family-block test has p = 0.420. Family background may act through education and ability already in the model, and conditioning on bachelor's attainment changes the sample. The result concerns incremental prediction within the selected sample." },
        { title: "Sensitivity checks qualify the headline conclusion", body: "Binary-cutoff models do not show a consistent prediction gain from family measures. The global HC3 major-interaction test has p = 0.218; a nominal group-level finding is not a broad pattern after multiplicity checks. Degree-extension results answer a different association question." },
        { title: "Decision value: know when not to add complexity", body: "This study demonstrates baseline comparison, leakage-aware preprocessing, robust inference and honest negative-result reporting. It does not justify individual hiring decisions or demonstrate a deployed employment prediction system." }
      ],
      reportUrl: "/reports/underemployment-final-public.pdf",
      reportNote: "Based on the report inside the user-confirmed final submission archive. This public copy preserves all 33 pages and research results, but replaces respondent identifiers with case labels and clears document metadata. The downloadable public bundle includes final R Markdown and this report, not the original microdata or row-level HTML output."
    }
  }
];
