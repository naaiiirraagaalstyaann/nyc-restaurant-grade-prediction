# Predicting NYC Restaurant Re-inspection Grades

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/naaiiirraagaalstyaann/nyc-restaurant-grade-prediction/blob/main/nyc_inspections_project_colab.ipynb)
![Python](https://img.shields.io/badge/Python-3.12--3.13-blue)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.9-orange)
![pandas](https://img.shields.io/badge/pandas-3.0-150458)
![Status](https://img.shields.io/badge/status-complete-success)

An end-to-end machine learning project that predicts the **letter grade (A, B or C)** a New York City restaurant receives at its **re-inspection**. The prediction uses the violations the inspector found and the restaurant's inspection history, built on about **300,000 official health inspection records** from NYC Open Data.

> **Result:** a tuned Gradient Boosting model reaches **macro-F1 0.856** and **92% accuracy** on future, unseen inspections, and finds **84% of failing (C) restaurants**. A random baseline scores 0.34 macro-F1.

![Project workflow](images/workflow.png)

---

## Table of contents
- [Problem](#problem)
- [Dataset](#dataset)
- [Approach](#approach)
- [Key findings from the data](#key-findings-from-the-data)
- [Results](#results)
- [What drives a restaurant's grade?](#what-drives-a-restaurants-grade)
- [How to run](#how-to-run)
- [Repository structure](#repository-structure)
- [Limitations and future work](#limitations-and-future-work)
- [References](#references)

---

## Problem
Every NYC restaurant must post a letter grade in its window. At an **initial** inspection a restaurant can only earn an A (0–13 penalty points). With 14+ points it is **re-inspected**, and only then can it receive a **B (14–27)** or a **C (28+)**.

![How NYC grades restaurants](images/grading_system.png)

**Goal:** given what the inspector observed at a re-inspection, the number and type of violations, plus the restaurant's history and context, predict the grade **without using the numeric score**. Using the score would be data leakage, because the grade is a direct function of it.

| | |
|---|---|
| **Task** | Supervised multiclass classification (A / B / C), imbalanced (C ≈ 11%) |
| **Primary metric** | Macro-F1, so every grade counts equally |
| **Secondary metrics** | Recall for C, balanced accuracy, ROC-AUC, accuracy, training time |

## Dataset
- **Source:** [DOHMH New York City Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j/about_data), NYC Department of Health and Mental Hygiene
- > **Can't open the link (403 Forbidden)?** The NYC Open Data site blocks some networks and regions. Try another network (e.g. mobile data) or a VPN with a US location. The easiest option is to open the notebook in **Google Colab** (badge above): it already shows all results, and it can download the data from Google's servers.
- **Collected with:** the Socrata (SODA) API, with paging, retries and local caching
- **Size:** 295,706 rows × 27 columns (one row per *violation*), aggregated to **92,927 inspections** of 31,000+ restaurants
- **Modelling set:** 16,195 graded re-inspections (January 2022 – April 2026)

The data is **not included** in this repository. The notebook downloads it automatically on first run.

## Approach

**Part I: data preprocessing and EDA**
- **Cleaning:** each step is justified and logged. It covers duplicates, placeholder dates (1900-01-01), invalid borough codes (recovered from the ZIP code, then the nearest neighbour), invalid (0, 0) coordinates, inconsistent cuisine labels and restaurant names, and two violation-code formats.
- **Restructuring:** the data moves from violation level to **inspection level**, with counts per violation area and severity.
- **Past-only history features:** previous score, days since the previous inspection, prior closures and similar, computed only from earlier inspections so no future information leaks in.
- **EDA:** univariate, bivariate, multivariate, group, trend and geographic analysis, with statistical tests.

**Part II: machine learning**
- **Chronological split:** 70% train, 15% validation, 15% test. The model trains on the past and is tested on the future.
- **Leakage-safe preprocessing:** imputation, scaling and one-hot encoding sit inside a scikit-learn `Pipeline`.
- **Seven classifiers** tuned with `GridSearchCV` and `TimeSeriesSplit`: Logistic Regression, Decision Tree, Random Forest, k-NN, SVM, Naive Bayes and Gradient Boosting.
- **Class imbalance:** handled with `class_weight="balanced"`.

![Chronological split](images/split_timeline.png)

## Key findings from the data
1. **B and C grades exist only at re-inspections.** This rule defines the modelling population.
2. **Scores bunch just below the A cut-off.** 22.6% of scores are 12–13 points, but only 1.1% are 14–15.
3. **Critical violations dominate.** Their count is by far the strongest correlate of the score (Spearman ρ = 0.83).
4. **The past barely predicts the re-inspection.** The correlation between the previous score and the re-inspection score is only ρ = 0.14.
5. **A hidden data-quality problem.** Recent B/C grades are recorded as "pending" (Z) until a hearing. That makes recent months look artificially good, so the modelling data stops at April 2026.

## Results

**Model comparison (validation set)**

| Model | Macro-F1 | Recall C | Train–val gap | Fit time |
|---|---|---|---|---|
| Random Forest | **0.858** | 0.756 | 0.142 | 2.7 s |
| **Gradient Boosting** ✔ | 0.850 | **0.833** | 0.044 | 1.5 s |
| Logistic Regression | 0.841 | 0.821 | −0.003 | 0.1 s |
| SVM | 0.837 | 0.771 | 0.065 | 14.5 s |
| Decision Tree | 0.831 | 0.765 | 0.003 | 0.1 s |
| Naive Bayes | 0.741 | 0.720 | −0.002 | <0.1 s |
| k-Nearest Neighbours | 0.731 | 0.577 | 0.269 | <0.1 s |

**Why Gradient Boosting and not Random Forest?** Their macro-F1 difference is smaller than the cross-validation noise (±0.01). Gradient Boosting finds **8 percentage points more failing restaurants**, overfits far less (Random Forest scores 1.00 on the training data) and trains twice as fast.

**Final model on the untouched test set (November 2025 – April 2026)**

| Metric | Gradient Boosting | Random baseline |
|---|---|---|
| Macro-F1 | **0.856** | 0.340 |
| Accuracy | **0.920** | 0.518 |
| Balanced accuracy | **0.881** | 0.342 |
| Recall for C | **0.839** | 0.131 |
| ROC-AUC (one-vs-rest) | **0.983** | 0.504 |

Almost all errors are between neighbouring grades (A↔B, B↔C). Only 9 of 2,430 inspections confuse A with C.

## What drives a restaurant's grade?
- The **number of critical violations** is by far the most important feature (permutation importance), and the probability of a C rises sharply between 2 and 5 critical violations.
- **Personal-hygiene** and **facility-design** violations add information beyond the counts.
- **Practical message for restaurant owners:** before a re-inspection, reducing *critical* violations matters far more than anything else.
- Predicting the grade **before** the visit, from history alone, is much harder (macro-F1 0.38): the inspection itself reveals the risk.

## Prerequisites
- [Git](https://git-scm.com/downloads), or download the project as a ZIP (see step 1)
- [Python 3.12 or 3.13](https://www.python.org/downloads/). On Windows, tick **"Add python.exe to PATH"** during installation.
- An internet connection, since the notebook downloads the data on first run

## How to run

**Quickest option, nothing to install:** click the **Open in Colab** badge at the top of this page (or [this link](https://colab.research.google.com/github/naaiiirraagaalstyaann/nyc-restaurant-grade-prediction/blob/main/nyc_inspections_project_colab.ipynb)), run the setup cell, then choose **Runtime → Run all**. You only need a Google account. All results and charts are already saved in the notebook, so you can also just read it without running anything.

**To run on your own computer:**

**1. Get the code**
```bash
git clone https://github.com/naaiiirraagaalstyaann/nyc-restaurant-grade-prediction.git
cd nyc-restaurant-grade-prediction
```
No Git? Click the green **Code** button on this page, choose **Download ZIP**, unzip it, and open a terminal in the unzipped folder.

**2. Create an environment and install dependencies**

*Linux / macOS*
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

*Windows (PowerShell)*
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**3. Open the notebook**
```bash
jupyter lab nyc_inspections_project.ipynb
```
In JupyterLab, choose **Run → Restart Kernel and Run All Cells**. The first run downloads the data from NYC Open Data, which takes a few minutes, and caches it in `data/`. All random processes use `RANDOM_STATE = 42`, so the results match the ones above (small differences are possible because the source data is updated daily).

**Optional: redraw the diagrams in `images/`**
```bash
python make_diagrams.py
```

### Troubleshooting
| Problem | Fix |
|---|---|
| Colab says to restart after the setup cell | Choose **Runtime → Restart session**, then **Runtime → Run all** |
| `git` is not recognized (Windows) | Install [Git](https://git-scm.com/downloads), or use **Code → Download ZIP** |
| `python` opens the Microsoft Store (Windows) | Install Python from [python.org](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"** |
| "running scripts is disabled" when activating (Windows) | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then activate again |
| "ensurepip is not available" (Ubuntu/Debian) | Run `sudo apt install python3-venv -y`, then create the environment again |
| `python3` not found (macOS) | Install Python from [python.org](https://www.python.org/downloads/) or run `brew install python` |
| "No matching distribution found" during `pip install` | Your Python is too old; install Python 3.12 or 3.13 |
| Browser doesn't open (WSL / remote server) | Copy the `http://localhost:8888/lab?token=...` link from the terminal into your browser |

## Repository structure
```
├── nyc_inspections_project.ipynb   # full workflow: data → EDA → models → interpretation
├── make_diagrams.py                # draws the explanatory diagrams
├── images/                         # workflow, grading, data-structure, split and pipeline diagrams
├── requirements.txt                # Python dependencies
├── .gitignore                      # keeps data/ and checkpoints out of the repo
└── README.md
```

## Limitations and future work
**Limitations**
- The data has no per-violation severity levels.
- There is only about 3 years of history, and restaurants that closed are under-represented (retention bias).
- The newest months were excluded because their grades are still pending.
- The model explains grades from the inspection; it does not forecast them.

**Future work**
- Add neighbourhood socio-economic data (e.g. from the Census API).
- Try ordinal classification that respects A < B < C.
- Use SHAP values for per-restaurant explanations.
- Model the time until the next failed inspection.

## References
- NYC DOHMH. [Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j), NYC Open Data.
- NYC DOHMH. [How We Score and Grade](https://www.nyc.gov/assets/doh/downloads/pdf/rii/how-we-score-grade.pdf).
- Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. *JMLR*, 12, 2825–2830.

## Author
**Naira Galstyan**: final project for Algorithms and Programming languages, UFAR, 2026

