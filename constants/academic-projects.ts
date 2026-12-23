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
    businessValue: "Modeled user-business ratings using 455,854 training observations to explore how rating histories and business context can improve recommendation signals.",
    highlights: [
      "Built Spark RDD transformations and keyed aggregations for rating-history and metadata features.",
      "Used row-excluded training aggregates to reduce direct target leakage in historical features.",
      "Assessed saved predictions against 142,044 local validation ratings using RMSE and MAE."
    ],
    overview: "A course-project rating-prediction pipeline combining distributed data preparation with gradient-boosted regression. It explores the role of user preferences, business characteristics, and activity metadata in predicting ratings.",
    role: "Academic project presented on my resume. The available code covers feature preparation, XGBoost regression, blending experiments, and validation. Individual contribution boundaries and the final submitted version have not yet been confirmed.",
    challenge: "Sparse user-business histories require useful fallback features, while aggregate rating features can accidentally include the training label they are supposed to predict.",
    solution: "Used keyed RDD aggregations, smoothed history features, metadata fallbacks, and row-excluded training statistics. Separate evaluation compares predictions with the supplied validation labels.",
    results: ["455,854 training ratings and 142,044 supplied validation ratings.", "Saved blend_output.csv: local RMSE 0.9665 and MAE 0.7519, independently recomputed from the existing file.", "Saved-output metrics are not a leaderboard result and are not attributed to a confirmed final code version."],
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
    stack: ["R", "R Markdown", "OLS", "Cross-validation", "Logistic Regression"],
    businessValue: "Tested whether family-background variables add predictive value beyond education and measured ability in a selected sample of 1,238 bachelor's-degree holders.",
    highlights: ["Analyzed an occupational education-requirement score using nested OLS specifications.", "Compared in-sample fit with repeated held-out validation and binary-threshold sensitivity checks.", "Distinguished predictive association from causation and documented the limits of a bachelor's-only sample."],
    overview: "A team econometrics project using NLSY97-derived data to study occupational underemployment. The central finding is a useful negative result: additional family-background measures did not consistently improve held-out prediction in the examined specifications.",
    role: "Team project coauthored by Ruilin Hu, Waifan Zeng, Vincent Phan, Nick Miravete, and Antonio Xulian Garcia Ramos. Public materials describe the shared analysis; a separate individual task breakdown has not been established.",
    challenge: "Underemployment depends on an operational definition, missing predictor values, and sample selection. Better in-sample fit does not necessarily mean better generalization.",
    solution: "Defined a continuous occupational score, compared nested models with repeated cross-validation, and examined binary outcomes across several thresholds. Kept causal interpretation separate from predictive evidence.",
    results: ["Final report describes 1,238 eligible bachelor's-degree respondents.", "Parental schooling and baseline household wealth did not improve average held-out RMSE in the examined specifications.", "The finding does not establish that family background has no influence, and it is not intended for individual hiring decisions."],
    details: ["Only analysis code and aggregate results are published; respondent-level records and IDs are excluded.", "The public R Markdown source is a retained analysis-stage version; aggregate figures come from the final-report results.", "Reproduction requires separately obtained source workbooks with the documented schema.", "The selected sample, occupational score definition, and temporal measurement limit generalization."],
    links: [{ label: "GitHub Analysis & Notes", href: `${source}/underemployment-analysis` }],
    screenshots: [{ title: "Training Fit vs. Held-out Prediction", description: "Aggregate figure from the final-report output, comparing model fit with cross-validation.", kind: "dashboard", src: "/project-images/underemployment-cross-validation.png" }]
  }
];
