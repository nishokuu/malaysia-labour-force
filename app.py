
import streamlit as st
import pandas as pd
import plotly.express as px
import os

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Malaysia Labour Force Analytics",
    page_icon="📊",
    layout="wide"
)

# ==========================================
# PROJECT PATHS
# ==========================================
BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "clean")
OUT = os.path.join(BASE, "outputs")

# ==========================================
# BLUE & WHITE CORPORATE THEME
# ==========================================
st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FB;
        color: #1E293B;
    }

    h1, h2, h3 {
        color: #17365D !important;
        font-weight: 700;
    }

    p, label {
        color: #334155;
    }

    [data-testid="stMetric"] {
        background: #FFFFFF;
        padding: 22px;
        border-radius: 12px;
        border: 1px solid #DCE5F0;
        box-shadow: 0 2px 8px rgba(23, 54, 93, 0.06);
    }

    [data-testid="stMetricLabel"] {
        color: #64748B !important;
    }

    [data-testid="stMetricValue"] {
        color: #2563EB !important;
        font-weight: 700;
    }

    div[data-testid="stTabs"] button {
        color: #17365D;
        font-weight: 600;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #2563EB;
        border-bottom-color: #2563EB;
    }

    div[data-testid="stAlert"] {
        background-color: #EAF2FF;
        border: 1px solid #BFDBFE;
        border-radius: 10px;
    }

    hr {
        border-color: #DCE5F0;
    }

    section[data-testid="stSidebar"] {
        background-color: #EAF0F8;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD DATA
# ==========================================
@st.cache_data
def load_data():

    df_path = os.path.join(BASE, "data_clean_all.csv")
    gap_path = os.path.join(BASE, "participation_gap.csv")

    if not os.path.exists(df_path):
        df_path = os.path.join(DATA, "data_clean_all.csv")

    if not os.path.exists(gap_path):
        gap_path = os.path.join(DATA, "participation_gap.csv")

    df = pd.read_csv(df_path)
    gap = pd.read_csv(gap_path)

    return df, gap


df, gap = load_data()

# ==========================================
# HEADER
# ==========================================
st.title("Malaysia Labour Force Analytics Dashboard")

st.caption(
    "Descriptive Analytics and Predictive Modelling | CSC4600"
)

st.markdown("---")

# ==========================================
# TABS
# ==========================================
tab1, tab2 = st.tabs([
    "📊 Descriptive Analytics",
    "🔮 Predictive Analytics"
])

# ==========================================
# DESCRIPTIVE ANALYTICS
# ==========================================
with tab1:

    st.header("Descriptive Analytics")

    st.write(
        "Explore labour force participation, unemployment "
        "patterns and gender differences across Malaysia."
    )

    years = sorted(df["year"].dropna().unique())

    selected_year = st.selectbox(
        "Select Year",
        years,
        index=len(years) - 1
    )

    both = df[
        df["sex"].astype(str).str.lower() == "both"
    ].copy()

    selected = both[both["year"] == selected_year]

    # KPI CARDS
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

    st.markdown("---")

    # UNEMPLOYMENT BY STATE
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
        },
        color_discrete_sequence=["#2563EB"]
    )

    fig1.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#17365D",
        yaxis={"categoryorder": "total ascending"}
    )

    st.plotly_chart(fig1, use_container_width=True)

    st.markdown("---")

    # PARTICIPATION TREND
    st.subheader("Labour Force Participation Rate Trend")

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
        title="Labour Force Participation Rate Over Time",
        labels={
            "year": "Year",
            "p_rate": "Participation Rate (%)"
        }
    )

    fig2.update_traces(
        line=dict(color="#2563EB", width=3),
        marker=dict(color="#17365D", size=7)
    )

    fig2.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#17365D"
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("---")

    # GENDER GAP
    st.subheader("Male–Female Participation Gap")

    gap["year"] = pd.to_datetime(
        gap["date"]
    ).dt.year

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
        title="Gender Participation Gap Over Time",
        labels={
            "year": "Year",
            "p_gap": "Participation Gap (Percentage Points)"
        }
    )

    fig3.update_traces(
        line=dict(color="#0F766E", width=3),
        marker=dict(color="#0F766E", size=7)
    )

    fig3.update_layout(
        template="plotly_white",
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#17365D"
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.info(
        "The descriptive analysis highlights historical changes "
        "in labour force participation, unemployment and "
        "male–female participation differences."
    )


# ==========================================
# PREDICTIVE ANALYTICS
# ==========================================
with tab2:

    st.header("Predictive Analytics")

    st.write(
        "Evaluate the Decision Tree model and explore the "
        "factors associated with high unemployment."
    )

    # MODEL PERFORMANCE
    metrics_path = os.path.join(OUT, "model_metrics.csv")

    if os.path.exists(metrics_path):

        metrics = pd.read_csv(metrics_path)

        st.subheader("Model Performance")

        st.dataframe(
            metrics,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.warning("Model metrics file was not found.")

    st.markdown("---")

    # FEATURE IMPORTANCE
    importance_path = os.path.join(
        OUT, "feature_importance.csv"
    )

    if os.path.exists(importance_path):

        importance = pd.read_csv(importance_path)

        st.subheader("Important Predictive Features")

        feature_col = importance.columns[0]

        importance = importance.sort_values(
            "importance",
            ascending=True
        )

        fig4 = px.bar(
            importance,
            x="importance",
            y=feature_col,
            orientation="h",
            title="Decision Tree Feature Importance",
            color_discrete_sequence=["#2563EB"],
            labels={
                "importance": "Importance Score",
                feature_col: "Feature"
            }
        )

        fig4.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font_color="#17365D"
        )

        st.plotly_chart(fig4, use_container_width=True)

    else:
        st.warning("Feature importance file was not found.")

    st.markdown("---")

    # CONFUSION MATRIX
    cm_path = os.path.join(
        OUT, "confusion_matrix.csv"
    )

    if os.path.exists(cm_path):

        cm = pd.read_csv(
            cm_path,
            index_col=0
        )

        st.subheader("Decision Tree Confusion Matrix")

        fig5 = px.imshow(
            cm,
            text_auto=True,
            color_continuous_scale="Blues",
            title="Confusion Matrix",
            labels={
                "x": "Predicted Class",
                "y": "Actual Class",
                "color": "Count"
            }
        )

        fig5.update_layout(
            template="plotly_white",
            paper_bgcolor="#FFFFFF",
            plot_bgcolor="#FFFFFF",
            font_color="#17365D"
        )

        st.plotly_chart(fig5, use_container_width=True)

    else:
        st.warning("Confusion matrix file was not found.")

    st.markdown("---")

    st.subheader("Model Interpretation")

    st.info(
        """
        The Decision Tree Classifier predicts whether a state-year
        observation experiences high unemployment based on
        historical labour force characteristics.

        The model achieved 88.7% accuracy on the test dataset.
        Year and state were the two most important predictive features.
        """
    )

# ==========================================
# FOOTER
# ==========================================
st.markdown("---")

st.caption(
    "Malaysia Labour Force Analytics | CSC4600 Data Mining Project"
)
