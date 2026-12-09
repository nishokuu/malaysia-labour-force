

import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Malaysia Labour Force Dashboard",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# PROJECT PATHS
# ==========================================

BASE = os.path.dirname(os.path.abspath(__file__))

# CSV files are uploaded in the root repository
DATA = BASE

# Predictive model outputs are stored in outputs folder
OUT = os.path.join(BASE, "outputs")


# ==========================================
# LOAD DATASETS
# ==========================================

@st.cache_data
def load_data():
    df_path = os.path.join(DATA, "data_clean_all.csv")
    gap_path = os.path.join(DATA, "participation_gap.csv")

    if not os.path.exists(df_path):
        st.error("Missing file: data_clean_all.csv")
        st.stop()

    if not os.path.exists(gap_path):
        st.error("Missing file: participation_gap.csv")
        st.stop()

    df = pd.read_csv(df_path)
    gap = pd.read_csv(gap_path)

    return df, gap


df, gap = load_data()


# ==========================================
# DASHBOARD TITLE
# ==========================================

st.title("Malaysia Labour Force Analytics Dashboard")

st.caption(
    "Descriptive Analytics and Predictive Modelling | CSC4600"
)


# ==========================================
# TABS
# ==========================================

tab1, tab2 = st.tabs([
    "📊 What Happened?",
    "🔮 What Is Likely Next?"
])


# ==========================================
# TAB 1: DESCRIPTIVE ANALYTICS
# ==========================================

with tab1:

    st.header("What Happened?")

    # Year filter
    years = sorted(df["year"].dropna().unique())

    selected_year = st.selectbox(
        "Select Year",
        years,
        index=len(years) - 1
    )

    both = df[df["sex"] == "both"].copy()

    selected = both[both["year"] == selected_year]

    # KPI metrics
    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Average Participation Rate",
        f"{selected['p_rate'].mean():.2f}%"
    )

    c2.metric(
        "Average Unemployment Rate",
        f"{selected['u_rate'].mean():.2f}%"
    )

    c3.metric(
        "Total Labour Force",
        f"{selected['lf'].sum():,.0f}"
    )

    st.divider()

    # Unemployment by state
    st.subheader("Unemployment Rate by State")

    state_unemployment = (
        selected.groupby("state")["u_rate"]
        .mean()
        .reset_index()
        .sort_values("u_rate", ascending=False)
    )

    fig1 = px.bar(
        state_unemployment,
        x="u_rate",
        y="state",
        orientation="h",
        title=f"Unemployment Rate by State ({selected_year})",
        labels={
            "u_rate": "Unemployment Rate (%)",
            "state": "State"
        }
    )

    st.plotly_chart(fig1, use_container_width=True)

    # Participation trend
    st.subheader("Participation Rate Trend")

    trend = (
        both.groupby("year")["p_rate"]
        .mean()
        .reset_index()
    )

    fig2 = px.line(
        trend,
        x="year",
        y="p_rate",
        markers=True,
        title="Labour Force Participation Rate Over Time"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # Gender participation gap
    st.subheader("Male–Female Participation Gap")

    gap["year"] = pd.to_datetime(gap["date"]).dt.year

    gap_trend = (
        gap.groupby("year")["p_gap"]
        .mean()
        .reset_index()
    )

    fig3 = px.line(
        gap_trend,
        x="year",
        y="p_gap",
        markers=True,
        title="Gender Participation Gap Over Time"
    )

    st.plotly_chart(fig3, use_container_width=True)


# ==========================================
# TAB 2: PREDICTIVE ANALYTICS
# ==========================================

with tab2:

    st.header("What Is Likely Next?")

    # Model metrics
    metrics_path = os.path.join(OUT, "model_metrics.csv")

    if os.path.exists(metrics_path):

        metrics = pd.read_csv(metrics_path)

        st.subheader("Model Performance")

        st.dataframe(metrics, use_container_width=True)

    else:
        st.warning("Model metrics file not found in outputs folder.")

    # Feature importance
    importance_path = os.path.join(OUT, "feature_importance.csv")

    if os.path.exists(importance_path):

        importance = pd.read_csv(importance_path)

        st.subheader("Important Predictive Features")

        fig4 = px.bar(
            importance,
            x="importance",
            y=importance.columns[0],
            orientation="h",
            title="Feature Importance"
        )

        st.plotly_chart(fig4, use_container_width=True)

    else:
        st.warning("Feature importance file not found in outputs folder.")

    # Confusion matrix
    cm_path = os.path.join(OUT, "confusion_matrix.csv")

    if os.path.exists(cm_path):

        cm = pd.read_csv(cm_path, index_col=0)

        st.subheader("Decision Tree Confusion Matrix")

        fig5 = px.imshow(
            cm,
            text_auto=True,
            color_continuous_scale="Blues",
            title="Confusion Matrix"
        )

        st.plotly_chart(fig5, use_container_width=True)

    else:
        st.warning("Confusion matrix file not found in outputs folder.")

    st.info(
        "The Decision Tree predicts whether a state-year observation "
        "experiences high unemployment based on historical labour "
        "force characteristics."
    )
