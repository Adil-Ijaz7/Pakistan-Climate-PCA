from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# 1. PAGE CONFIGURATION AND PROJECT SETTINGS
# ============================================================

st.set_page_config(
    page_title="Pakistan Climate Analytics",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = (
    BASE_DIR
    / "01_Data"
    / "Pakistan_Combined_Climate_Data_2015_2024.csv"
)

VARIABLES = [
    "rainfall_mm",
    "temperature_C",
    "dewpoint_C",
    "pressure_hPa",
    "wind_u10_ms",
    "wind_v10_ms",
]

LABELS = {
    "rainfall_mm": "Rainfall (mm/month)",
    "temperature_C": "2 m temperature (°C)",
    "dewpoint_C": "2 m dewpoint (°C)",
    "pressure_hPa": "Surface pressure (hPa)",
    "wind_u10_ms": "10 m eastward wind (m/s)",
    "wind_v10_ms": "10 m northward wind (m/s)",
}

COLORS = {
    "navy": "#102A43",
    "blue": "#145374",
    "teal": "#1F7A8C",
    "cyan": "#39A6A3",
    "gold": "#E6B655",
    "muted": "#627D98",
    "background": "#F3F7FA",
}

# ============================================================
# 2. CUSTOM FRONTEND DESIGN
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: #F3F7FA;
        color: #17324D;
    }

    [data-testid="stHeader"] {
        background: rgba(243,247,250,0.88);
    }

    [data-testid="stSidebar"] {
        background: #102A43;
    }

    [data-testid="stSidebar"] * {
        color: #F3F7FA;
    }

    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
        color: #D9E8F2;
        font-weight: 600;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.18);
    }

    .block-container {
        padding-top: 1.7rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    .hero {
        padding: 30px 34px;
        border-radius: 22px;
        background: linear-gradient(115deg, #102A43 0%, #145374 58%, #1F7A8C 100%);
        color: white;
        box-shadow: 0 12px 30px rgba(16,42,67,0.13);
        margin-bottom: 22px;
    }

    .hero-kicker {
        color: #A9D8D8;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .hero h1 {
        color: white;
        font-family: 'Manrope', sans-serif;
        font-size: clamp(1.8rem, 3vw, 2.7rem);
        line-height: 1.12;
        margin: 0;
        font-weight: 800;
    }

    .hero p {
        color: #E3F1F5;
        font-size: 1rem;
        margin: 10px 0 0 0;
    }

    .section-heading {
        color: #102A43;
        font-family: 'Manrope', sans-serif;
        font-size: 1.35rem;
        font-weight: 800;
        margin: 8px 0 4px 0;
    }

    .section-subtitle {
        color: #627D98;
        font-size: 0.91rem;
        margin-bottom: 14px;
    }

    div[data-testid="stMetric"] {
        background: white;
        border: 1px solid #DFE8EF;
        border-radius: 16px;
        padding: 17px 18px;
        box-shadow: 0 4px 14px rgba(16,42,67,0.035);
    }

    div[data-testid="stMetricLabel"] {
        color: #627D98;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #102A43;
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }

    div[data-testid="stTabs"] button {
        font-weight: 700;
        color: #486581;
    }

    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: #147D83;
    }

    .info-note {
        background: #E7F3F5;
        border-left: 4px solid #1F7A8C;
        padding: 13px 16px;
        border-radius: 10px;
        color: #24465A;
        margin: 8px 0 16px 0;
        font-size: 0.91rem;
    }

    .warning-note {
        background: #FFF7E6;
        border-left: 4px solid #D69E36;
        padding: 13px 16px;
        border-radius: 10px;
        color: #684F1D;
        margin: 8px 0 16px 0;
        font-size: 0.91rem;
    }

    .footer {
        text-align: center;
        color: #829AB1;
        font-size: 0.82rem;
        padding: 28px 0 8px 0;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid #DFE8EF;
        border-radius: 12px;
        overflow: hidden;
    }

    .stDownloadButton button {
        border-radius: 10px;
        font-weight: 700;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 3. DATA LOADING AND VALIDATION
# ============================================================

@st.cache_data
def load_data(file_path: str) -> pd.DataFrame:
    data = pd.read_csv(file_path, parse_dates=["date"])

    required_columns = ["date"] + VARIABLES
    missing_columns = [
        column for column in required_columns
        if column not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"The dataset is missing these columns: {missing_columns}"
        )

    data = data[required_columns].copy()
    data = data.sort_values("date").reset_index(drop=True)

    if data["date"].isna().any():
        raise ValueError("Some dates could not be parsed.")

    if data["date"].duplicated().any():
        raise ValueError("Duplicate monthly dates were found.")

    if data[VARIABLES].isna().any().any():
        raise ValueError("Missing values were found in climate variables.")

    numeric_values = data[VARIABLES].to_numpy(dtype=float)

    if not np.isfinite(numeric_values).all():
        raise ValueError("Infinite or non-numeric climate values were found.")

    return data


# ============================================================
# 4. PCA CALCULATION
# ============================================================

def calculate_pca(data: pd.DataFrame, anomaly_mode: bool):
    """
    PCA based on sample-standardized climate variables.
    The anomaly option removes each calendar month's mean
    before standardization.
    """
    x = data[VARIABLES].astype(float).copy()

    if anomaly_mode:
        monthly_means = x.groupby(
            data["date"].dt.month
        ).transform("mean")
        x = x - monthly_means

    means = x.mean()
    standard_deviations = x.std(ddof=1)

    if (standard_deviations == 0).any():
        raise ValueError(
            "At least one variable has zero variance in this selection."
        )

    z = (x - means) / standard_deviations
    covariance = z.cov().to_numpy()

    eigenvalues, eigenvectors = np.linalg.eigh(covariance)
    order = np.argsort(eigenvalues)[::-1]

    eigenvalues = eigenvalues[order]
    eigenvectors = eigenvectors[:, order]

    if np.any(eigenvalues < -1e-10):
        raise ValueError("PCA produced an unexpected negative eigenvalue.")

    eigenvalues = np.clip(eigenvalues, 0, None)
    explained_ratio = eigenvalues / eigenvalues.sum()
    cumulative_ratio = np.cumsum(explained_ratio)

    component_names = [
        f"PC{i + 1}" for i in range(len(eigenvalues))
    ]

    scores = pd.DataFrame(
        z.to_numpy() @ eigenvectors,
        columns=component_names,
    )
    scores.insert(0, "date", data["date"].to_numpy())

    # Correlations between standardized variables and PC scores.
    loadings = pd.DataFrame(
        eigenvectors * np.sqrt(eigenvalues),
        index=VARIABLES,
        columns=component_names,
    )

    eigen_table = pd.DataFrame(
        {
            "Component": component_names,
            "Eigenvalue": eigenvalues,
            "Explained variance (%)": explained_ratio * 100,
            "Cumulative variance (%)": cumulative_ratio * 100,
        }
    )

    standardized = pd.DataFrame(
        z,
        columns=VARIABLES,
        index=data.index,
    )

    return eigen_table, scores, loadings, standardized


# ============================================================
# 5. REUSABLE CHART FORMATTING
# ============================================================

def polish_chart(fig, height=390):
    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(
            family="DM Sans, sans-serif",
            color="#334E68",
            size=12,
        ),
        title=dict(
            font=dict(
                family="Manrope, sans-serif",
                size=17,
                color="#102A43",
            ),
            x=0.02,
            xanchor="left",
        ),
        margin=dict(l=24, r=24, t=65, b=30),
        legend=dict(
            bgcolor="rgba(255,255,255,0.75)",
            borderwidth=0,
        ),
        hoverlabel=dict(
            bgcolor="#102A43",
            font_color="white",
        ),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor="#D9E2EC",
        zerolinecolor="#D9E2EC",
    )
    fig.update_yaxes(
        gridcolor="#E8EEF3",
        zerolinecolor="#D9E2EC",
    )
    return fig


def show_section(title: str, subtitle: str):
    st.markdown(
        f'<div class="section-heading">{title}</div>'
        f'<div class="section-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


# ============================================================
# 6. LOAD PROJECT DATA
# ============================================================

if not DATA_FILE.exists():
    st.error(
        "The project dataset was not found. Keep app.py beside the "
        "'01_Data' folder."
    )
    st.code(str(DATA_FILE))
    st.stop()

try:
    full_data = load_data(str(DATA_FILE))
except Exception as error:
    st.error(f"Could not load the climate dataset: {error}")
    st.stop()

# ============================================================
# 7. SIDEBAR FILTERS
# ============================================================

with st.sidebar:
    st.markdown("## 🌦️ Climate Analytics")
    st.caption("PAKISTAN · RESEARCH DASHBOARD")
    st.divider()

    minimum_year = int(full_data["date"].dt.year.min())
    maximum_year = int(full_data["date"].dt.year.max())

    selected_years = st.slider(
        "Study period",
        min_value=minimum_year,
        max_value=maximum_year,
        value=(minimum_year, maximum_year),
        step=1,
    )

    st.markdown("### PCA configuration")
    pca_choice = st.radio(
        "Input data",
        [
            "Raw monthly values",
            "Seasonally adjusted anomalies",
        ],
        help=(
            "Raw PCA includes the annual seasonal cycle. "
            "Anomaly PCA subtracts each calendar month's mean "
            "before standardization."
        ),
    )

    st.divider()
    st.markdown("### About this project")
    st.caption(
        "Rainfall and meteorological variability across Pakistan "
        "during 2015–2024, using CHIRPS and ERA5-Land data."
    )
    st.caption("Method: standardized PCA / eigen-decomposition")

selected_data = full_data[
    full_data["date"].dt.year.between(
        selected_years[0],
        selected_years[1],
    )
].copy().reset_index(drop=True)

if len(selected_data) < 12:
    st.warning("Please select at least 12 monthly observations.")
    st.stop()

anomaly_mode = pca_choice.startswith("Seasonally")

try:
    eigen_table, pc_scores, pca_loadings, standardized_data = calculate_pca(
        selected_data,
        anomaly_mode,
    )
except Exception as error:
    st.error(f"PCA could not be calculated: {error}")
    st.stop()

pc1_variance = float(
    eigen_table.loc[0, "Explained variance (%)"]
)
pc2_variance = float(
    eigen_table.loc[1, "Explained variance (%)"]
)
first_two_variance = pc1_variance + pc2_variance

# ============================================================
# 8. HERO HEADER AND KPI CARDS
# ============================================================

st.markdown(
    """
    <div class="hero">
        <div class="hero-kicker">Climate research · Data science · Pakistan</div>
        <h1>Pakistan Climate Analytics</h1>
        <p>
            Exploring rainfall and meteorological variability through
            statistical analysis and Principal Component Analysis.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

kpi_columns = st.columns(4)

kpi_columns[0].metric(
    "Monthly observations",
    f"{len(selected_data):,}",
    help="Number of monthly national-average observations in the selected period.",
)

kpi_columns[1].metric(
    "Climate variables",
    "06",
    help="Rainfall, temperature, dewpoint, pressure, U10 and V10.",
)

kpi_columns[2].metric(
    "PC1 variance",
    f"{pc1_variance:.2f}%",
)

kpi_columns[3].metric(
    "PC1 + PC2 variance",
    f"{first_two_variance:.2f}%",
)

st.caption(
    f"Selected period: {selected_data['date'].min():%B %Y} – "
    f"{selected_data['date'].max():%B %Y}  |  "
    f"PCA mode: {pca_choice}"
)

# ============================================================
# 9. MAIN NAVIGATION
# ============================================================

overview_tab, rainfall_tab, climate_tab, pca_tab, relation_tab, data_tab = st.tabs(
    [
        "🏠 Overview",
        "🌧️ Rainfall Analysis",
        "🌡️ Climate Trends",
        "🧮 PCA Laboratory",
        "🔗 Relationships",
        "📊 Data Explorer",
    ]
)

# ============================================================
# TAB 1 — OVERVIEW
# ============================================================

with overview_tab:
    show_section(
        "Climate at a glance",
        "A high-level view of Pakistan's monthly climate indicators.",
    )

    total_rainfall = selected_data["rainfall_mm"].sum()
    mean_rainfall = selected_data["rainfall_mm"].mean()
    mean_temperature = selected_data["temperature_C"].mean()
    highest_rainfall = selected_data.loc[
        selected_data["rainfall_mm"].idxmax()
    ]

    overview_kpis = st.columns(4)
    overview_kpis[0].metric(
        "Mean monthly rainfall",
        f"{mean_rainfall:.1f} mm",
    )
    overview_kpis[1].metric(
        "Total monthly values summed",
        f"{total_rainfall:,.1f} mm",
        help="Sum of the monthly national-average rainfall series; not a countrywide volume.",
    )
    overview_kpis[2].metric(
        "Mean temperature",
        f"{mean_temperature:.1f} °C",
    )
    overview_kpis[3].metric(
        "Highest monthly average",
        f"{highest_rainfall['rainfall_mm']:.1f} mm",
        help=f"Observed in {highest_rainfall['date']:%B %Y}.",
    )

    left, right = st.columns(2)

    with left:
        rainfall_fig = px.area(
            selected_data,
            x="date",
            y="rainfall_mm",
            title="Monthly rainfall",
            labels={
                "date": "Month",
                "rainfall_mm": "Rainfall (mm/month)",
            },
        )
        rainfall_fig.update_traces(
            line_color=COLORS["teal"],
            fillcolor="rgba(31,122,140,0.18)",
        )
        st.plotly_chart(
            polish_chart(rainfall_fig),
            use_container_width=True,
        )

    with right:
        temperature_fig = px.line(
            selected_data,
            x="date",
            y="temperature_C",
            title="Monthly 2 m air temperature",
            labels={
                "date": "Month",
                "temperature_C": "Temperature (°C)",
            },
        )
        temperature_fig.update_traces(
            line_color=COLORS["blue"],
            line_width=2.5,
        )
        st.plotly_chart(
            polish_chart(temperature_fig),
            use_container_width=True,
        )

    monthly_climatology = (
        selected_data.assign(
            month=selected_data["date"].dt.month
        )
        .groupby("month", as_index=False)
        .agg(
            rainfall_mm=("rainfall_mm", "mean"),
            temperature_C=("temperature_C", "mean"),
        )
    )
    monthly_climatology["Month"] = pd.to_datetime(
        monthly_climatology["month"],
        format="%m",
    ).dt.strftime("%b")

    seasonal_fig = go.Figure()
    seasonal_fig.add_bar(
        x=monthly_climatology["Month"],
        y=monthly_climatology["rainfall_mm"],
        name="Rainfall (mm/month)",
        marker_color=COLORS["teal"],
    )
    seasonal_fig.add_scatter(
        x=monthly_climatology["Month"],
        y=monthly_climatology["temperature_C"],
        name="Temperature (°C)",
        mode="lines+markers",
        line=dict(color=COLORS["gold"], width=3),
        marker=dict(size=7),
        yaxis="y2",
    )
    seasonal_fig.update_layout(
        title="Average monthly seasonal cycle",
        yaxis=dict(title="Rainfall (mm/month)"),
        yaxis2=dict(
            title="Temperature (°C)",
            overlaying="y",
            side="right",
        ),
        legend=dict(orientation="h", y=1.13),
    )
    st.plotly_chart(
        polish_chart(seasonal_fig, 420),
        use_container_width=True,
    )

    st.markdown(
        """
        <div class="info-note">
        <b>Geographic scope:</b> the supplied combined dataset contains
        Pakistan-wide monthly spatial summaries. It is suitable for national
        temporal analysis, but it does not contain province-level observations
        or a monthly grid-cell table for regional mapping.
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# TAB 2 — RAINFALL ANALYSIS
# ============================================================

with rainfall_tab:
    show_section(
        "Rainfall analysis",
        "Explore monthly rainfall variability, annual summaries and unusually wet months.",
    )

    rainfall_data = selected_data.copy()
    rainfall_data["year"] = rainfall_data["date"].dt.year
    rainfall_data["month"] = rainfall_data["date"].dt.month

    annual_rainfall = (
        rainfall_data.groupby("year", as_index=False)
        .agg(
            mean_monthly_rainfall=("rainfall_mm", "mean"),
            annual_sum_of_monthly_averages=("rainfall_mm", "sum"),
            maximum_monthly_rainfall=("rainfall_mm", "max"),
        )
    )

    left, right = st.columns(2)

    with left:
        annual_fig = px.bar(
            annual_rainfall,
            x="year",
            y="annual_sum_of_monthly_averages",
            title="Annual sum of monthly national-average rainfall",
            labels={
                "year": "Year",
                "annual_sum_of_monthly_averages": "Sum (mm)",
            },
            text_auto=".1f",
        )
        annual_fig.update_traces(marker_color=COLORS["teal"])
        st.plotly_chart(
            polish_chart(annual_fig),
            use_container_width=True,
        )

    with right:
        annual_max_fig = px.line(
            annual_rainfall,
            x="year",
            y="maximum_monthly_rainfall",
            markers=True,
            title="Highest monthly rainfall in each year",
            labels={
                "year": "Year",
                "maximum_monthly_rainfall": "Rainfall (mm/month)",
            },
        )
        annual_max_fig.update_traces(
            line_color=COLORS["blue"],
            line_width=3,
        )
        st.plotly_chart(
            polish_chart(annual_max_fig),
            use_container_width=True,
        )

    st.markdown("#### Monthly rainfall anomaly")

    # Anomalies are calculated relative to the selected-period
    # calendar-month climatology, not a fixed external baseline.
    monthly_means = (
        rainfall_data.groupby("month")["rainfall_mm"].mean()
    )
    rainfall_data["rainfall_anomaly_mm"] = (
        rainfall_data["rainfall_mm"]
        - rainfall_data["month"].map(monthly_means)
    )

    anomaly_fig = px.bar(
        rainfall_data,
        x="date",
        y="rainfall_anomaly_mm",
        title="Rainfall anomaly relative to selected-period monthly mean",
        labels={
            "date": "Month",
            "rainfall_anomaly_mm": "Anomaly (mm)",
        },
    )
    anomaly_fig.update_traces(
        marker_color=COLORS["teal"],
    )
    anomaly_fig.add_hline(
        y=0,
        line_dash="dash",
        line_color="#829AB1",
    )
    st.plotly_chart(
        polish_chart(anomaly_fig, 420),
        use_container_width=True,
    )

    st.markdown(
        """
        <div class="warning-note">
        <b>Interpretation:</b> a positive anomaly means the month was wetter
        than the average for that same calendar month during the selected study
        period. It is not an anomaly against a standard 30-year climate normal.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Highest rainfall months")
    top_n = st.slider(
        "Number of months to display",
        min_value=5,
        max_value=min(20, len(rainfall_data)),
        value=min(10, len(rainfall_data)),
    )
    top_months = rainfall_data.nlargest(
        top_n,
        "rainfall_mm",
    )[["date", "rainfall_mm", "rainfall_anomaly_mm"]].copy()
    top_months["date"] = top_months["date"].dt.strftime("%B %Y")
    top_months = top_months.rename(
        columns={
            "date": "Month",
            "rainfall_mm": "Rainfall (mm/month)",
            "rainfall_anomaly_mm": "Anomaly (mm)",
        }
    )
    st.dataframe(
        top_months,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download rainfall analysis CSV",
        rainfall_data.to_csv(index=False).encode("utf-8"),
        file_name="pakistan_rainfall_analysis.csv",
        mime="text/csv",
    )

# ============================================================
# TAB 3 — CLIMATE TRENDS
# ============================================================

with climate_tab:
    show_section(
        "Climate trends",
        "Compare the six meteorological variables over the selected period.",
    )

    variable_choice = st.selectbox(
        "Choose a climate variable",
        VARIABLES,
        format_func=lambda variable: LABELS[variable],
        key="climate_variable",
    )

    trend_fig = px.line(
        selected_data,
        x="date",
        y=variable_choice,
        title=f"{LABELS[variable_choice]} over time",
        labels={
            "date": "Month",
            variable_choice: LABELS[variable_choice],
        },
    )
    trend_fig.update_traces(
        line_color=COLORS["teal"],
        line_width=2.6,
    )
    st.plotly_chart(
        polish_chart(trend_fig, 440),
        use_container_width=True,
    )

    st.markdown("#### Seasonal comparison")

    season_map = {
        12: "Winter (DJF)",
        1: "Winter (DJF)",
        2: "Winter (DJF)",
        3: "Spring (MAM)",
        4: "Spring (MAM)",
        5: "Spring (MAM)",
        6: "Summer (JJA)",
        7: "Summer (JJA)",
        8: "Summer (JJA)",
        9: "Autumn (SON)",
        10: "Autumn (SON)",
        11: "Autumn (SON)",
    }

    seasonal_data = selected_data.copy()
    seasonal_data["Season"] = (
        seasonal_data["date"].dt.month.map(season_map)
    )

    season_order = [
        "Winter (DJF)",
        "Spring (MAM)",
        "Summer (JJA)",
        "Autumn (SON)",
    ]

    seasonal_summary = (
        seasonal_data.groupby("Season")[VARIABLES]
        .mean()
        .reindex(season_order)
        .reset_index()
    )

    seasonal_fig = px.bar(
        seasonal_summary,
        x="Season",
        y=variable_choice,
        title=f"Seasonal mean: {LABELS[variable_choice]}",
        labels={
            "Season": "Season",
            variable_choice: LABELS[variable_choice],
        },
        color="Season",
        color_discrete_sequence=[
            COLORS["blue"],
            COLORS["teal"],
            COLORS["cyan"],
            COLORS["gold"],
        ],
    )
    seasonal_fig.update_layout(showlegend=False)
    st.plotly_chart(
        polish_chart(seasonal_fig),
        use_container_width=True,
    )

    st.markdown("#### Seasonal summary table")
    display_seasonal = seasonal_summary.copy()
    display_seasonal = display_seasonal.rename(
        columns=LABELS
    )
    st.dataframe(
        display_seasonal.round(3),
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# TAB 4 — PCA LABORATORY
# ============================================================

with pca_tab:
    show_section(
        "Principal Component Analysis laboratory",
        "Inspect explained variance, component scores and variable loadings.",
    )

    st.markdown(
        """
        <div class="info-note">
        PCA is recalculated for the selected study period. Variables are
        standardized using the sample standard deviation (ddof=1), followed
        by eigen-decomposition of the sample covariance matrix.
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns(2)

    with left:
        variance_fig = px.bar(
            eigen_table,
            x="Component",
            y="Explained variance (%)",
            title="Explained variance by component",
            text_auto=".2f",
        )
        variance_fig.update_traces(
            marker_color=COLORS["teal"],
        )
        st.plotly_chart(
            polish_chart(variance_fig, 370),
            use_container_width=True,
        )

    with right:
        cumulative_fig = px.line(
            eigen_table,
            x="Component",
            y="Cumulative variance (%)",
            markers=True,
            title="Cumulative explained variance",
        )
        cumulative_fig.update_traces(
            line_color=COLORS["blue"],
            line_width=3,
            marker_size=8,
        )
        cumulative_fig.add_hline(
            y=90,
            line_dash="dash",
            line_color=COLORS["gold"],
            annotation_text="90% reference",
        )
        cumulative_fig.update_yaxes(range=[0, 105])
        st.plotly_chart(
            polish_chart(cumulative_fig, 370),
            use_container_width=True,
        )

    st.markdown("#### Component score explorer")

    score_columns = [
        column for column in pc_scores.columns
        if column.startswith("PC")
    ]

    x_component, y_component = st.columns(2)
    with x_component:
        x_pc = st.selectbox(
            "Horizontal axis",
            score_columns,
            index=0,
            key="score_x",
        )
    with y_component:
        y_pc = st.selectbox(
            "Vertical axis",
            score_columns,
            index=min(1, len(score_columns) - 1),
            key="score_y",
        )

    score_plot_data = pc_scores.copy()
    score_plot_data["Year"] = (
        score_plot_data["date"].dt.year.astype(str)
    )

    score_fig = px.scatter(
        score_plot_data,
        x=x_pc,
        y=y_pc,
        color="Year",
        hover_data={"date": "|%B %Y"},
        title=f"Monthly observations: {x_pc} vs {y_pc}",
        labels={
            x_pc: f"{x_pc} score",
            y_pc: f"{y_pc} score",
        },
    )
    score_fig.update_traces(marker=dict(size=10, opacity=0.82))
    st.plotly_chart(
        polish_chart(score_fig, 470),
        use_container_width=True,
    )

    st.markdown("#### PCA loading matrix")

    loading_display = pca_loadings.copy()
    loading_display.index = [
        LABELS[variable] for variable in loading_display.index
    ]

    loading_fig = px.imshow(
        loading_display,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="Variable loadings across principal components",
        labels={
            "x": "Principal component",
            "y": "Climate variable",
            "color": "Loading",
        },
    )
    st.plotly_chart(
        polish_chart(loading_fig, 450),
        use_container_width=True,
    )

    st.markdown("#### Loading plot: PC1 and PC2")

    # Correlation loadings are displayed as arrows. The plot is
    # descriptive; axis scaling is chosen for visual readability.
    biplot_fig = go.Figure()

    biplot_fig.add_hline(
        y=0,
        line_color="#BCCCDC",
        line_dash="dot",
    )
    biplot_fig.add_vline(
        x=0,
        line_color="#BCCCDC",
        line_dash="dot",
    )

    for variable in VARIABLES:
        x_loading = float(pca_loadings.loc[variable, "PC1"])
        y_loading = float(pca_loadings.loc[variable, "PC2"])

        biplot_fig.add_trace(
            go.Scatter(
                x=[0, x_loading],
                y=[0, y_loading],
                mode="lines+markers+text",
                text=["", LABELS[variable]],
                textposition="top center",
                name=LABELS[variable],
                line=dict(width=2),
                marker=dict(size=[0, 8]),
                hovertemplate=(
                    f"{LABELS[variable]}<br>"
                    "PC1 loading: %{x:.3f}<br>"
                    "PC2 loading: %{y:.3f}<extra></extra>"
                ),
            )
        )

    biplot_fig.update_xaxes(
        title="PC1 loading",
        range=[-1.15, 1.15],
        zeroline=True,
    )
    biplot_fig.update_yaxes(
        title="PC2 loading",
        range=[-1.15, 1.15],
        zeroline=True,
        scaleanchor="x",
        scaleratio=1,
    )
    st.plotly_chart(
        polish_chart(biplot_fig, 560),
        use_container_width=True,
    )

    st.markdown(
        """
        <div class="warning-note">
        <b>Interpretation caution:</b> the sign of an entire principal
        component is arbitrary. Interpret relative loading directions and
        magnitudes. PCA identifies patterns of variance and association;
        it does not prove causation or predict future weather.
        </div>
        """,
        unsafe_allow_html=True,
    )

    eigen_csv = eigen_table.to_csv(index=False).encode("utf-8")
    scores_csv = pc_scores.to_csv(index=False).encode("utf-8")
    loadings_csv = pca_loadings.to_csv().encode("utf-8")

    download_columns = st.columns(3)
    download_columns[0].download_button(
        "Download eigenvalues",
        eigen_csv,
        file_name="pca_eigenvalues.csv",
        mime="text/csv",
    )
    download_columns[1].download_button(
        "Download component scores",
        scores_csv,
        file_name="pca_component_scores.csv",
        mime="text/csv",
    )
    download_columns[2].download_button(
        "Download loadings",
        loadings_csv,
        file_name="pca_loadings.csv",
        mime="text/csv",
    )

# ============================================================
# TAB 5 — RELATIONSHIPS
# ============================================================

with relation_tab:
    show_section(
        "Climate variable relationships",
        "Explore linear correlations and compare pairs of climate variables.",
    )

    correlation_matrix = selected_data[VARIABLES].corr()
    correlation_matrix.index = [
        LABELS[variable] for variable in correlation_matrix.index
    ]
    correlation_matrix.columns = [
        LABELS[variable] for variable in correlation_matrix.columns
    ]

    correlation_fig = px.imshow(
        correlation_matrix,
        text_auto=".2f",
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        aspect="auto",
        title="Pearson correlation matrix",
    )
    st.plotly_chart(
        polish_chart(correlation_fig, 590),
        use_container_width=True,
    )

    st.markdown("#### Explore a relationship")

    pair_left, pair_right = st.columns(2)

    with pair_left:
        x_variable = st.selectbox(
            "X variable",
            VARIABLES,
            index=0,
            format_func=lambda variable: LABELS[variable],
            key="relationship_x",
        )

    with pair_right:
        y_variable = st.selectbox(
            "Y variable",
            VARIABLES,
            index=1,
            format_func=lambda variable: LABELS[variable],
            key="relationship_y",
        )

    scatter_fig = px.scatter(
        selected_data,
        x=x_variable,
        y=y_variable,
        color=selected_data["date"].dt.year.astype(str),
        hover_data={"date": "|%B %Y"},
        title=f"{LABELS[x_variable]} vs {LABELS[y_variable]}",
        labels={
            x_variable: LABELS[x_variable],
            y_variable: LABELS[y_variable],
            "color": "Year",
        },
    )
    scatter_fig.update_traces(marker=dict(size=9, opacity=0.8))
    st.plotly_chart(
        polish_chart(scatter_fig, 470),
        use_container_width=True,
    )

    pair_correlation = selected_data[
        [x_variable, y_variable]
    ].corr().iloc[0, 1]

    st.metric(
        "Pearson correlation for selected pair",
        f"{pair_correlation:.3f}",
    )

    st.caption(
        "Correlation measures linear association. It does not establish "
        "that one climate variable causes changes in another."
    )

# ============================================================
# TAB 6 — DATA EXPLORER
# ============================================================

with data_tab:
    show_section(
        "Dataset explorer",
        "Inspect the monthly national-average records used in this analysis.",
    )

    data_kpis = st.columns(3)
    data_kpis[0].metric("Rows", f"{len(selected_data):,}")
    data_kpis[1].metric("Columns", f"{selected_data.shape[1]}")
    data_kpis[2].metric(
        "Missing climate values",
        f"{int(selected_data[VARIABLES].isna().sum().sum())}",
    )

    st.markdown("#### Monthly climate dataset")
    st.dataframe(
        selected_data,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download selected climate dataset",
        selected_data.to_csv(index=False).encode("utf-8"),
        file_name="pakistan_climate_selected_period.csv",
        mime="text/csv",
    )

    st.markdown("#### Descriptive statistics")
    descriptive = selected_data[VARIABLES].describe().T
    descriptive.index = [
        LABELS[variable] for variable in descriptive.index
    ]
    st.dataframe(
        descriptive.round(3),
        use_container_width=True,
    )

    st.markdown("#### Data quality checks")
    quality = pd.DataFrame(
        {
            "Check": [
                "Duplicate dates",
                "Missing values",
                "Non-finite numeric values",
                "First observation",
                "Last observation",
            ],
            "Result": [
                str(int(selected_data["date"].duplicated().sum())),
                str(int(selected_data[VARIABLES].isna().sum().sum())),
                str(
                    int(
                        (~np.isfinite(
                            selected_data[VARIABLES].to_numpy(dtype=float)
                        )).sum()
                    )
                ),
                selected_data["date"].min().strftime("%Y-%m-%d"),
                selected_data["date"].max().strftime("%Y-%m-%d"),
            ],
        }
    )
    st.dataframe(
        quality,
        use_container_width=True,
        hide_index=True,
    )

# ============================================================
# 10. METHODOLOGY, SCOPE AND FOOTER
# ============================================================

with st.expander("📘 Methodology, definitions and limitations"):
    st.markdown(
        """
        **Study objective**

        To explore rainfall and meteorological variability across Pakistan
        from 2015 to 2024 using Principal Component Analysis.

        **Data sources described by the project**

        - CHIRPS: rainfall data.
        - ERA5-Land: temperature, dewpoint, surface pressure and 10 m wind
          components.

        **PCA methodology**

        1. Select the six climate variables.
        2. Optionally remove each calendar month's mean for anomaly PCA.
        3. Standardize each variable using its sample standard deviation
           (`ddof=1`).
        4. Calculate the sample covariance matrix.
        5. Calculate and sort eigenvalues and eigenvectors.
        6. Calculate explained variance, component scores and loadings.

        **Important scope and interpretation limits**

        - The supplied combined table contains monthly Pakistan-wide
          spatial summaries, not province-level or grid-cell records.
        - This dashboard therefore does not claim to compare provinces
          or map regional climate differences.
        - Raw PCA retains the seasonal cycle. Seasonally adjusted PCA
          answers a different question and should be interpreted separately.
        - Surface pressure is not mean sea-level pressure.
        - U10 and V10 are signed wind components, not wind speed.
        - The rainfall anomaly shown in this dashboard is relative to the
          selected period's calendar-month mean, not a 30-year climate normal.
        - PCA is descriptive and does not establish causation or forecast
          future weather.
        """
    )

st.markdown(
    """
    <div class="footer">
        Pakistan Climate Analytics · PCA research dashboard ·
        Built with Python, Streamlit and Plotly
    </div>
    """,
    unsafe_allow_html=True,
)
