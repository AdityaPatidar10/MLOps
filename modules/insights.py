"""
Automated Data Intelligence & Quality Insights Module
"""
import pandas as pd
import numpy as np
import streamlit as st
from scipy import stats
from .ui_components import show_dataframe

def compute_data_health_score(df: pd.DataFrame, col_types: dict):
    """
    Computes a holistic 0-100 data health score based on completeness, uniqueness, and consistency.
    """
    total_rows, total_cols = df.shape
    if total_rows == 0 or total_cols == 0:
        return 0, []
        
    score = 100.0
    deductions = []
    
    # 1. Missingness penalty (up to 30 points)
    missing_ratio = df.isna().sum().sum() / (total_rows * total_cols)
    missing_deduction = min(30.0, missing_ratio * 100)
    if missing_deduction > 0:
        score -= missing_deduction
        deductions.append(f"Missing Values: -{missing_deduction:.1f} pts ({missing_ratio*100:.1f}% data cells empty)")
        
    # 2. Duplicate rows penalty (up to 20 points)
    dup_ratio = df.duplicated().sum() / total_rows
    dup_deduction = min(20.0, dup_ratio * 100)
    if dup_deduction > 0:
        score -= dup_deduction
        deductions.append(f"Duplicate Rows: -{dup_deduction:.1f} pts ({dup_ratio*100:.1f}% duplicate rows)")
        
    # 3. Constant columns penalty (up to 20 points)
    constant_cols = [c for c in df.columns if df[c].nunique(dropna=False) <= 1]
    if constant_cols:
        const_deduction = min(20.0, len(constant_cols) * 10)
        score -= const_deduction
        deductions.append(f"Constant/Zero-Variance Columns: -{const_deduction:.1f} pts ({len(constant_cols)} columns)")
        
    # 4. Extreme skewness penalty (up to 15 points)
    skewed_cols = []
    for c in col_types["numeric"]:
        s = df[c].dropna()
        if len(s) > 2 and s.nunique() > 1:
            skew = abs(stats.skew(s))
            if skew > 2.0:
                skewed_cols.append(c)
    if skewed_cols:
        skew_deduction = min(15.0, len(skewed_cols) * 3)
        score -= skew_deduction
        deductions.append(f"Heavily Skewed Distributions: -{skew_deduction:.1f} pts ({len(skewed_cols)} columns with |skew| > 2)")

    final_score = max(0.0, min(100.0, score))
    return round(final_score, 1), deductions

