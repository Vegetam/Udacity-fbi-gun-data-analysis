# ⚡ Quickstart — Get Running in 5 Minutes

## Prerequisites

- Python 3.8+
- `gun_data.csv` in the `data/` folder (included in this repo)

## 1 · Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/Udacity-fbi-gun-data-analysis.git
cd Udacity-fbi-gun-data-analysis

python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 2 · Open the Notebook

```bash
jupyter notebook notebooks/Investigate_FBI_Gun_Data.ipynb
```

Run **Kernel → Restart & Run All**. All outputs, plots, and analysis will be generated automatically.

## 3 · Run the Tests

```bash
pytest tests/ -v
```

## 4 · Output Figures

After running the notebook, figures are saved to `reports/figures/`:

| File | Description |
|------|-------------|
| `fig1_yearly_trend.png`      | Total checks, gun sales, permits over time |
| `fig2_handgun_vs_longgun.png`| Stacked area — handgun vs. long-gun volumes |
| `fig3_seasonality.png`       | Average monthly sales (seasonal bar chart) |
| `fig4_top_states.png`        | Top 10 states by total background checks |
| `fig5_handgun_share.png`     | Handgun % share trending above 50% |
| `fig6_permits_vs_sales.png`  | Permits vs. gun sales scatter (state-year) |
| `fig7_heatmap.png`           | State × year sales heatmap |
