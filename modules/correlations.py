"""
Correlation Matrix & Bivariate/Multivariate Relationships Module
"""
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.figure_factory as ff
import streamlit as st
from .ui_components import get_plotly_layout_defaults, show_plotly, show_dataframe

def render_correlations(df: pd.DataFrame, col_types: dict, selected_palette: str = "Cyber Indigo"):
    """
    Renders correlation matrices, top-correlated pairs, and bivariate scatter exploratory studios.
    """
    layout_defaults = get_plotly_layout_defaults(selected_palette)
    colors = layout_defaults["colorway"]
    num_cols = col_types["numeric"]
    
    if len(num_cols) < 2:
        st.info("At least two numerical columns are required for correlation analysis.")
        return
        
    rel_tabs = st.tabs(["🔥 Correlation Matrix", "🎯 Bivariate Scatter Studio", "🌊 2D Density Heatmap"])
    
    # ---------------- TAB 1: CORRELATION MATRIX ----------------
    with rel_tabs[0]:
        c1, c2, c3 = st.columns([1.5, 1.5, 1])
        with c1:
            corr_method = st.selectbox("Correlation Method:", options=["pearson", "spearman", "kendall"], index=0)
        with c2:
            colorscale = st.selectbox("Color Palette:", options=["RdBu_r", "Viridis", "Inferno", "Magma", "Blues"], index=0)
        with c3:
            threshold = st.slider("Correlation Filter (|r| ≥):", min_value=0.0, max_value=0.9, value=0.0, step=0.05)
            
        corr_matrix = df[num_cols].corr(method=corr_method).round(2)
        
        # Apply threshold filter mask if requested
        display_corr = corr_matrix.copy()
        if threshold > 0.0:
            display_corr = display_corr.mask(np.abs(display_corr) < threshold)
            
        fig_corr = px.imshow(
            display_corr,
            text_auto=True,
            aspect="auto",
            color_continuous_scale=colorscale,
            zmin=-1,
            zmax=1,
            title=f"{corr_method.capitalize()} Correlation Heatmap"
        )
        fig_corr.update_layout(**layout_defaults)
        show_plotly(fig_corr)
        
        # Ranked Correlated Pairs
        st.markdown("#### 🏆 Top Correlated Pairs")
        pairs = []
        for i in range(len(num_cols)):
            for j in range(i + 1, len(num_cols)):
                col_a = num_cols[i]
                col_b = num_cols[j]
                val = corr_matrix.loc[col_a, col_b]
                if not np.isnan(val):
                    pairs.append({
                        "Feature A": col_a,
                        "Feature B": col_b,
                        "Correlation (r)": float(val),
                        "Absolute |r|": abs(float(val)),
                        "Relationship Type": "Positive" if val > 0 else "Negative"
                    })
                    
        if pairs:
            pairs_df = pd.DataFrame(pairs).sort_values(by="Absolute |r|", ascending=False)
            show_dataframe(
                pairs_df[["Feature A", "Feature B", "Correlation (r)", "Relationship Type"]].head(10),
                hide_index=True
            )
        else:
            st.caption("No pairs calculated.")

    # ---------------- TAB 2: BIVARIATE SCATTER STUDIO ----------------
    with rel_tabs[1]:
        s_c1, s_c2, s_c3, s_c4 = st.columns(4)
        with s_c1:
            x_axis = st.selectbox("X-Axis Feature:", options=num_cols, index=0, key="scatter_x")
        with s_c2:
            default_y_idx = 1 if len(num_cols) > 1 else 0
            y_axis = st.selectbox("Y-Axis Feature:", options=num_cols, index=default_y_idx, key="scatter_y")
        with s_c3:
            color_options = ["None"] + col_types["categorical"] + col_types["boolean"] + num_cols
            color_col = st.selectbox("Color By (Hue):", options=color_options, index=0, key="scatter_color")
        with s_c4:
            marginal_choice = st.selectbox("Marginal Plots:", options=["none", "histogram", "box", "violin"], index=1, key="scatter_marginal")
            
        s_opt1, s_opt2 = st.columns(2)
        with s_opt1:
            add_trendline = st.checkbox("Add OLS Linear Regression Trendline", value=True)
        with s_opt2:
            size_options = ["None"] + num_cols
            size_col = st.selectbox("Size By:", options=size_options, index=0, key="scatter_size")
            
        color_arg = None if color_col == "None" else color_col
        size_arg = None if size_col == "None" else size_col
        marginal_x_arg = None if marginal_choice == "none" else marginal_choice
        marginal_y_arg = None if marginal_choice == "none" else marginal_choice
        trendline_arg = "ols" if add_trendline else None
        
        try:
            fig_scatter = px.scatter(
                df,
                x=x_axis,
                y=y_axis,
                color=color_arg,
                size=size_arg,
                marginal_x=marginal_x_arg,
                marginal_y=marginal_y_arg,
                trendline=trendline_arg,
                color_discrete_sequence=colors,
                title=f"{x_axis} vs {y_axis} Exploration",
                opacity=0.8
            )
            fig_scatter.update_layout(**layout_defaults)
            show_plotly(fig_scatter)
        except Exception as e:
            st.error(f"Error rendering scatter plot: {str(e)}")

    # ---------------- TAB 3: 2D DENSITY HEATMAP ----------------
    with rel_tabs[2]:
        d_c1, d_c2, d_c3 = st.columns(3)
        with d_c1:
            dense_x = st.selectbox("Density X-Axis:", options=num_cols, index=0, key="density_x")
        with d_c2:
            default_dy = 1 if len(num_cols) > 1 else 0
            dense_y = st.selectbox("Density Y-Axis:", options=num_cols, index=default_dy, key="density_y")
        with d_c3:
            nbins_dense = st.slider("Density Grid Resolution:", min_value=10, max_value=50, value=25, key="density_nbins")
            
        fig_density = px.density_heatmap(
            df,
            x=dense_x,
            y=dense_y,
            nbinsx=nbins_dense,
            nbinsy=nbins_dense,
            color_continuous_scale="Viridis",
            title=f"2D Density Bivariate Heatmap: {dense_x} vs {dense_y}"
        )
        fig_density.update_layout(**layout_defaults)
        show_plotly(fig_density)
