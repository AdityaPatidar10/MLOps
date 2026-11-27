"""
NexusEDA: Modern Interactive Exploratory Data Analysis Web Application
Built with Streamlit & Plotly
"""
import os
import sys
import subprocess

# Auto-launch with streamlit when invoked directly via `python app.py`
from streamlit.runtime import exists
if __name__ == "__main__" and not exists():
    subprocess.run([sys.executable, "-m", "streamlit", "run", __file__] + sys.argv[1:])
    sys.exit(0)

import streamlit as st
import pandas as pd

from modules.ui_components import (
    apply_custom_css,
    render_hero_banner,
    PALETTES
)
from modules.data_loader import (
    load_csv_data,
    categorize_columns,
    apply_sidebar_filters
)
from modules.overview import render_dataset_overview
from modules.distributions import render_distributions
from modules.correlations import render_correlations
from modules.outliers import render_outliers
from modules.custom_builder import render_custom_builder
from modules.insights import render_insights

# Configure Streamlit page layout
st.set_page_config(
    page_title="NexusEDA • Modern Data Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply sleek styling
apply_custom_css()

# Sample data path
SAMPLE_DATA_PATH = os.path.join(os.path.dirname(__file__), "data", "synthetic_student_support.csv")

def main():
    # Render hero banner
    render_hero_banner()
    
    # ---------------- SIDEBAR CONFIGURATION ----------------
    st.sidebar.markdown("## 📁 Dataset Ingestion")
    
    uploaded_file = st.sidebar.file_uploader(
        "Upload your CSV file:",
        type=["csv"],
        help="Upload any standard comma, tab, or semicolon-delimited CSV."
    )
    
    use_sample = False
    if uploaded_file is None:
        if os.path.exists(SAMPLE_DATA_PATH):
            st.sidebar.markdown("**— OR —**")
            use_sample = st.sidebar.checkbox(
                "Use Sample Dataset (Student Support)",
                value=True,
                help="Test the app instantly using the included sample student dataset."
            )
            
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 🎨 Visual Theme")
    selected_palette = st.sidebar.selectbox(
        "Chart Color Palette:",
        options=list(PALETTES.keys()),
        index=0
    )
    
    # Load dataset
    raw_df = None
    source_name = ""
    
    if uploaded_file is not None:
        try:
            with st.spinner("Analyzing uploaded CSV..."):
                raw_df = load_csv_data(uploaded_file)
                source_name = uploaded_file.name
        except Exception as e:
            st.error(f"Error parsing uploaded file: {str(e)}")
            return
    elif use_sample and os.path.exists(SAMPLE_DATA_PATH):
        try:
            raw_df = load_csv_data(SAMPLE_DATA_PATH)
            source_name = "synthetic_student_support.csv (Sample)"
        except Exception as e:
            st.error(f"Error reading sample dataset: {str(e)}")
            return
            
    # When no data is selected
    if raw_df is None or raw_df.empty:
        st.info("👋 Welcome! Please upload a CSV file in the sidebar or check 'Use Sample Dataset' to begin your analysis.")
        st.markdown(
            """
            ### What NexusEDA provides:
            - **⚡ Instant Profiling**: Automatic schema inference, missingness diagnosis, and memory footprint.
            - **📊 Rich Interactive Visuals**: Plotly distributions with KDE, violin plots, and donut charts.
            - **🔥 Bivariate & Multivariate Studio**: Pearson/Spearman correlation heatmaps, pairwise regression scatter plots.
            - **🔍 Anomaly & Outlier Studio**: Automated IQR and Z-Score outlier isolation.
            - **🎨 No-Code Chart Studio**: Build custom plots with facets, custom colors, and one-click export.
            - **💡 Automated Health Diagnostics**: Automated health score and data readiness alerts.
            """
        )
        return

    # Categorize columns
    col_types = categorize_columns(raw_df)
    
    # Sidebar Live Data Slicing
    active_df = apply_sidebar_filters(raw_df, col_types)
    
    st.sidebar.markdown("---")
    st.sidebar.caption(f"📁 Active Source: **{source_name}**")
    
    # ---------------- MAIN APPLICATION TABS ----------------
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📋 Overview & Profiling",
        "📊 Univariate Distributions",
        "🔗 Correlations & Relationships",
        "⚠️ Outliers & Data Quality",
        "🎨 Custom Visual Studio",
        "💡 Automated Insights"
    ])
    
    with tab1:
        render_dataset_overview(active_df, col_types)
        
    with tab2:
        render_distributions(active_df, col_types, selected_palette)
        
    with tab3:
        render_correlations(active_df, col_types, selected_palette)
        
    with tab4:
        render_outliers(active_df, col_types, selected_palette)
        
    with tab5:
        render_custom_builder(active_df, col_types, selected_palette)
        
    with tab6:
        render_insights(active_df, col_types)

if __name__ == "__main__":
    main()