def render_insights(df: pd.DataFrame, col_types: dict):
    """
    Renders automated rule-based diagnostic cards and intelligent recommendations.
    """
    st.markdown("### 💡 Automated Data Intelligence & Diagnostics")
    
    health_score, deductions = compute_data_health_score(df, col_types)
    
    # Health Score Gauge / Banner
    sc1, sc2 = st.columns([1, 2])
    with sc1:
        score_color = "#10B981" if health_score >= 80 else ("#F59E0B" if health_score >= 60 else "#EF4444")
        st.markdown(
            f"""
            <div style="background: rgba(255,255,255,0.03); border: 2px solid {score_color}; border-radius: 14px; padding: 20px; text-align: center;">
                <div style="font-size: 0.9rem; text-transform: uppercase; color: #94A3B8; font-weight: 600;">Data Quality Index</div>
                <div style="font-size: 3rem; font-weight: 800; color: {score_color};">{health_score} / 100</div>
                <div style="font-size: 0.85rem; color: #CBD5E1;">{'Excellent' if health_score >= 85 else ('Good' if health_score >= 70 else 'Needs Attention')}</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with sc2:
        st.markdown("#### Quality Deductions & Factors")
        if deductions:
            for item in deductions:
                st.markdown(f"- ⚠️ **{item}**")
        else:
            st.success("🎉 Perfect score! No missing values, duplicates, or constant columns detected.")
            
    st.markdown("---")
    
    # Detailed Automated Intelligence Findings
    st.markdown("### 📋 Executive Diagnostic Findings")
    findings = []
    
    # 1. Missing data checks
    cols_high_missing = [c for c in df.columns if df[c].isna().mean() > 0.20]
    if cols_high_missing:
        findings.append({
            "Severity": "🔴 Critical",
            "Category": "Data Completeness",
            "Insight": f"Columns with >20% missing values detected: **{', '.join(cols_high_missing)}**.",
            "Action": "Consider imputation or evaluating if these features should be dropped prior to modeling."
        })
    elif df.isna().sum().sum() > 0:
        findings.append({
            "Severity": "🟡 Warning",
            "Category": "Data Completeness",
            "Insight": f"Dataset contains {df.isna().sum().sum()} missing values across {sum(df.isna().sum() > 0)} columns.",
            "Action": "Apply mean/median imputation for numerical columns or mode imputation for categorical."
        })
    else:
        findings.append({
            "Severity": "🟢 Pass",
            "Category": "Data Completeness",
            "Insight": "No missing values found across any columns in this dataset.",
            "Action": "Data completeness is ready for downstream analytics."
        })
        
    # 2. Multicollinearity / Strong Correlation check
    num_cols = col_types["numeric"]
    if len(num_cols) >= 2:
        corr = df[num_cols].corr()
        high_corr_pairs = []
        for i in range(len(num_cols)):
            for j in range(i + 1, len(num_cols)):
                r_val = corr.iloc[i, j]
                if not np.isnan(r_val) and abs(r_val) > 0.85:
                    high_corr_pairs.append(f"{num_cols[i]} & {num_cols[j]} (r = {r_val:.2f})")
                    
        if high_corr_pairs:
            findings.append({
                "Severity": "🟡 Warning",
                "Category": "Multicollinearity",
                "Insight": f"High feature correlations detected (|r| > 0.85): **{', '.join(high_corr_pairs)}**.",
                "Action": "Risk of collinearity in linear models. Consider dimensionality reduction (PCA) or feature removal."
            })
        else:
            findings.append({
                "Severity": "🟢 Pass",
                "Category": "Multicollinearity",
                "Insight": "No extreme pairwise linear correlations (|r| > 0.85) detected.",
                "Action": "Features show distinct linear signals."
            })
            
    # 3. Categorical Cardinality & Imbalance
    for col in col_types["categorical"]:
        s = df[col].dropna()
        if len(s) > 0:
            top_share = s.value_counts(normalize=True).iloc[0]
            if top_share > 0.85 and s.nunique() > 1:
                findings.append({
                    "Severity": "🟡 Warning",
                    "Category": "Class Imbalance",
                    "Insight": f"Column **{col}** is heavily skewed towards one category ({top_share*100:.1f}% '{s.value_counts().index[0]}').",
                    "Action": "Use stratified sampling or balanced metrics (F1-score / PR-AUC) if this is a target."
                })
                
    # 4. Outlier checks
    outlier_heavy_cols = []
    for col in num_cols:
        s = df[col].dropna()
        if len(s) > 10:
            q25, q75 = s.quantile(0.25), s.quantile(0.75)
            iqr = q75 - q25
            outliers = s[(s < q25 - 1.5 * iqr) | (s > q75 + 1.5 * iqr)]
            if len(outliers) / len(s) > 0.05:
                outlier_heavy_cols.append(f"{col} ({len(outliers)/len(s)*100:.1f}%)")
                
    if outlier_heavy_cols:
        findings.append({
            "Severity": "🟡 Warning",
            "Category": "Outlier Prevalence",
            "Insight": f"Notable outlier concentration (>5%) detected in: **{', '.join(outlier_heavy_cols)}**.",
            "Action": "Check the Outliers tab to evaluate whether values are measurement errors or natural long-tail phenomena."
        })
        
    findings_df = pd.DataFrame(findings)
    show_dataframe(findings_df, hide_index=True)
