"""
Data Loader and Preprocessing Module for Streamlit EDA App
"""
import io
import csv
import pandas as pd
import numpy as np
import streamlit as st

@st.cache_data(show_spinner=False)
def load_csv_data(uploaded_file_or_path):
    """
    Robust CSV loader that handles various encodings, delimiters, and missing values.
    Accepts either an uploaded file buffer or a file path string.
    """
    encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
    content = None
    
    if isinstance(uploaded_file_or_path, str):
        with open(uploaded_file_or_path, 'rb') as f:
            content = f.read()
    else:
        content = uploaded_file_or_path.getvalue()
        
    for enc in encodings:
        try:
            text_sample = content[:4096].decode(enc)
            # Detect separator
            try:
                dialect = csv.Sniffer().sniff(text_sample, delimiters=',;\t|')
                sep = dialect.delimiter
            except Exception:
                sep = ','
            
            df = pd.read_csv(
                io.BytesIO(content),
                encoding=enc,
                sep=sep,
                na_values=['', 'NA', 'N/A', 'null', 'NULL', 'None', 'NaN', '?', '-']
            )
            return df
        except UnicodeDecodeError:
            continue
        except Exception as e:
            # Fallback to standard read_csv
            try:
                return pd.read_csv(io.BytesIO(content))
            except Exception:
                raise e

    raise ValueError("Could not decode the CSV file using standard encodings (UTF-8, Latin-1, CP1252).")

def categorize_columns(df: pd.DataFrame):
    """
    Classifies DataFrame columns into numerical, categorical, datetime, boolean, and ID-like.
    """
    numeric_cols = []
    categorical_cols = []
    datetime_cols = []
    bool_cols = []
    id_cols = []
    
    total_rows = len(df)
    
    for col in df.columns:
        col_series = df[col]
        nunique = col_series.nunique(dropna=True)
        dtype = col_series.dtype
        
        # Check boolean
        if pd.api.types.is_bool_dtype(dtype) or (nunique == 2 and set(col_series.dropna().unique()).issubset({0, 1, '0', '1', 'True', 'False', 'true', 'false'})):
            bool_cols.append(col)
        # Check datetime
        elif pd.api.types.is_datetime64_any_dtype(dtype):
            datetime_cols.append(col)
        # Check numeric
        elif pd.api.types.is_numeric_dtype(dtype):
            # Check if it acts like a record ID (all unique integers starting from 1 or 0)
            if nunique == total_rows and total_rows > 20 and ('id' in str(col).lower() or 'index' in str(col).lower()):
                id_cols.append(col)
            else:
                numeric_cols.append(col)
        else:
            # Check if column could be parsed as datetime
            if total_rows > 0 and col_series.dropna().astype(str).str.contains(r'^\d{4}[-/]\d{1,2}[-/]\d{1,2}').mean() > 0.8:
                try:
                    pd.to_datetime(col_series.dropna().iloc[:20])
                    datetime_cols.append(col)
                    continue
                except Exception:
                    pass
            
            # String / Object
            if nunique == total_rows and total_rows > 20 and ('id' in str(col).lower() or 'code' in str(col).lower()):
                id_cols.append(col)
            elif nunique < 50:
                categorical_cols.append(col)
            else:
                categorical_cols.append(col)
                
    return {
        "numeric": numeric_cols,
        "categorical": categorical_cols,
        "datetime": datetime_cols,
        "boolean": bool_cols,
        "id_like": id_cols
    }

def apply_sidebar_filters(df: pd.DataFrame, col_types: dict):
    """
    Renders sidebar filters for users to dynamically slice and dice their data.
    """
    st.sidebar.markdown("### 🔍 Live Data Slicing")
    enable_filter = st.sidebar.checkbox("Enable Dynamic Filters", value=False)
    
    if not enable_filter:
        return df
    
    filtered_df = df.copy()
    filter_cols = st.sidebar.multiselect(
        "Select columns to filter by:",
        options=list(df.columns),
        default=col_types["categorical"][:2] if col_types["categorical"] else []
    )
    
    for col in filter_cols:
        if col in col_types["numeric"]:
            min_val = float(df[col].min()) if not np.isnan(df[col].min()) else 0.0
            max_val = float(df[col].max()) if not np.isnan(df[col].max()) else 1.0
            if min_val < max_val:
                selected_range = st.sidebar.slider(
                    f"Range for {col}",
                    min_value=min_val,
                    max_value=max_val,
                    value=(min_val, max_val),
                    key=f"filter_num_{col}"
                )
                filtered_df = filtered_df[(filtered_df[col] >= selected_range[0]) & (filtered_df[col] <= selected_range[1])]
        else:
            unique_vals = list(df[col].dropna().unique())
            if len(unique_vals) <= 100:
                selected_vals = st.sidebar.multiselect(
                    f"Values for {col}",
                    options=unique_vals,
                    default=unique_vals,
                    key=f"filter_cat_{col}"
                )
                filtered_df = filtered_df[filtered_df[col].isin(selected_vals)]
                
    st.sidebar.caption(f"Filtered Rows: **{len(filtered_df):,}** / **{len(df):,}** ({len(filtered_df)/len(df)*100:.1f}%)")
    return filtered_df
