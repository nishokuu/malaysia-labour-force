

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Malaysia Labour Force Analytics",
    page_icon="📊",
    layout="wide"
)

# --------------------------------------------------
# BLUE & WHITE THEME
# --------------------------------------------------
st.markdown("""
<style>
.stApp {
    background-color: #F4F8FC;
    color: #17365D;
}
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}
h1, h2, h3, h4 {
    color: #123B67 !important;
}
p, label, span, div {
    font-family: Arial, sans-serif;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #D8E5F2;
    padding: 20px;
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(20, 65, 110, 0.06);
}
[data-testid="stMetricLabel"] {
    color: #456789 !important;
}
[data-testid="stMetricValue"] {
    color: #1558A6 !important;
}
.stTabs [data-baseweb="tab"] {
    color: #174A7E;
    font-weight: 600;
}
.stTabs [aria-selected="true"] {
    color: #1266B1 !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# FILE PATHS
# Works with CSV files uploaded to GitHub root
# --------------------------------------------------
BASE = os.path.dirname(os.path.abspath(__file__))

def find_file(filename):
    possible_paths = [
        os.path.join(BASE, filename),
        os.path.join(BASE, "data", "clean", filename),
        os.path.join(BASE, "outputs", filename)
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return path

    return None

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
@st.cache_data
def load_data():
    data_path = find_file("data_clean_all.csv")
    gap_path = find_file("participation_gap.csv")

    if not data_path or not gap_path:
        return None, None

    df = pd.read_csv(data_path)
    gap = pd.read_csv(gap_path)

    return df, gap

df, gap = load_data()

# --------------------------------------------------
# CHART STYLE
# --------------------------------------------------
BLUE = "#2563EB"
DARK_BLUE = "#123B67"
LIGHT_BLUE = "#93C5FD"

def style_chart(fig):
    fig.update_layout(
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="Arial",
            color="#17365D",
            size=13
        ),
        title_font=dict(
            color="#123B67",
            size=19
        ),
        xaxis=dict(
            title_font=dict(color="#17365D"),
            tickfont=dict(color="#17365D"),
            showgrid=True,
            gridcolor="#E5EDF5",
            zerolinecolor="#CBD5E1"
        ),
        yaxis=dict(
            title_font=dict(color="#17365D"),
            tickfont=dict(color="#17365D"),
            showgrid=True,
            gridcolor="#E5EDF5",
            zerolinecolor="#CBD5E1"
        ),
        margin=dict(l=30, r=30, t=65, b=45),
        legend=dict(
            font=dict(color="#17365D")
        )
    )
    return fig

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown("""
<h1 style="color:#123B67; font-size:38px;">
📊 Malaysia Labour Force Analytics Dashboard
</h1>
<p style="color:#54718F; font-size:16px;">
Descriptive Analytics and Predictive Modelling | CSC4600
</p>
<hr style="border:1px solid #D8E5F2;">
""", unsafe_allow_html=True)

if df is None or gap is None:
    st.error(
        "Dataset not found. Please ensure data_clean_all.csv "
        "and participation_gap.csv are uploaded to your GitHub repository."
    )
    st.stop()

# --------------------------------------------------
# TABS
# --------------------------------------------------
tab1, tab2 = st.tabs([
    "📊 Descriptive Analytics",
    "🔮 Predictive Analytics"
])

# ==================================================
# TAB 1: DESCRIPTIVE ANALYTICS
# ==================================================
with tab1:

    st.header("Descriptive Analytics")
    st.caption(
        "Explore historical labour force participation and unemployment patterns."
    )

    both = df[df["sex"].astype(str).str.lower() == "both"].copy()

    years = sorted(both["year"].dropna().unique())

    selected_year = st.selectbox(
        "Select Year",
        years,
        index=len(years) - 1
    )

    selected = both[both["year"] == selected_year].copy()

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

    st.divider()

    # CHART 1: UNEMPLOYMENT BY STATE
    st.subheader("Unemployment Rate by State")

    state_unemployment = (
        selected.groupby("state", as_index=False)["u_rate"]
        .mean()
        .sort_values("u_rate", ascending=True)
    )

    fig1 = px.bar(
        state_unemployment,
        x="u_rate",
        y="state",
        orientation="h",
        text="u_rate",
        title=f"Unemployment Rate by State ({selected_year})",
        labels={
            "u_rate": "Unemployment Rate (%)",
            "state": "State"
        }
    )

    fig1.update_traces(
        marker_color=BLUE,
        texttemplate="%{text:.2f}%",
        textposition="outside",
        cliponaxis=False
    )

    fig1.update_xaxes(
        title="Unemployment Rate (%)",
        rangemode="tozero"
    )

    fig1 = style_chart(fig1)
    st.plotly_chart(fig1, use_container_width=True)

    # CHART 2: PARTICIPATION TREND
    st.subheader("Labour Force Participation Rate Trend")

    trend = (
        both.groupby("year", as_index=False)["p_rate"]
        .mean()
        .sort_values("year")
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
        line=dict(color=BLUE, width=3),
        marker=dict(size=7, color=DARK_BLUE)
    )

    fig2.update_yaxes(title="Participation Rate (%)")
    fig2.update_xaxes(title="Year", dtick=5)

    fig2 = style_chart(fig2)
    st.plotly_chart(fig2, use_container_width=True)

    # CHART 3: GENDER GAP
    st.subheader("Male–Female Participation Gap")

    gap_copy = gap.copy()
    gap_copy["year"] = pd.to_datetime(
        gap_copy["date"], errors="coerce"
    ).dt.year

    gap_trend = (
        gap_copy.groupby("year", as_index=False)["p_gap"]
        .mean()
        .dropna()
        .sort_values("year")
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
        line=dict(color=BLUE, width=3),
        marker=dict(size=7, color=DARK_BLUE)
    )

    fig3.update_yaxes(
        title="Participation Gap (Percentage Points)"
    )
    fig3.update_xaxes(title="Year", dtick=5)

    fig3 = style_chart(fig3)
    st.plotly_chart(fig3, use_container_width=True)

    st.info(
        "The descriptive analysis highlights changes in labour force "
        "participation, unemployment differences across states, "
        "and the gender participation gap."
    )


# ==================================================
# TAB 2: PREDICTIVE ANALYTICS
# ==================================================
with tab2:

    st.header("Predictive Analytics")
    st.caption(
        "Evaluate the Decision Tree model and understand the factors "
        "associated with high unemployment."
    )

    # MODEL PERFORMANCE
    metrics_path = find_file("model_metrics.csv")

    if metrics_path:

        metrics = pd.read_csv(metrics_path)

        st.subheader("Model Performance")

        display_metrics = metrics.copy()

        percentage_columns = [
            "accuracy",
            "precision_high",
            "recall_high",
            "f1_high",
            "f1_macro"
        ]

        for col in percentage_columns:
            if col in display_metrics.columns:
                display_metrics[col] = (
                    display_metrics[col] * 100
                ).round(2).astype(str) + "%"

        st.dataframe(
            display_metrics,
            use_container_width=True,
            hide_index=True
        )

        st.success(
            "The Decision Tree achieved 88.7% accuracy and an F1-score "
            "of 0.746 for the high-unemployment class on the test set."
        )

    else:
        st.warning("Model metrics file not found.")

    st.divider()

    # FEATURE IMPORTANCE
    importance_path = find_file("feature_importance.csv")

    if importance_path:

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
            text="importance",
            title="Decision Tree Feature Importance",
            labels={
                "importance": "Importance Score",
                feature_col: "Predictive Feature"
            }
        )

        fig4.update_traces(
            marker_color=BLUE,
            texttemplate="%{text:.3f}",
            textposition="outside",
            cliponaxis=False
        )

        fig4.update_xaxes(
            title="Importance Score",
            rangemode="tozero"
        )

        fig4 = style_chart(fig4)
        st.plotly_chart(fig4, use_container_width=True)

    else:
        st.warning("Feature importance file not found.")

    st.divider()

    # CONFUSION MATRIX
    cm_path = find_file("confusion_matrix.csv")

    if cm_path:

        cm = pd.read_csv(cm_path, index_col=0)

        st.subheader("Decision Tree Confusion Matrix")

        fig5 = px.imshow(
            cm,
            text_auto=True,
            color_continuous_scale=[
                "#EFF6FF",
                "#93C5FD",
                "#2563EB",
                "#123B67"
            ],
            title="Confusion Matrix",
            labels={
                "x": "Predicted Class",
                "y": "Actual Class",
                "color": "Observations"
            }
        )

        fig5.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            font=dict(color="#17365D", size=13),
            title_font=dict(color="#123B67", size=19)
        )

        st.plotly_chart(fig5, use_container_width=True)

    else:
        st.warning("Confusion matrix file not found.")

    st.info(
        "The Decision Tree model identifies patterns associated with "
        "high unemployment using state, year and labour force characteristics. "
        "Model results should be interpreted as predictive estimates, "
        "not guaranteed future outcomes."
    )

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("""
<hr style="border:1px solid #D8E5F2;">
<p style="text-align:center; color:#7189A3; font-size:13px;">
Malaysia Labour Force Analytics | CSC4600 Data Mining Project
</p>
""", unsafe_allow_html=True)

