import {
  BarChart3,
  BriefcaseBusiness,
  Database,
  Download,
  FileText,
  Github,
  GraduationCap,
  Linkedin,
  Mail,
  Map,
  MessageSquare,
  PieChart,
  Sparkles
} from "lucide-react";
import type { ContactLink, EducationItem, ExperienceItem, NavItem, Project, SkillGroup } from "@/types/portfolio";
import { academicProjects } from "@/constants/academic-projects";

export const contact = {
  email: "h13965060422@gmail.com",
  emailHref: "mailto:h13965060422@gmail.com",
  github: "https://github.com/ruilinBig4st",
  linkedin: "https://www.linkedin.com/in/ruilin-hu-75353a410",
  resumeUrl: "/resume/ruilin-hu-resume.pdf"
};

export const navItems: NavItem[] = [
  { label: "Home", href: "/#home" },
  { label: "About", href: "/#about" },
  { label: "Experience", href: "/#experience" },
  { label: "Projects", href: "/#projects" },
  { label: "Skills", href: "/#skills" },
  { label: "Contact", href: "/#contact" }
];

export const education: EducationItem[] = [
  {
    school: "University of Southern California",
    degree: "M.S. in Economics and Data Science | Expected May 2027",
    detail: "Machine Learning, Data Management, Data Mining, and Big Data Econometrics.",
    courses: [
      { name: "Data Management (DSCI 551)", summary: "Relational data, SQL operations, document databases, and custom CSV query processing." },
      { name: "Machine Learning (DSCI 552)", summary: "Supervised learning, model evaluation, and transfer learning for image classification." },
      { name: "Data Mining (DSCI 553)", summary: "Spark RDD transformations, recommendation features, and large-scale rating prediction." },
      { name: "Big Data Econometrics (ECON 570)", summary: "Regression, robust inference, repeated cross-validation, and sensitivity analysis for social data." }
    ]
  },
  {
    school: "University of California, Davis",
    degree: "B.S. in Statistics, Data Science Track | GPA: 3.635/4.0",
    detail: "Statistical learning, regression, probability, mathematical statistics, and data visualization.",
    courses: [
      { name: "Statistical Learning & Regression", summary: "Statistical modeling foundations, predictive analysis, and interpretation of uncertainty." },
      { name: "Data Visualization", summary: "Interactive R graphics, linked Plotly views, geographic exploration, and JavaScript callbacks." }
    ]
  }
];

export const experience: ExperienceItem[] = [
  {
    company: "HungryPanda",
    role: "Business Development & Marketing Intern",
    period: "May 2025 - Jul 2025",
    icon: BriefcaseBusiness,
    bullets: [
      "Developed partnerships with local restaurants and beverage shops to support merchant acquisition and promotional campaigns in the Davis market.",
      "Built and managed a 500+ member WeChat community to support local user engagement and promotional communication.",
      "Translated local merchant and student-customer feedback into campaign priorities for a cross-cultural food delivery platform."
    ]
  },
  {
    company: "Industrial Bank, Hefei Yaohai Branch",
    role: "Loan Department Intern",
    period: "Jul 2024 - Aug 2024",
    icon: BarChart3,
    bullets: [
      "Assisted with credit loan processing by reviewing personal credit reports and merchant information used to evaluate loan limits.",
      "Supported customer loan application procedures while maintaining attention to documentation accuracy and process consistency.",
      "Built practical exposure to banking operations, credit risk review, and compliance-oriented financial workflows."
    ]
  },
  {
    company: "USTC Library Language and Education Center",
    role: "Teaching Assistant",
    period: "Jul 2024 - Aug 2024",
    icon: MessageSquare,
    bullets: [
      "Assisted faculty with classroom teaching, lecture delivery, student tutoring, and task coordination for language education programs.",
      "Communicated concepts to students with varied backgrounds, strengthening presentation, facilitation, and audience-adapted explanation skills.",
      "Managed classroom responsibilities as a younger teaching assistant and completed assigned academic support tasks reliably."
    ]
  }
];

