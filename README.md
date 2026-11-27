# ⚡ NexusEDA • Next-Gen Interactive EDA Web Application

A modern, high-fidelity Exploratory Data Analysis (EDA) web application built with **Python**, **Streamlit**, and **Plotly**. Designed to run seamlessly inside **VS Code** with 1-click launch or standard terminal commands.

---

## 🚀 How to Run in VS Code

### Option 1: VS Code 1-Click Run & Debug (Recommended)
1. Open this project folder in **VS Code**.
2. Press **`F5`** on your keyboard (or go to the **Run & Debug** tab on the left and click **Run Streamlit App**).
3. The app will launch and open automatically in your browser!

### Option 2: Using the Integrated Terminal
Open the VS Code integrated terminal (`Ctrl + \`` or `Cmd + \``) and run:
```bash
./run_app.sh
```
or directly with Streamlit:
```bash
streamlit run app.py
```

---

## ✨ Features & Visual Analytics

| Module | Highlights |
| :--- | :--- |
| **📁 Ingestion & Slicing** | Drag-and-drop CSV upload, automatic delimiter/encoding detection, fallback sample dataset, dynamic sidebar sliders & filters. |
| **📋 Overview & Profiling** | KPI metric cards (Rows, Cols, Missingness, Duplicates, Memory), interactive data table explorer with CSV export, schema completeness progress bars, detailed numerical & categorical summaries. |
| **📊 Univariate Distributions** | Interactive Plotly histograms with KDE curves, customizable bin counts, marginal rug/box/violin plots, skewness & kurtosis badges, interactive category donut charts, frequency bars, and treemaps. |
| **🔗 Correlations & Bivariate** | Pearson/Spearman/Kendall correlation heatmaps with interactive filter mask, top-ranked correlated pairs, bivariate scatter studio with OLS linear trendlines, and 2D density heatmaps. |
| **⚠️ Outlier & Anomaly Studio** | Interquartile Range (IQR) and Z-score anomaly detection algorithms, bounds summary table, visual outlier strip plots, and isolated outlier records viewer. |
| **🎨 Custom Visual Studio** | No-code chart creator: Scatter, Line, Bar, Box, Violin, Histogram, 2D Density Heatmap, Donut, and Treemaps with custom X/Y/Hue/Facet dimensions and log scales. |
| **💡 Automated Data Intelligence** | 0-100 Data Health Quality Index, automated diagnostics for high missingness, multicollinearity, class imbalance, and distribution anomalies. |

---

## 📦 Requirements

- `streamlit>=1.35.0`
- `pandas>=2.0.0`
- `numpy>=1.24.0`
- `plotly>=5.20.0`
- `scipy>=1.11.0`
- `statsmodels>=0.14.0`

Install anytime using:
```bash
pip install -r requirements.txt
```
