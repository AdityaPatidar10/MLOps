"""
Univariate Distributions Visualization Module
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats
from .ui_components import get_plotly_layout_defaults, show_plotly

def render_distributions(df: pd.DataFrame, col_types: dict, selected_palette: str = "Cyber Indigo"):
    """
    Renders modern interactive distribution charts for numerical and categorical variables.
    """
    layout_defaults = get_plotly_layout_defaults(selected_palette)
    colors = layout_defaults["colorway"]
    
    dist_tabs = st.tabs(["🔢 Numerical Distributions", "🔤 Categorical Distributions"])
    
    # ---------------- NUMERICAL DISTRIBUTIONS ----------------
    with dist_tabs[0]:
        num_cols = col_types["numeric"]
        if not num_cols:
            st.info("No numerical columns found to visualize.")
            return
            
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            selected_num = st.selectbox("Select Numerical Feature:", options=num_cols, key="dist_num_select")
        with c2:
            marginal_type = st.selectbox("Marginal Plot:", options=["box", "violin", "rug", "none"], index=0, key="dist_marginal")
        with c3:
            bins_count = st.slider("Number of Bins:", min_value=10, max_value=100, value=30, step=5, key="dist_bins")
            
        series = df[selected_num].dropna()
        if len(series) > 1:
            # Stats metrics row
            m1, m2, m3, m4, m5 = st.columns(5)
            mean_val = series.mean()
            median_val = series.median()
            std_val = series.std()
            skew_val = stats.skew(series)
            kurt_val = stats.kurtosis(series)
            
            m1.metric("Mean", f"{mean_val:.2f}")
            m2.metric("Median", f"{median_val:.2f}")
            m3.metric("Std Dev", f"{std_val:.2f}")
            m4.metric("Skewness", f"{skew_val:.2f}", help="> 0: right-skewed, < 0: left-skewed")
            m5.metric("Kurtosis", f"{kurt_val:.2f}", help="Tailedness indicator")
            
            # Interactive Histogram with marginal box/violin
            marginal_arg = None if marginal_type == "none" else marginal_type
            fig = px.histogram(
                df,
                x=selected_num,
                nbins=bins_count,
                marginal=marginal_arg,
                title=f"Distribution Profile of {selected_num}",
                color_discrete_sequence=[colors[0]],
                opacity=0.85
            )
            
            # Add Mean and Median vertical reference lines
            fig.add_vline(x=mean_val, line_dash="dash", line_color="#F59E0B", annotation_text="Mean", annotation_position="top left")
            fig.add_vline(x=median_val, line_dash="dot", line_color="#10B981", annotation_text="Median", annotation_position="top right")
            
            fig.update_layout(
                **layout_defaults,
                bargap=0.08,
                xaxis_title=selected_num,
                yaxis_title="Frequency",
                showlegend=False
            )
            show_plotly(fig)
            
            # Boxplot & ECDF side by side
            st.markdown("#### Detailed Spread & Cumulative Probability")
            sub_col1, sub_col2 = st.columns(2)
            
            with sub_col1:
                fig_box = px.box(
                    df,
                    y=selected_num,
                    points="all",
                    title=f"Box & Points Distribution: {selected_num}",
                    color_discrete_sequence=[colors[1]]
                )
                fig_box.update_layout(**layout_defaults)
                show_plotly(fig_box)
                
            with sub_col2:
                fig_ecdf = px.ecdf(
                    df,
                    x=selected_num,
                    title=f"Empirical Cumulative Distribution (ECDF): {selected_num}",
                    color_discrete_sequence=[colors[2]]
                )
                fig_ecdf.update_layout(**layout_defaults)
                show_plotly(fig_ecdf)
        else:
            st.warning("Insufficient non-null values to plot.")

    # ---------------- CATEGORICAL DISTRIBUTIONS ----------------
    with dist_tabs[1]:
        cat_cols = col_types["categorical"] + col_types["boolean"]
        if not cat_cols:
            st.info("No categorical columns found to visualize.")
            return
            
        col_c1, col_c2 = st.columns([2, 1])
        with col_c1:
            selected_cat = st.selectbox("Select Categorical Feature:", options=cat_cols, key="dist_cat_select")
        with col_c2:
            max_categories = st.slider("Top N Categories to Display:", min_value=5, max_value=30, value=15, key="dist_top_n")
            
        cat_counts = df[selected_cat].value_counts(dropna=False).reset_index()
        cat_counts.columns = [selected_cat, 'Count']
        cat_counts[selected_cat] = cat_counts[selected_cat].fillna("(Missing)")
        cat_counts['Percentage'] = (cat_counts['Count'] / len(df) * 100).round(1)
        
        display_counts = cat_counts.head(max_categories)
        
        # Donut Chart and Bar Chart side by side
        cat_chart_col1, cat_chart_col2 = st.columns(2)
        
        with cat_chart_col1:
            fig_donut = px.pie(
                display_counts,
                names=selected_cat,
                values='Count',
                hole=0.55,
                title=f"Category Share: {selected_cat}",
                color_discrete_sequence=colors
            )
            fig_donut.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hoverinfo='label+value+percent'
            )
            fig_donut.update_layout(**layout_defaults)
            show_plotly(fig_donut)
            
        with cat_chart_col2:
            fig_bar = px.bar(
                display_counts,
                x='Count',
                y=selected_cat,
                orientation='h',
                text='Percentage',
                title=f"Frequencies: {selected_cat}",
                color='Count',
                color_continuous_scale=px.colors.sequential.Viridis
            )
            fig_bar.update_traces(texttemplate='%{text}%', textposition='outside')
            fig_bar.update_layout(**layout_defaults, yaxis={'categoryorder':'total ascending'})
            show_plotly(fig_bar)
            
        # Treemap
        if len(display_counts) > 2:
            st.markdown("#### Hierarchical Space (Treemap)")
            fig_tree = px.treemap(
                display_counts,
                path=[selected_cat],
                values='Count',
                color='Count',
                color_continuous_scale=px.colors.sequential.Blues,
                title=f"Treemap: {selected_cat}"
            )
            fig_tree.update_layout(**layout_defaults)
            show_plotly(fig_tree)