export const projects: Project[] = [
  ...academicProjects,
  {
    slug: "mini-sql-engine-health-data",
    title: "Mini SQL Engine for Health Data Exploration",
    eyebrow: "Data Systems / Analytics Engineering",
    icon: Database,
    stack: ["Python", "SQL Parsing", "CSV Processing", "Relational Operations", "Testing"],
    businessValue:
      "Delivered an interactive Python SQL shell that turns two health CSV datasets, including a 253,680-row source, into queryable tables without a database server.",
    highlights: [
      "Enabled ad hoc filtering, grouped summaries, and inner joins through an interactive SQL command-line interface.",
      "Returned tabular query results and query-error feedback over two registered health datasets.",
      "Implemented custom CSV parsing, column-oriented storage, and example checks for relational operations."
    ],
    overview:
      "A from-scratch Python query engine that turns two CSV datasets into queryable tables. Its interactive shell accepts SQL-like queries and returns tabular results, making filtering, grouped summaries, and joins available without a database backend.",
    role:
      "Designed and implemented the CSV parser, in-memory DataFrame abstraction, SQL parser, relational operations, command-line app, and validation scripts.",
    challenge:
      "The core challenge was translating SQL-like syntax into executable operations without relying on pandas, SQLite, or a database engine while keeping the code understandable for an academic systems project.",
    solution:
      "I built column-oriented storage, then layered projection, filtering, aggregation, joins, and a basic SQL interpreter over it. I also used targeted tests to validate behavior across the main relational operations.",
    results: [
      "Delivered a command-line SQL shell that registers two health datasets, including a 253,680-row, 22-variable source.",
      "Enabled SQL-based projection, filtering, grouped aggregation, and inner joins, with tabular output and error feedback.",
      "Included query examples and operation-level checks; the website demo shows prepared results rather than executing the Python engine live."
    ],
    details: [
      "The engine loads CSV data into Python dictionaries keyed by column names.",
      "Filtering attempts numeric comparison first and falls back to string comparison.",
      "Join logic handles column name collisions by suffixing right-table duplicates.",
      "Current limitations include incomplete LIMIT, ORDER BY, boolean condition, and production-grade SQL parsing support."
    ],
    links: [
      { label: "Live Demo", href: "/demos/mini-sql-engine" },
      { label: "Source Zip", href: "/downloads/mini-sql-engine-source.zip" },
      { label: "Source + Data", href: "/downloads/mini-sql-engine-with-data.zip" },
      { label: "GitHub Repository", href: "https://github.com/ruilinBig4st/ruilin-hu-portfolio/tree/master/projects/mini-sql-engine" }
    ],
    screenshots: [
      {
        title: "Query Engine Flow",
        description: "CSV parser, DataFrame abstraction, SQL parser, and relational operation pipeline.",
        kind: "terminal"
      },
      {
        title: "Health Data Exploration",
        description: "Example workflows over BMI, physical activity, age, income, healthcare access, and heart disease outcomes.",
        kind: "dashboard"
      }
    ]
  },
  {
    slug: "interactive-rental-market-visualization",
    title: "Interactive Rental Market Visualization",
    eyebrow: "Data Visualization / Interactive Analytics",
    icon: Map,
    stack: ["R", "Plotly", "Mapbox", "Crosstalk", "HTML", "JavaScript"],
    businessValue:
      "Delivered an interactive HTML explorer for 600 instructor-provided Sacramento-area listings, linking map selections, price-versus-area comparisons, and individual property details.",
    highlights: [
      "Synchronized map and scatter-plot selections so each listing can be inspected across location, price, and floor area.",
      "Published an HTML interface with click-to-view property details and double-click reset, driven by JavaScript callbacks.",
      "Used instructor-provided Craigslist data; observations describe this sample rather than a market-wide estimate."
    ],
    overview:
      "An interactive data visualization project that helps users explore rental listings geographically and analytically through linked map, scatter plot, and detail-table interactions.",
    role:
      "Built the R htmlwidgets application, linked Plotly and Mapbox views, authored JavaScript callbacks, and exported the result as a deployable HTML demo.",
    challenge:
      "Static charts make it difficult to connect listing-level context with spatial and numerical patterns. The project needed an interface where one clicked rental unit could stay synchronized across views.",
    solution:
      "I used Crosstalk highlighting to connect the map and scatter plot, then added JavaScript event handlers that display listing metadata in a dynamic HTML table on click and hide it on double-click.",
    results: [
      "Delivered a saved HTML explorer covering 600 instructor-provided Sacramento-area rental listings.",
      "Linked two visual views and a dynamic detail table so users can compare listing prices, floor area, location, and property attributes.",
      "Enabled selection from either view, synchronized highlighting, and a double-click reset; no measured user time-saving or business impact is claimed."
    ],
    details: [
      "The map uses Plotly Mapbox markers with price-based color encoding.",
      "The scatter plot compares square footage and price, with bathroom count encoded through color.",
      "Both views share click highlighting, hover links, and listing-level detail display.",
      "The published demo uses OpenStreetMap tiles without an embedded access token."
    ],
    links: [
      { label: "Live Demo", href: "/demos/interactive-rental-market/index.html" },
      { label: "GitHub Repository", href: "https://github.com/ruilinBig4st/ruilin-hu-portfolio/tree/master/public/demos/interactive-rental-market" }
    ],
    screenshots: [
      {
        title: "Linked Rental Map",
        description: "Geospatial view of Sacramento-area rental listings with point-level interaction.",
        kind: "map"
      },
      {
        title: "Price vs. Square Footage",
        description: "Interactive scatter plot synchronized with the map through Crosstalk highlighting.",
        kind: "dashboard"
      }
    ]
  }
];

