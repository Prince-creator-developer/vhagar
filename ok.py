import streamlit as st
import pandas as pd
import numpy as np

# 1. Page Configuration
st.set_page_config(page_title="Interactive Dashboard Table", layout="wide")
st.title("📊 Sales & Performance Dashboard")

# 2. Sample Data (Replace this with pd.read_csv("your_data.csv"))
@st.cache_data
def load_data():
    np.random.seed(42)
    return pd.DataFrame({
        "Product": ["Cloud CRM", "AI Analytics", "Cyber Shield", "Data Sync", "DevOps Pro", "AutoFlow"],
        "Category": ["Software", "AI/ML", "Security", "Infrastructure", "Software", "AI/ML"],
        "Status": ["Active", "Active", "Review", "Active", "Paused", "Active"],
        "Revenue ($)": [125000, 240000, 95000, 180000, 62000, 310000],
        "Target Completion": [0.85, 0.96, 0.62, 0.78, 0.45, 1.00],
        "Monthly Trend": [
            [12, 18, 22, 25, 30, 35],
            [30, 42, 38, 50, 65, 80],
            [20, 19, 18, 15, 16, 14],
            [25, 28, 30, 34, 36, 40],
            [15, 14, 12, 10, 11, 9],
            [40, 55, 70, 85, 95, 110],
        ]
    })

df = load_data()

# 3. Interactive Sidebar Filters
st.sidebar.header("Filter Options")
selected_categories = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)

search_query = st.sidebar.text_input("Search Product Name", "")

# Apply filters
filtered_df = df[df["Category"].isin(selected_categories)]
if search_query:
    filtered_df = filtered_df[filtered_df["Product"].str.contains(search_query, case=False)]

# 4. Top-Level KPI Metrics
col1, col2, col3 = st.columns(3)
col1.metric("Total Revenue", f"${filtered_df['Revenue ($)'].sum():,.0f}")
col2.metric("Avg Target Completion", f"{filtered_df['Target Completion'].mean() * 100:.1f}%")
col3.metric("Products Shown", len(filtered_df))

st.divider()

# 5. Enhanced Interactive Table
st.subheader("Interactive Data Grid")
st.caption("Click any column header to sort, hover over the top-right of the table to search or download as CSV.")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "Product": st.column_config.TextColumn("Product Name", width="medium"),
        "Revenue ($)": st.column_config.NumberColumn(
            "Total Revenue",
            format="$%d",
        ),
        "Target Completion": st.column_config.ProgressColumn(
            "Goal Progress",
            help="Percentage of quarterly target achieved",
            format="%.0f%%",
            min_value=0,
            max_value=1,
        ),
        "Monthly Trend": st.column_config.LineChartColumn(
            "6-Month Trend",
            y_min=0,
            y_max=120,
        ),
    }
)
