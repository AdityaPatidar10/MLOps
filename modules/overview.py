"""
Dataset Overview, Profiling & Summary Statistics Module
"""
import pandas as pd
import numpy as np
import streamlit as st
from scipy import stats
from .ui_components import render_kpi_card, show_dataframe

def render_dataset_overview(df: pd.DataFrame, col_types: dict):
    """
    Renders high-level KPIs, interactive data preview, schema table, and statistical summaries.
    """
    # 1. KPI Badges Row
    total_rows, total_cols = df.shape
    total_cells = total_rows * total_cols
    missing_cells = int(df.isna().sum().sum())
    missing_pct = (missing_cells / total_cells * 100) if total_cells > 0 else 0
    duplicate_rows = int(df.duplicated().sum())
    memory_usage_mb = df.memory_usage(deep=True).sum() / (1024 * 1024)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        render_kpi_card("Total Rows", f"{total_rows:,}", "Active data points")
    with col2:
        render_kpi_card("Total Columns", f"{total_cols:,}", f"{len(col_types['numeric'])} Num • {len(col_types['categorical'])} Cat")
    with col3:
        render_kpi_card("Missing Cells", f"{missing_cells:,}", f"{missing_pct:.2f}% of total data")
    with col4:
        render_kpi_card("Duplicate Rows", f"{duplicate_rows:,}", f"{(duplicate_rows/total_rows*100 if total_rows else 0):.1f}% duplicates")
    with col5:
        render_kpi_card("Memory Footprint", f"{memory_usage_mb:.2f} MB", "In-memory utilization")
        
    st.markdown("---")
    
    # 2. Data Preview & Interactive Explorer
    st.markdown("### 📋 Interactive Dataset Explorer")
    preview_col1, preview_col2 = st.columns([3, 1])
    with preview_col1:
        cols_to_show = st.multiselect(
            "Select columns to display:",
            options=list(df.columns),
            default=list(df.columns)[:12]
        )
    with preview_col2:
        rows_to_display = st.selectbox(
            "Display Rows:",
            options=[10, 25, 50, 100, "All"],
            index=0
        )
    
    display_df = df[cols_to_show] if cols_to_show else df
    if rows_to_display != "All":
        display_df = display_df.head(int(rows_to_display))
        
    show_dataframe(display_df)
    
    # Download option
    csv_bytes = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Current Data (CSV)",
        data=csv_bytes,
        file_name="dataset_export.csv",
        mime="text/csv"
    )
    
    st.markdown("---")
    
    # 3. Column Attributes & Health Breakdown
    st.markdown("### 🧬 Column Attributes & Data Completeness")
    schema_records = []
    for col in df.columns:
        s = df[col]
        null_count = int(s.isna().sum())
        null_pct = (null_count / total_rows * 100) if total_rows > 0 else 0
        nunique = int(s.nunique(dropna=True))
        
        # Inferred type
        if col in col_types['numeric']:
            type_label = "🔢 Numeric"
        elif col in col_types['categorical']:
            type_label = "🔤 Categorical"
        elif col in col_types['boolean']:
            type_label = "⚖️ Boolean"
        elif col in col_types['datetime']:
            type_label = "📅 Datetime"
        elif col in col_types['id_like']:
            type_label = "🔑 Unique ID"
        else:
            type_label = str(s.dtype)
            
        first_valid = s.dropna().iloc[0] if s.dropna().shape[0] > 0 else "None"
        
        schema_records.append({
            "Column": col,
            "Detected Type": type_label,
            "Non-Null Count": total_rows - null_count,
            "Missing Count": null_count,
            "Missing %": f"{null_pct:.1f}%",
            "Completeness": round(100 - null_pct, 1),
            "Distinct Values": nunique,
            "Distinct Ratio": f"{(nunique / total_rows * 100):.1f}%" if total_rows > 0 else "0%",
            "Sample Value": str(first_valid)[:30]
        })
        
    schema_df = pd.DataFrame(schema_records)
    show_dataframe(
        schema_df,
        column_config={
            "Completeness": st.column_config.ProgressColumn(
                "Data Completeness %",
                help="Percentage of non-missing values",
                format="%d%%",
                min_value=0,
                max_value=100
            )
        },
        hide_index=True
    )
    
    st.markdown("---")
    
    # 4. Statistical Summaries
    st.markdown("### 📊 Descriptive Statistics")
    tab_num, tab_cat = st.tabs(["🔢 Numerical Attributes Summary", "🔤 Categorical Attributes Summary"])
    
    with tab_num:
        if col_types["numeric"]:
            num_df = df[col_types["numeric"]]
            desc_df = num_df.describe().T
            
            # Add extra statistical indicators (IQR, Skewness, Kurtosis)
            desc_df["IQR"] = desc_df["75%"] - desc_df["25%"]
            desc_df["Skewness"] = [float(stats.skew(num_df[col].dropna())) if num_df[col].dropna().nunique() > 1 else 0 for col in num_df.columns]
            desc_df["Kurtosis"] = [float(stats.kurtosis(num_df[col].dropna())) if num_df[col].dropna().nunique() > 1 else 0 for col in num_df.columns]
            desc_df["Zeros Count"] = [(num_df[col] == 0).sum() for col in num_df.columns]
            
            # Format nicely
            show_dataframe(
                desc_df.style.format("{:.2f}", subset=["mean", "std", "min", "25%", "50%", "75%", "max", "IQR", "Skewness", "Kurtosis"])
            )
        else:
            st.info("No numerical columns available in this dataset.")
            
    with tab_cat:
        cat_candidates = col_types["categorical"] + col_types["id_like"]
        if cat_candidates:
            cat_df = df[cat_candidates]
            cat_summary = []
            for col in cat_candidates:
                s = cat_df[col].dropna()
                val_counts = s.value_counts()
                top_val = val_counts.index[0] if len(val_counts) > 0 else "N/A"
                top_freq = val_counts.iloc[0] if len(val_counts) > 0 else 0
                top_pct = (top_freq / len(s) * 100) if len(s) > 0 else 0
                
                cat_summary.append({
                    "Column": col,
                    "Total Count": len(s),
                    "Distinct Values": s.nunique(),
                    "Top Category (Mode)": str(top_val),
                    "Top Category Count": top_freq,
                    "Top Category %": f"{top_pct:.1f}%",
                    "Missing Values": df[col].isna().sum()
                })
            show_dataframe(pd.DataFrame(cat_summary), hide_index=True)
        else:
            st.info("No categorical columns detected in this dataset.")