export const skills: SkillGroup[] = [
  {
    category: "Languages",
    icon: Sparkles,
    items: ["Python", "R", "SQL", "C"],
    description: "Statistical analysis, analytical queries, and reusable data-processing code."
  },
  {
    category: "Data Analysis",
    icon: PieChart,
    items: ["OLS / Logistic regression", "HC3 robust inference", "Repeated cross-validation", "Feature engineering", "pandas / NumPy", "XGBoost", "TensorFlow / Keras"],
    description: "Predictive modeling and statistical inference, with explicit checks for leakage, missingness, and generalization."
  },
  {
    category: "Visualization",
    icon: BarChart3,
    items: ["Plotly / Crosstalk", "Matplotlib", "Seaborn", "Geospatial exploration", "Data storytelling"],
    description: "Linked exploratory views and clear presentation of model comparisons, uncertainty, and research findings."
  },
  {
    category: "Tools",
    icon: FileText,
    items: ["Excel", "MySQL", "MongoDB (coursework)", "PySpark RDDs", "Git / GitHub", "R Markdown"],
    description: "Structured data preparation, distributed transformations, version control, and reproducible analysis reports."
  }
];

export const socialLinks: ContactLink[] = [
  { label: "Email", href: contact.emailHref, icon: Mail },
  { label: "Resume", href: contact.resumeUrl, icon: Download },
  { label: "GitHub", href: contact.github, icon: Github, external: true },
  { label: "LinkedIn", href: contact.linkedin, icon: Linkedin, external: true }
];

export const credentials = [
  { label: "Education", value: "UC Davis + USC", icon: GraduationCap },
  { label: "Focus", value: "Analytics, BI, AI-data", icon: BarChart3 },
  { label: "Strength", value: "Business insight", icon: Sparkles }
];

export const portfolio = {
  name: "Ruilin Hu",
  role: "Data Analyst | Economics & Data Science M.S. Student",
  location: "Los Angeles, CA",
  summary:
    "Statistics and Economics & Data Science student focused on turning data into business insights through SQL, Python, R, visualization, and business-facing analysis.",
  headline: "Turning data into business insights.",
  subheadline:
    "I build clear analyses, decision-ready dashboards, and business narratives for data analyst, data scientist, business analyst, and AI-data roles.",
  resumeUrl: contact.resumeUrl,
  contact,
  nav: navItems,
  education,
  strengths: [
    "Translate ambiguous business questions into measurable analysis plans.",
    "Use SQL, Python, R, and visualization tools to surface patterns and recommendations.",
    "Communicate clearly across technical, business, and cross-cultural teams."
  ],
  experience,
  projects,
  skills,
  socialLinks,
  credentials
};

export function getProjectBySlug(slug: string) {
  return projects.find((project) => project.slug === slug);
}
