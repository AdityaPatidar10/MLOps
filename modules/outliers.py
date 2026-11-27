"""
Outlier Detection & Data Quality Module
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats
from .ui_components import get_plotly_layout_defaults, show_dataframe, show_plotly

def detect_outliers_iqr(series: pd.Series, factor: float = 1.5):
    """Calculates outlier mask and bounds using Interquartile Range (IQR)."""
    s_clean = series.dropna()
    if len(s_clean) == 0:
        return pd.Series(False, index=series.index), np.nan, np.nan
    q25, q75 = s_clean.quantile(0.25), s_clean.quantile(0.75)
    iqr = q75 - q25
    lower_bound = q25 - (factor * iqr)
    upper_bound = q75 + (factor * iqr)
    outlier_mask = (series < lower_bound) | (series > upper_bound)
    return outlier_mask, lower_bound, upper_bound

def detect_outliers_zscore(series: pd.Series, threshold: float = 3.0):
    """Calculates outlier mask using Z-Score."""
    s_clean = series.dropna()
    if len(s_clean) < 3 or s_clean.std() == 0:
        return pd.Series(False, index=series.index), np.nan, np.nan
    mean = s_clean.mean()
    std = s_clean.std()
    z_scores = np.abs((series - mean) / std)
    outlier_mask = z_scores > threshold
    return outlier_mask, mean - (threshold * std), mean + (threshold * std)

def render_outliers(df: pd.DataFrame, col_types: dict, selected_palette: str = "Cyber Indigo"):
    """
    Renders outlier diagnostics, tables, and visualization.
    """
    layout_defaults = get_plotly_layout_defaults(selected_palette)
    colors = layout_defaults["colorway"]
    num_cols = col_types["numeric"]
    
    if not num_cols:
        st.info("No numerical columns available for outlier detection.")
        return
        
    st.markdown("### 🔍 Outlier Detection & Anomaly Diagnosis")
    
    ctrl1, ctrl2 = st.columns([1.5, 1])
    with ctrl1:
        method = st.radio("Detection Algorithm:", ["Interquartile Range (IQR)", "Z-Score (|Z| > threshold)"], horizontal=True)
    with ctrl2:
        if "IQR" in method:
            param = st.slider("IQR Multiplier (Tukey's Fence):", min_value=1.0, max_value=3.0, value=1.5, step=0.1)
        else:
            param = st.slider("Z-Score Threshold:", min_value=2.0, max_value=4.0, value=3.0, step=0.2)
            
    # Calculate outlier summary across all numerical features
    summary_list = []
    outlier_masks = {}
    
    for col in num_cols:
        s = df[col]
        if "IQR" in method:
            mask, lb, ub = detect_outliers_iqr(s, factor=param)
        else:
            mask, lb, ub = detect_outliers_zscore(s, threshold=param)
            
        outlier_masks[col] = mask
        cnt = int(mask.sum())
        pct = (cnt / len(df) * 100) if len(df) > 0 else 0
        
        summary_list.append({
            "Feature": col,
            "Lower Bound": round(lb, 2) if not np.isnan(lb) else "N/A",
            "Upper Bound": round(ub, 2) if not np.isnan(ub) else "N/A",
            "Outlier Count": cnt,
            "Outlier %": f"{pct:.1f}%",
            "Outliers_Num": cnt
        })
        
    outlier_df = pd.DataFrame(summary_list).sort_values(by="Outliers_Num", ascending=False)
    
    show_dataframe(
        outlier_df.drop(columns=["Outliers_Num"]),
        hide_index=True
    )
    
    # Visual Outlier Isolation
    st.markdown("#### 🎯 Visual Outlier Isolation")
    vis_c1, vis_c2 = st.columns([2, 1])
    with vis_c1:
        chosen_col = st.selectbox("Inspect Feature Outliers:", options=outlier_df["Feature"].tolist(), key="outlier_col_select")
    
    chosen_mask = outlier_masks[chosen_col]
    total_outliers = int(chosen_mask.sum())
    
    vis_data = df.copy()
    vis_data["Anomaly Status"] = np.where(chosen_mask, "⚠️ Outlier", "Normal")
    
    fig = px.strip(
        vis_data,
        y=chosen_col,
        color="Anomaly Status",
        color_discrete_map={"Normal": colors[0], "⚠️ Outlier": "#EF4444"},
        title=f"Anomaly Spread for {chosen_col} ({total_outliers} outliers detected)"
    )
    fig.update_layout(**layout_defaults)
    show_plotly(fig)
    
    if total_outliers > 0:
        with st.expander(f"View {total_outliers} Isolated Outlier Records for {chosen_col}"):
            show_dataframe(df[chosen_mask])
