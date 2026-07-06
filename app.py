import streamlit as st
import polars as pl
import plotly.express as px
import os

# --- Page Configuration and Aesthetics ---
st.set_page_config(page_title="Amazon Musical Instruments Dashboard", layout="wide", page_icon="🎸")

st.markdown("""
<style>
    /* Custom Styling for a premium look */
    .stButton>button {
        background: linear-gradient(90deg, #4b6cb7 0%, #182848 100%);
        color: white;
        border-radius: 8px;
        padding: 10px 24px;
        border: none;
        transition: 0.3s;
        width: 100%;
        font-weight: bold;
    }
    .stButton>button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    .main-title {
        text-align: center;
        background: -webkit-linear-gradient(#4b6cb7, #182848);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 2rem;
        font-size: 3rem;
        font-weight: 800;
    }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">Amazon Musical Instruments Analysis</div>', unsafe_allow_html=True)

# --- Data Loading ---
@st.cache_data
def load_data():
    file_path = "Filtered_meta_Musical_Instruments_cleaned.parquet"
    if os.path.exists(file_path):
        return pl.read_parquet(file_path)
    return None

df = load_data()

if df is None:
    st.error("Parquet file not found. Please ensure 'Filtered_meta_Musical_Instruments_cleaned.parquet' is in the same directory.")
else:
    # --- Layout & Controls ---
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        analyse_col = st.selectbox("Analyse", ["categories", "store"])
        
    with col2:
        param_col = st.selectbox("Parameter", ["price", "rating_number"])
        
    with col3:
        st.write("") # Spacing
        st.write("") # Spacing
        submit = st.button("Submit")
        
    st.divider()

    # --- Analysis Logic ---
    if submit:
        with st.spinner("Analyzing data..."):
            if analyse_col == "categories":
                target_instruments = [
    "violin", "flute", "piano", "keyboard", 
    "cello", "drumstick", "guitar", "ukulele","saxophone","microphone","headphones","chin rest","speakers"
]
                
                # Explode the categories array so each row has a single category string
                df_exploded = df.explode("categories")
                
                # Create regex pattern for case-insensitive match (e.g. (?i)violin|flute|...)
                pattern = f"(?i){'|'.join(target_instruments)}"
                
                # Filter to only include categories matching our target instruments
                df_filtered = df_exploded.filter(
                    pl.col("categories").is_not_null() & 
                    pl.col("categories").str.contains(pattern)
                )
                
                # Group by the category, sum the parameter, and get Top 10
                agg_df = df_filtered.group_by("categories").agg(
                    pl.col(param_col).sum().alias(f"Total_{param_col}")
                ).sort(f"Total_{param_col}", descending=True).head(10)
                
                if agg_df.height == 0:
                    st.warning("No data found for the selected instruments.")
                else:
                    # Plot using Plotly for a beautiful interactive chart
                    fig = px.bar(
                        agg_df.to_pandas(), 
                        x="categories", 
                        y=f"Total_{param_col}",
                        title=f"Top 10 Categories by {param_col.replace('_', ' ').title()}",
                        color=f"Total_{param_col}",
                        color_continuous_scale="Viridis",
                        template="plotly_dark"
                    )
                    fig.update_layout(xaxis_title="Category", yaxis_title=f"Total {param_col.replace('_', ' ').title()}")
                    st.plotly_chart(fig, use_container_width=True)
                    
            elif analyse_col == "store":
                # Group by store, sum the parameter, and get Top 10
                agg_df = df.filter(pl.col("store").is_not_null()).group_by("store").agg(
                    pl.col(param_col).sum().alias(f"Total_{param_col}")
                ).sort(f"Total_{param_col}", descending=True).head(10)
                
                fig = px.bar(
                    agg_df.to_pandas(), 
                    x="store", 
                    y=f"Total_{param_col}",
                    title=f"Top 10 Stores by {param_col.replace('_', ' ').title()}",
                    color=f"Total_{param_col}",
                    color_continuous_scale="Plasma",
                    template="plotly_dark"
                )
                fig.update_layout(xaxis_title="Store", yaxis_title=f"Total {param_col.replace('_', ' ').title()}")
                st.plotly_chart(fig, use_container_width=True)
