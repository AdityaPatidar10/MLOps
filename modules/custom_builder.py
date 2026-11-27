"""
Custom Visual Studio / No-Code Chart Sandbox Module
"""
import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st
from .ui_components import get_plotly_layout_defaults, show_plotly

def render_custom_builder(df: pd.DataFrame, col_types: dict, selected_palette: str = "Cyber Indigo"):
    """
    Empowers users to build, customize, and export any interactive chart dynamically.
    """
    layout_defaults = get_plotly_layout_defaults(selected_palette)
    colors = layout_defaults["colorway"]
    all_cols = list(df.columns)
    num_cols = col_types["numeric"]
    cat_cols = col_types["categorical"] + col_types["boolean"]
    
    st.markdown("### 🎨 Custom Visualization Studio")
    st.caption("Design, configure, and inspect any chart configuration interactively.")
    
    col_type_choice, col_title = st.columns([1, 2])
    with col_type_choice:
        chart_type = st.selectbox(
            "Chart Type:",
            options=[
                "Scatter Plot",
                "Line Chart",
                "Bar Chart",
                "Box Plot",
                "Violin Plot",
                "Histogram",
                "2D Density Heatmap",
                "Pie / Donut Chart",
                "Treemap"
            ]
        )
    with col_title:
        custom_title = st.text_input("Chart Title:", value=f"Custom {chart_type}")
        
    cfg_c1, cfg_c2, cfg_c3, cfg_c4 = st.columns(4)
    
    # Dynamic axis configuration depending on chart type
    with cfg_c1:
        if chart_type in ["Pie / Donut Chart", "Treemap"]:
            x_col = st.selectbox("Category Column:", options=cat_cols if cat_cols else all_cols)
        else:
            x_col = st.selectbox("X-Axis Feature:", options=all_cols)
            
    with cfg_c2:
        if chart_type in ["Histogram"]:
            y_col = None
            st.caption("Y-Axis automatically computed as Count/Density")
        elif chart_type in ["Pie / Donut Chart", "Treemap"]:
            y_col = st.selectbox("Values Metric (Optional):", options=["(Count)"] + num_cols)
        else:
            y_col = st.selectbox("Y-Axis Feature:", options=all_cols, index=1 if len(all_cols) > 1 else 0)
            
    with cfg_c3:
        color_choices = ["None"] + all_cols
        color_col = st.selectbox("Color / Group By:", options=color_choices, index=0)
        
    with cfg_c4:
        facet_choices = ["None"] + cat_cols
        facet_col = st.selectbox("Facet Subplots By:", options=facet_choices, index=0)
        
    # Extra modifiers
    mod_c1, mod_c2, mod_c3 = st.columns(3)
    with mod_c1:
        log_x = st.checkbox("Log scale X-axis", value=False)
    with mod_c2:
        log_y = st.checkbox("Log scale Y-axis", value=False)
    with mod_c3:
        chart_height = st.slider("Plot Height (px):", min_value=350, max_value=800, value=500, step=50)
        
    # Build chart
    color_arg = None if color_col == "None" else color_col
    facet_arg = None if facet_col == "None" else facet_col
    
    try:
        if chart_type == "Scatter Plot":
            fig = px.scatter(
                df, x=x_col, y=y_col, color=color_arg, facet_col=facet_arg,
                log_x=log_x, log_y=log_y, title=custom_title,
                color_discrete_sequence=colors
            )
        elif chart_type == "Line Chart":
            fig = px.line(
                df, x=x_col, y=y_col, color=color_arg, facet_col=facet_arg,
                log_x=log_x, log_y=log_y, title=custom_title,
                color_discrete_sequence=colors
            )
        elif chart_type == "Bar Chart":
            fig = px.bar(
                df, x=x_col, y=y_col, color=color_arg, facet_col=facet_arg,
                log_x=log_x, log_y=log_y, title=custom_title,
                color_discrete_sequence=colors
            )
        elif chart_type == "Box Plot":
            fig = px.box(
                df, x=x_col, y=y_col, color=color_arg, facet_col=facet_arg,
                log_y=log_y, title=custom_title, points="outliers",
                color_discrete_sequence=colors
            )
        elif chart_type == "Violin Plot":
            fig = px.violin(
                df, x=x_col, y=y_col, color=color_arg, facet_col=facet_arg,
                box=True, points="outliers", log_y=log_y, title=custom_title,
                color_discrete_sequence=colors
            )
        elif chart_type == "Histogram":
            fig = px.histogram(
                df, x=x_col, color=color_arg, facet_col=facet_arg,
                log_x=log_x, log_y=log_y, title=custom_title,
                color_discrete_sequence=colors, barmode="overlay", opacity=0.75
            )
        elif chart_type == "2D Density Heatmap":
            fig = px.density_heatmap(
                df, x=x_col, y=y_col, facet_col=facet_arg,
                title=custom_title, color_continuous_scale="Viridis"
            )
        elif chart_type == "Pie / Donut Chart":
            values_arg = None if y_col == "(Count)" else y_col
            fig = px.pie(
                df, names=x_col, values=values_arg, hole=0.45,
                title=custom_title, color_discrete_sequence=colors
            )
            fig.update_traces(textposition='inside', textinfo='percent+label')
        elif chart_type == "Treemap":
            values_arg = None if y_col == "(Count)" else y_col
            path_cols = [x_col]
            if color_arg and color_arg != x_col and color_arg in cat_cols:
                path_cols.append(color_arg)
            fig = px.treemap(
                df, path=path_cols, values=values_arg,
                title=custom_title, color_discrete_sequence=colors
            )

        fig.update_layout(**layout_defaults, height=chart_height)
        show_plotly(fig)
    except Exception as e:
        st.error(f"Could not render chart with selected configurations: {str(e)}")
