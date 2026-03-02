# 🔫 FBI NICS Firearm Background Check Data Analysis

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![pandas](https://img.shields.io/badge/pandas-2.0+-green.svg)](https://pandas.pydata.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF.svg)](.github/workflows/ci.yml)
[![Status](https://img.shields.io/badge/Status-Complete-success)]()

An exploratory data analysis of the **FBI National Instant Criminal Background Check System (NICS)** dataset, covering monthly firearm background checks by state from **November 1998 through September 2017**.

Built for the **Udacity Data Analyst Nanodegree** — Investigate a Dataset Project.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Questions Investigated](#questions-investigated)
- [Key Findings](#key-findings)
- [Dataset](#dataset)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Methodology](#methodology)
- [Rubric Checklist](#rubric-checklist)
- [Limitations](#limitations)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

Every firearm sale through a federally licensed dealer in the United States triggers a NICS background check. This dataset — maintained by the FBI and published by BuzzFeed News — is one of the most reliable public proxies for firearm purchasing activity in America, covering **12,485 state-month records** across **55 states and territories** over nearly two decades.

This project applies NumPy and pandas to answer five focused questions about trends, seasonality, geography, firearm type, and the relationship between permits and gun sales.

---

## ❓ Questions Investigated

| # | Question |
|---|----------|
| Q1 | How have total background checks and gun sales changed over time (1998–2017)? |
| Q2 | Is there a consistent seasonal pattern in gun sales across calendar months? |
| Q3 | Which states account for the most firearm background checks, and why? |
| Q4 | Has the mix of handgun vs. long-gun sales shifted over the study period? |
| Q5 | Do states with more firearm permits also show higher gun sales? |

---

## 📈 Key Findings

### Q1 — Long-term Growth
- Total background checks grew **3.2×** from ~8.5 M (1999) to ~27.4 M (2016 peak)
- Gun sales (handgun + long gun) grew **~1.9×** over the same period
- Visible spikes in **2012–13** and **2015–16** coincide with major policy debates

### Q2 — Seasonality
- **December** is the peak sales month, averaging **2.0×** more gun sales than June (the trough)
- A secondary peak in **October–November** aligns with hunting season preparation

### Q3 — Geography
- **Kentucky ranks #1** in raw checks (~29.8 M) — but **88%+ are permit re-checks**, not sales. Texas leads for actual sales-related activity
- The post-2012 surge in background checks was **national**, not concentrated in a few states

### Q4 — Firearm Type Shift
- Handguns were only **32.7%** of sales in 1999; they reached **60.5%** by 2017
- Handguns crossed the **50% majority threshold in 2014** — a structural shift in the market

### Q5 — Permits vs. Sales
- Permits and gun sales have only a **weak positive correlation (r = 0.20)** at the state-month level
- The relationship strengthened in more recent years as concealed-carry expanded nationally

---

## 📊 Dataset

**Source:** [BuzzFeed News NICS Data](https://github.com/BuzzFeedNews/nics-firearm-background-checks)  
**Original:** FBI National Instant Criminal Background Check System

| Attribute | Value |
|-----------|-------|
| Rows | 12,485 |
| Columns | 27 |
| Date range | Nov 1998 – Sep 2017 |
| States / territories | 55 |
| Key columns | `handgun`, `long_gun`, `permit`, `totals` |

### Derived Column

| Column | Formula | Purpose |
|--------|---------|---------|
| `gun_sales` | `handgun + long_gun` | Primary dependent variable (purchase proxy) |

---

## 📁 Project Structure

```
Udacity-fbi-gun-data-analysis/
│
├── .github/
│   └── workflows/
│       └── ci.yml                        # GitHub Actions CI (Python 3.9/3.10/3.11)
│
├── notebooks/
│   └── Investigate_FBI_Gun_Data.ipynb   # 📓 Main analysis notebook (start here)
│
├── src/
│   ├── __init__.py
│   ├── data_wrangling.py                # load_data, fill_missing_values,
│   │                                    #   add_gun_sales_column, drop_outlier_states
│   ├── analysis.py                      # yearly_totals, monthly_seasonality,
│   │                                    #   state_totals, handgun_share, correlation_matrix
│   └── visualize.py                     # All 7 plot functions + label_axes helper
│
├── tests/
│   ├── __init__.py
│   ├── test_data_wrangling.py           # 15 unit tests
│   └── test_analysis.py                 # 18 unit tests
│
├── data/
│   └── gun_data.csv                     # FBI NICS dataset (included)
│
├── reports/
│   └── figures/                         # Generated PNGs (7 figures)
│
├── .gitignore
├── LICENSE                              # MIT
├── QUICKSTART.md                        # ⚡ Get running in 5 minutes
├── README.md
├── config.yaml                          # Configuration
├── requirements.txt
└── setup.py
```

---

## 🚀 Installation

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/Udacity-fbi-gun-data-analysis.git
cd Udacity-fbi-gun-data-analysis

# 2. Virtual environment (recommended)
python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

# 3. Install
pip install -r requirements.txt
```

---

## 💻 Usage

### Notebook (Recommended)

```bash
jupyter notebook notebooks/Investigate_FBI_Gun_Data.ipynb
```

Run all cells top to bottom (Kernel → Restart & Run All).

### Import as modules

```python
from src.data_wrangling import load_data, fill_missing_values, add_gun_sales_column
from src.analysis import yearly_totals, handgun_share_over_time
from src.visualize import plot_yearly_trend, plot_handgun_share

df = load_data('data/gun_data.csv')
df = add_gun_sales_column(fill_missing_values(df))

yearly = yearly_totals(df)
fig = plot_yearly_trend(yearly)
```

### Run Tests

```bash
pytest tests/ -v --cov=src
```

---

## 🔬 Methodology

### Data Cleaning

| Issue | Decision | Rationale |
|-------|----------|-----------|
| NaN in transaction columns | Fill with 0 | Missing = "not reported / zero" per data dictionary |
| `permit_recheck` (91% missing) | Retain but exclude from sales composite | Represents re-checks of existing permits, not new sales |
| Kentucky outlier | Retain in dataset; exclude from state comparisons | 88%+ of its checks are permit re-checks, inflating its totals |
| Partial 2017 (Jan–Sep only) | Noted in conclusions; excluded from growth calculations | Understates annual total |

### Features Used

- **Dependent variable:** `gun_sales` = `handgun` + `long_gun`
- **Independent variables:** `year`, `month_num`, `state`, `permit`, `totals`

### Reusable Helper: `label_axes()`

The `label_axes(ax, title, xlabel, ylabel)` function is used in **every** plot function to ensure all visualisations meet the rubric requirement of having titles and labelled axes, and to avoid repetitive code.

### Statistical Methods

- Descriptive statistics (mean, std, percentiles via `describe()`)
- Pearson correlation matrix
- Year-over-year percentage growth
- Group aggregation with `groupby` + `sum` / `mean`

---

## ✅ Rubric Checklist

| Criterion | Status | Evidence |
|-----------|--------|---------|
| All code functional, no errors | ✅ | `pytest tests/ -v` passes; notebook runs cleanly |
| Uses NumPy arrays and pandas Series/DataFrames | ✅ | Throughout `analysis.py`, `data_wrangling.py` |
| Vectorized operations used (no loops for data ops) | ✅ | `groupby`, `fillna`, `replace`, `apply` — no manual loops |
| At least 1 reusable function, used multiple times | ✅ | `label_axes()` called in all 7 plot functions |
| Good comments and meaningful variable names | ✅ | All modules have docstrings; variables named `yearly`, `share_df`, etc. |
| Question(s) clearly stated | ✅ | 5 explicit questions in notebook Introduction |
| Data cleaning documented | ✅ | Notebook §Data Wrangling; `data_wrangling.py` docstrings |
| ≥3 variables explored in relation to primary question | ✅ | `year`, `state`, `month_num`, `permit`, `gun_type` all investigated |
| Both 1D and 2D explorations | ✅ | Each question section has 1D summary + 2D visual |
| ≥2 different plot types | ✅ | Line, bar, stacked area, scatter, horizontal bar, heatmap |
| Relevant statistics computed | ✅ | Pearson r, year-over-year growth %, monthly averages |
| Conclusions include ≥1 limitation | ✅ | 5 limitations listed in Conclusions |
| No causal claims from correlations | ✅ | All findings stated as associations with explicit caveats |
| Markdown cells explain reasoning | ✅ | Each section has interpretation + caveats |
| All plots have title + axis labels | ✅ | `label_axes()` applied to every figure |

---

## ⚠️ Limitations

1. **No population data** — all counts are absolute. Per-capita analysis requires merging with Census data.
2. **NICS checks ≠ gun sales 1-to-1** — one check can cover multiple guns; many check types (permits, rentals, pre-pawn) are not purchases.
3. **No causal inference** — correlations with events/legislation do not establish causation.
4. **Partial 2017** — dataset ends September 2017; annual 2017 total is understated.
5. **Reporting gaps** — optional categories (private sales, rentals) were rarely reported before ~2012, limiting temporal comparisons of those fields.

---

## 🤝 Contributing

1. Fork the repo
2. Create a branch: `git checkout -b feature/your-idea`
3. Commit: `git commit -m 'Add your idea'`
4. Push: `git push origin feature/your-idea`
5. Open a Pull Request

Run `pytest tests/` before submitting.

---

## 🙏 Acknowledgments

- [Udacity Data Analyst Nanodegree](https://www.udacity.com/course/data-analyst-nanodegree--nd002)
- [BuzzFeed News](https://github.com/BuzzFeedNews/nics-firearm-background-checks) — dataset curation
- FBI National Instant Criminal Background Check System

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

*Made with ❤️ and pandas*
