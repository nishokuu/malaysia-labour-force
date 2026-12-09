
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------
st.set_page_config(
    page_title="Malaysia Labour Force Dashboard",
    page_icon="📊",
    layout="wide"
)

BASE = os.path.dirname(os.path.abspath(__file__))

def find_file(filename):
    possible_paths = [
        os.path.join(BASE, "data", "clean", filename),
        os.path.join(BASE, filename),
        os.path.join(BASE, "outputs", filename)
    ]

    for path in possible_paths:
        if os.path.exists(path):
            return path

    return None

def load_csv(filename):
    path = find_file(filename)
    if path:
        return pd.read_csv(path)
    return None

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
df = load_csv("data_clean_all.csv")
gap = load_csv("participation_gap.csv")

if df is None or gap is None:
    st.error(
        "Dataset not found. Please check that "
        "data_clean_all.csv and participation_gap.csv "
        "are uploaded to your repository."
    )
    st.stop()

# --------------------------------------------------
# BLUE AND WHITE THEME
# --------------------------------------------------
st.markdown("""
<style>
    .stApp {
        background-color: #F3F7FC;
        color: #172B4D;
    }

    h1, h2, h3, h4, p, label {
        color: #172B4D !important;
    }

    /* Main dashboard title */
    .main-title {
        color: #123B63;
        font-size: 38px;
        font-weight: 800;
        margin-bottom: 5px;
    }

    .subtitle {
        color: #60758B;
        font-size: 16px;
        margin-bottom: 25px;
    }

    /* Make section headings dark */
    .section-title {
        color: #172B4D !important;
        font-size: 30px;
        font-weight: 750;
        margin-top: 15px;
        margin-bottom: 8px;
    }

    .section-description {
        color: #60758B !important;
        font-size: 16px;
        margin-bottom: 25px;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #172B4D !important;
        font-weight: 650 !important;
    }

    button[data-baseweb="tab"] p {
        color: #172B4D !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #1769AA !important;
    }

    /* KPI cards */
    div[data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #DCE6F1;
        padding: 22px;
        border-radius: 14px;
        box-shadow: 0 3px 10px rgba(20, 60, 100, 0.06);
    }

    div[data-testid="stMetricLabel"] {
        color: #52677D !important;
    }

    div[data-testid="stMetricValue"] {
        color: #1769AA !important;
        font-weight: 750;
    }

    /* Selectbox */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF;
        border-color: #C9D8E8;
        color: #172B4D;
    }

    /* Info boxes */
    .insight-box {
        background-color: #E4EFFB;
        border-left: 5px solid #2878C8;
        padding: 18px;
        border-radius: 9px;
        color: #234766;
        margin-top: 18px;
        margin-bottom: 20px;
        font-size: 15px;
    }

    /* Dataframe */
    div[data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border-radius: 10px;
    }

    hr {
        border-color: #D7E2EE;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------
st.markdown(
    '<div class="main-title">📊 Malaysia Labour Force Analytics Dashboard</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Descriptive Analytics and Predictive Modelling | CSC4600</div>',
    unsafe_allow_html=True
)

st.divider()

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

    st.markdown(
        '<div class="section-title">Descriptive Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Explore historical labour force participation and unemployment patterns.'
        '</div>',
        unsafe_allow_html=True
    )

    both = df[df["sex"].astype(str).str.lower() == "both"].copy()

    years = sorted(both["year"].dropna().unique())

    selected_year = st.selectbox(
        "Select Year",
        years,
        index=len(years) - 1
    )

    selected = both[both["year"] == selected_year]

    # KPI METRICS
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

    # ----------------------------------------------
    # UNEMPLOYMENT BY STATE
    # ----------------------------------------------
    st.subheader("Unemployment Rate by State")

    state_unemployment = (
        selected.groupby("state")["u_rate"]
        .mean()
        .reset_index()
        .sort_values("u_rate", ascending=True)
    )

    fig1 = px.bar(
        state_unemployment,
        x="u_rate",
        y="state",
        orientation="h",
        text=state_unemployment["u_rate"].map(lambda x: f"{x:.2f}%"),
        title=f"Unemployment Rate by State ({selected_year})",
        labels={
            "u_rate": "Unemployment Rate (%)",
            "state": "State"
        },
        color_discrete_sequence=["#2878C8"]
    )

    fig1.update_traces(textposition="outside")
    fig1.update_layout(
        template="plotly_white",
        title_font_color="#172B4D",
        font_color="#263B50",
        xaxis_title="Unemployment Rate (%)",
        yaxis_title="State",
        margin=dict(l=20, r=70, t=60, b=30),
        height=550
    )

    st.plotly_chart(fig1, use_container_width=True)

    # ----------------------------------------------
    # PARTICIPATION RATE TREND
    # ----------------------------------------------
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
        line=dict(color="#2878C8", width=3),
        marker=dict(size=7, color="#123B63")
    )

    fig2.update_layout(
        template="plotly_white",
        title_font_color="#172B4D",
        font_color="#263B50",
        xaxis_title="Year",
        yaxis_title="Participation Rate (%)",
        height=480
    )

    st.plotly_chart(fig2, use_container_width=True)

    # ----------------------------------------------
    # GENDER PARTICIPATION GAP
    # ----------------------------------------------
    st.subheader("Male–Female Participation Gap")

    gap_copy = gap.copy()
    gap_copy["year"] = pd.to_datetime(
        gap_copy["date"]
    ).dt.year

    gap_trend = (
        gap_copy.groupby("year")["p_gap"]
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
        line=dict(color="#2878C8", width=3),
        marker=dict(size=7, color="#123B63")
    )

    fig3.update_layout(
        template="plotly_white",
        title_font_color="#172B4D",
        font_color="#263B50",
        xaxis_title="Year",
        yaxis_title="Participation Gap (Percentage Points)",
        height=480
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.markdown("""
    <div class="insight-box">
    The descriptive analysis highlights changes in labour force participation,
    unemployment differences across states, and the gender participation gap.
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# TAB 2: PREDICTIVE ANALYTICS
# ==================================================
with tab2:

    st.markdown(
        '<div class="section-title">Predictive Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-description">'
        'Evaluate the Decision Tree model and understand the factors '
        'associated with high unemployment.'
        '</div>',
        unsafe_allow_html=True
    )

    # ----------------------------------------------
    # MODEL PERFORMANCE
    # ----------------------------------------------
    metrics = load_csv("model_metrics.csv")

    if metrics is not None:

        st.subheader("Model Performance")

        # Convert selected metrics to percentages
        display_metrics = metrics.copy()

        percentage_columns = [
            "accuracy",
            "precision_high",
            "recall_high",
            "f1_high",
            "f1_macro"
        ]

        friendly_names = {
            "model": "Model",
            "accuracy": "Accuracy",
            "precision_high": "Precision (High Unemployment)",
            "recall_high": "Recall (High Unemployment)",
            "f1_high": "F1-Score (High Unemployment)",
            "f1_macro": "Macro F1-Score"
        }

        for column in percentage_columns:
            if column in display_metrics.columns:
                display_metrics[column] = (
                    display_metrics[column].apply(
                        lambda x: f"{x:.1%}"
                    )
                )

        display_metrics = display_metrics.rename(
            columns=friendly_names
        )

        st.dataframe(
            display_metrics,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("""
        <div class="insight-box">
        The Decision Tree achieved 88.7% accuracy and an F1-score of
        74.6% for the high-unemployment class on the test set.
        </div>
        """, unsafe_allow_html=True)

    # ----------------------------------------------
    # FEATURE IMPORTANCE
    # ----------------------------------------------
    importance = load_csv("feature_importance.csv")

    if importance is not None:

        st.divider()
        st.subheader("Important Predictive Features")

        feature_col = importance.columns[0]

        feature_labels = {
            "year": "Year",
            "state": "State",
            "p_rate": "Labour Force Participation Rate",
            "lf_outside": "Population Outside Labour Force",
            "lf": "Total Labour Force",
            "sex": "Gender"
        }

        importance["Feature"] = importance[feature_col].map(
            lambda x: feature_labels.get(str(x), str(x))
        )

        importance = importance.sort_values(
            "importance",
            ascending=True
        )

        fig4 = px.bar(
            importance,
            x="importance",
            y="Feature",
            orientation="h",
            text=importance["importance"].map(
                lambda x: f"{x:.3f}"
            ),
            title="Decision Tree Feature Importance",
            labels={
                "importance": "Importance Score",
                "Feature": "Predictive Feature"
            },
            color_discrete_sequence=["#2878C8"]
        )

        fig4.update_traces(textposition="outside")

        fig4.update_layout(
            template="plotly_white",
            title_font_color="#172B4D",
            font_color="#263B50",
            xaxis_title="Importance Score",
            yaxis_title="Predictive Feature",
            height=480,
            margin=dict(l=30, r=70, t=60, b=30)
        )

        st.plotly_chart(fig4, use_container_width=True)

        st.markdown("""
        <div class="insight-box">
        <b>Key Finding:</b> Year and state are the two most influential
        features in the Decision Tree model. Together, they contribute
        approximately 96.6% of the model's total feature importance.
        This indicates that unemployment patterns are strongly associated
        with the observation year and geographical location.
        </div>
        """, unsafe_allow_html=True)

    # ----------------------------------------------
    # CONFUSION MATRIX
    # ----------------------------------------------
    cm = load_csv("confusion_matrix.csv")

    if cm is not None:

        st.divider()
        st.subheader("Decision Tree Confusion Matrix")

        cm = cm.set_index(cm.columns[0])

        fig5 = px.imshow(
            cm,
            text_auto=True,
            color_continuous_scale="Blues",
            title="Confusion Matrix",
            labels={
                "x": "Predicted Class",
                "y": "Actual Class",
                "color": "Number of Observations"
            }
        )

        fig5.update_layout(
            template="plotly_white",
            title_font_color="#172B4D",
            font_color="#263B50",
            xaxis_title="Predicted Class",
            yaxis_title="Actual Class",
            height=520
        )

        st.plotly_chart(fig5, use_container_width=True)

    st.markdown("""
    <div class="insight-box">
    The Decision Tree model identifies patterns associated with high
    unemployment using state, year and labour force characteristics.
    Model results should be interpreted as predictive estimates,
    not guaranteed future outcomes.
    </div>
    """, unsafe_allow_html=True)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.divider()

st.markdown(
    "<center style='color:#60758B;'>"
    "Malaysia Labour Force Analytics | CSC4600 Data Mining"
    "</center>",
    unsafe_allow_html=True
)
