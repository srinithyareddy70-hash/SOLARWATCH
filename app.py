from data_fetcher import fetch_nasa_data
from data_processor import (
    count_events_by_day,
    classify_solar_activity,
    classify_cme_speed,
)
from analytics import daily_activity_totals
from visualizations import daily_activity_line_chart
from utils import safe_list, safe_text
from io import BytesIO
from config import NASA_API

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from io import BytesIO
import streamlit as st
import pandas as pd
import requests
import plotly.express as px
from datetime import datetime, timedelta, timezone

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="SOLARWATCH",
    page_icon="☀️",
    layout="wide"
)

st.markdown("""
<style>
.stApp { background: radial-gradient(circle at 15% 0%, #172b49 0, #0b1424 42%, #080e19 100%); }
[data-testid="stHeader"] { background: rgba(8,14,25,0.85); }
.block-container { padding-top: 1.4rem; max-width: 1500px; }
h1, h2, h3 { color: #e8f1ff; }
p, label, [data-testid="stCaptionContainer"] { color: #b8c7dc; }
[data-testid="stMetric"] { background: linear-gradient(145deg,#172943,#101d31); border: 1px solid #294363; padding: 16px; border-radius: 14px; }
[data-testid="stMetricValue"] { color: #f4f8ff; }
.stTabs [data-baseweb="tab-list"] { gap: 8px; background: #101d31; padding: 8px; border-radius: 14px; }
.stTabs [data-baseweb="tab"] { color: #c7d7ed; border-radius: 9px; padding: 10px 16px; }
.stTabs [aria-selected="true"] { background: #24466d; color: white; }
div[data-testid="stDataFrame"], div[data-testid="stPlotlyChart"] { border-radius: 12px; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style="padding:22px 26px;border:1px solid #294363;border-radius:18px;
background:linear-gradient(115deg,rgba(28,57,91,.96),rgba(13,27,46,.96));
margin-bottom:18px;">
<div style="font-size:13px;letter-spacing:3px;color:#8fc9ff;font-weight:700;">NASA SPACE WEATHER INTELLIGENCE</div>
<div style="font-size:34px;font-weight:800;color:#f4f8ff;margin-top:5px;">☀️ SOLARWATCH</div>
<div style="font-size:15px;color:#c3d5ea;margin-top:4px;">Solar Activity &amp; Space Weather Intelligence</div>
</div>
""", unsafe_allow_html=True)


# -----------------------------
# DATE RANGE CONFIGURATION
# -----------------------------

end_date = datetime.now(timezone.utc).date()

st.sidebar.title("⚙️ Dashboard Settings")

selected_days = st.sidebar.selectbox(
    "Select Analysis Period",
    options=[7, 15, 30],
    index=0,
    format_func=lambda days: f"Last {days} Days"
)

start_date = end_date - timedelta(days=selected_days - 1)


# -----------------------------
# FETCH SPACE WEATHER EVENTS
# -----------------------------

with st.spinner("Connecting to NASA space-weather database..."):

   solar_flares = fetch_nasa_data("FLR", start_date, end_date)
cmes = fetch_nasa_data("CME", start_date, end_date)
storms = fetch_nasa_data("GST", start_date, end_date)


tab_overview, tab_analytics, tab_intel, tab_reports = st.tabs([
    "☀️ Overview & Event Explorers",
    "📊 Analytics",
    "🛰️ Intelligence",
    "📄 Reports & Downloads"
])

with tab_overview:
    # -----------------------------
    # DASHBOARD METRICS
    # -----------------------------

    st.subheader("📊 Solar Activity Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Solar Flares",
        len(solar_flares)
    )

    col2.metric(
        "Coronal Mass Ejections",
        len(cmes)
    )

    col3.metric(
        "Geomagnetic Storms",
        len(storms)
    )

    st.caption(
        f"Data period: {start_date} to {end_date} (UTC)"
    )

    st.divider()


    # -----------------------------
    # GEOMAGNETIC STORM INTELLIGENCE
    # -----------------------------

    st.subheader("🧲 Geomagnetic Storm Intelligence")

    if storms:

        storm_df = pd.DataFrame(storms)

        display_columns = [
            col for col in [
                "gstID",
                "startTime",
                "allKpIndex"
            ]
            if col in storm_df.columns
        ]

        st.markdown("### 📋 Recent Geomagnetic Storm Records")

        if display_columns:
            st.dataframe(
                storm_df[display_columns],
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.markdown("### 🔍 Explore Individual Storms")

        def get_storm_label(index):
            storm = storms[index]

            storm_id = storm.get("gstID", "Unknown ID")
            storm_time = storm.get("startTime", "Unknown Time")

            return f"{storm_time} | {storm_id}"

        selected_storm_index = st.selectbox(
            "Select a geomagnetic storm:",
            options=list(range(len(storms))),
            format_func=get_storm_label,
            key="storm_selector"
        )

        selected_storm = storms[selected_storm_index]

        st.markdown("#### 🧲 Selected Storm Details")

        kp_readings = safe_list(selected_storm.get("allKpIndex"))

        kp_values = []

        for reading in kp_readings:
            kp_value = reading.get("kpIndex")

            if kp_value is not None:
                try:
                    kp_values.append(float(kp_value))
                except (ValueError, TypeError):
                    pass

        if kp_values:

            max_kp = max(kp_values)

            if max_kp >= 9:
                intensity = "Extreme Storm (G5)"
            elif max_kp >= 8:
                intensity = "Severe Storm (G4)"
            elif max_kp >= 7:
                intensity = "Strong Storm (G3)"
            elif max_kp >= 6:
                intensity = "Moderate Storm (G2)"
            elif max_kp >= 5:
                intensity = "Minor Storm (G1)"
            else:
                intensity = "Below Storm Level"

            col1, col2, col3 = st.columns(3)

            col1.metric("Maximum Kp Index", max_kp)
            col2.metric("Storm Intensity", intensity)
            col3.metric("Kp Readings", len(kp_values))

            kp_df = pd.DataFrame(kp_readings)

            if "observedTime" in kp_df.columns:

                kp_df["kpIndex"] = pd.to_numeric(
                    kp_df["kpIndex"],
                    errors="coerce"
                )

                kp_df = kp_df.dropna(subset=["kpIndex"])

                fig = px.line(
                    kp_df,
                    x="observedTime",
                    y="kpIndex",
                    markers=True,
                    title="Geomagnetic Activity — Kp Index"
                )

                fig.update_yaxes(range=[0, 9])

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


        else:
            st.info("No Kp index readings available for this storm.")

        st.write("**Storm ID:**", safe_text(selected_storm.get("gstID")))

        st.write(
            "**Start Time:**",
            selected_storm.get("startTime", "N/A")
        )

        st.write(
            "**Linked Events:**",
            ", ".join(selected_storm.get("linkedEvents") or []) or "N/A"
        )

    else:
        st.info("No geomagnetic storm records available for this period.")

    st.divider()



    # -----------------------------
    # SOLAR FLARE EXPLORER
    # -----------------------------

    st.subheader("🔥 Solar Flare Explorer")

    if solar_flares:

        flare_df = pd.DataFrame(solar_flares)

        display_columns = [
            col for col in [
                "flrID",
                "beginTime",
                "peakTime",
                "classType",
                "sourceLocation"
            ]
            if col in flare_df.columns
        ]

        st.markdown("### 📋 Recent Solar Flare Records")

        if display_columns:
            st.dataframe(
                flare_df[display_columns],
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.markdown("### 🔍 Explore Individual Solar Flares")

        def get_flare_label(index):
            flare = solar_flares[index]

            flare_id = flare.get("flrID", "Unknown ID")
            flare_class = flare.get("classType", "Unknown Class")
            flare_time = flare.get("beginTime", "Unknown Time")

            return f"{flare_class} | {flare_time} | {flare_id}"

        selected_index = st.selectbox(
            "Select a solar flare to explore:",
            options=list(range(len(solar_flares))),
            format_func=get_flare_label
        )

        selected_flare = solar_flares[selected_index]

        st.markdown("#### ☀️ Selected Solar Flare Details")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Flare Classification",
            selected_flare.get("classType") or "N/A"
        )

        col2.metric(
            "Peak Time (UTC)",
            selected_flare.get("peakTime") or "N/A"
        )

        col3.metric(
            "Active Region",
            selected_flare.get("activeRegionNum") or "N/A"
        )

        st.write("**Event ID:**", selected_flare.get("flrID", "N/A"))

        st.write(
            "**Begin Time:**",
            selected_flare.get("beginTime", "N/A")
        )

        st.write(
            "**End Time:**",
            selected_flare.get("endTime", "N/A")
        )

        st.write(
            "**Source Location:**",
            selected_flare.get("sourceLocation", "N/A")
        )

        if selected_flare.get("link"):
            st.link_button(
                "View NASA Event Details ↗",
                selected_flare["link"]
            )

    else:
        st.info("No solar flare records available for this period.")

    st.divider()



    # -----------------------------
    # CME INTELLIGENCE EXPLORER
    # -----------------------------

    st.subheader("🌍 CME Intelligence Explorer")

    if cmes:

        cme_df = pd.DataFrame(cmes)

        display_columns = [
            col for col in [
                "activityID",
                "startTime",
                "note",
                "link"
            ]
            if col in cme_df.columns
        ]

        st.markdown("### 📋 Recent CME Records")

        if display_columns:
            st.dataframe(
                cme_df[display_columns],
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.markdown("### 🔍 Explore Individual CMEs")

        def get_cme_label(index):
            cme = cmes[index]

            cme_id = cme.get("activityID", "Unknown ID")
            cme_time = cme.get("startTime", "Unknown Time")

            return f"{cme_time} | {cme_id}"

        selected_cme_index = st.selectbox(
            "Select a CME event:",
            options=list(range(len(cmes))),
            format_func=get_cme_label,
            key="cme_selector"
        )

        selected_cme = cmes[selected_cme_index]

        st.markdown("#### ☄️ Selected CME Details")

        # NASA DONKI stores speed and angle
        # inside the cmeAnalyses list.

        analyses = selected_cme.get("cmeAnalyses") or []

        if analyses:

            analysis = analyses[0]

            speed = analysis.get("speed")
            half_angle = analysis.get("halfAngle")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Estimated Speed",
                f"{speed} km/s" if speed is not None else "N/A"
            )

            col2.metric(
                "Half Angle",
                f"{half_angle}°" if half_angle is not None else "N/A"
            )

            col3.metric(
                "Analysis Type",
                analysis.get("type", "N/A")
            )

            st.write(
                "**Measurement Time:**",
                analysis.get("time21_5", "N/A")
            )

            st.write(
                "**Catalog:**",
                analysis.get("catalog", "N/A")
            )

        else:
            st.info(
                "No CME analysis data is available for this event."
            )

        st.write(
            "**CME Event ID:**",
            selected_cme.get("activityID", "N/A")
        )

        st.write(
            "**Start Time:**",
            selected_cme.get("startTime", "N/A")
        )

        st.write(
            "**Source Location:**",
            selected_cme.get("sourceLocation", "N/A")
        )

        st.write(
            "**Linked Solar Events:**",
            ", ".join(selected_cme.get("linkedEvents") or []) or "N/A"
        )

        st.write(
            "**Event Notes:**",
            selected_cme.get("note", "No notes available")
        )

        if selected_cme.get("link"):
            st.link_button(
                "View NASA CME Details ↗",
                selected_cme["link"]
            )

    else:
        st.info("No CME records available for this period.")

    st.divider()



with tab_analytics:
    # -----------------------------
    # SOLAR ACTIVITY CHART
    # -----------------------------

    st.subheader("📈 Solar Flare Activity")

    if solar_flares:

        chart_df = pd.DataFrame(solar_flares)

        if "beginTime" in chart_df.columns:

            chart_df["beginTime"] = pd.to_datetime(
                chart_df["beginTime"],
                errors="coerce"
            )

            chart_df = chart_df.dropna(subset=["beginTime"])

            if not chart_df.empty:

                chart_df["Date"] = (
                    chart_df["beginTime"].dt.date.astype(str)
                )

                daily_activity = (
                    chart_df.groupby("Date")
                    .size()
                    .reset_index(name="Number of Flares")
                )

                fig = px.bar(
                    daily_activity,
                    x="Date",
                    y="Number of Flares",
                    title="Daily Solar Flare Activity"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

    else:
        st.info("Chart will appear when solar flare data is available.")


    # -----------------------------
    # SOLAR FLARE CLASSIFICATION ANALYSIS
    # -----------------------------

    st.divider()

    st.subheader("📊 Solar Flare Classification Analysis")

    if solar_flares:

        classification_df = pd.DataFrame(solar_flares)

        if "classType" in classification_df.columns:

            # Extract B, C, M or X from the classType value
            classification_df["Flare Class"] = (
                classification_df["classType"]
                .fillna("")
                .astype(str)
                .str.strip()
                .str.upper()
                .str.extract(r"^([ABCMX])", expand=False)
            )

            classification_counts = (
                classification_df["Flare Class"]
                .value_counts()
                .reindex(["A", "B", "C", "M", "X"], fill_value=0)
                .reset_index()
            )

            classification_counts.columns = [
                "Flare Class",
                "Number of Flares"
            ]

            col1, col2 = st.columns(2)

            with col1:

                fig = px.pie(
                    classification_counts,
                    names="Flare Class",
                    values="Number of Flares",
                    title="Solar Flare Class Distribution",
                    hole=0.45
                )

                fig.update_traces(
                    textinfo="label+percent",
                    hovertemplate=(
                        "Class: %{label}<br>"
                        "Flares: %{value}<br>"
                        "Percentage: %{percent}<extra></extra>"
                    )
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            with col2:

                fig = px.bar(
                    classification_counts,
                    x="Flare Class",
                    y="Number of Flares",
                    title="Number of Flares by Classification",
                    text="Number of Flares"
                )

                fig.update_layout(
                    xaxis_title="Solar Flare Class",
                    yaxis_title="Number of Flares"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            st.markdown("### 📋 Classification Summary")

            st.dataframe(
                classification_counts,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("Solar flare classification data is unavailable.")

    else:
        st.info("No solar flare data available for classification analysis.")


    # -----------------------------
    # CME SPEED ANALYTICS
    # -----------------------------

    st.divider()

    st.subheader("☄️ CME Speed Analytics")

    cme_analysis_records = []

    for cme in cmes:

        analyses = cme.get("cmeAnalyses") or []

        if analyses:

            # Prefer NASA's most accurate analysis
            selected_analysis = next(
                (
                    analysis for analysis in analyses
                    if analysis.get("isMostAccurate") is True
                ),
                analyses[0]
            )

            cme_analysis_records.append({
                "CME ID": cme.get("activityID", "Unknown"),
                "Start Time": cme.get("startTime", "N/A"),
                "Speed (km/s)": selected_analysis.get("speed"),
                "Half Angle": selected_analysis.get("halfAngle"),
                "Analysis Type": selected_analysis.get("type", "N/A")
            })


    if cme_analysis_records:

        speed_df = pd.DataFrame(cme_analysis_records)

        speed_df["Speed (km/s)"] = pd.to_numeric(
            speed_df["Speed (km/s)"],
            errors="coerce"
        )

        valid_speed_df = speed_df.dropna(
            subset=["Speed (km/s)"]
        ).copy()

        if not valid_speed_df.empty:

            average_speed = valid_speed_df["Speed (km/s)"].mean()

            maximum_speed = valid_speed_df["Speed (km/s)"].max()

            minimum_speed = valid_speed_df["Speed (km/s)"].min()

            fastest_cme = valid_speed_df.loc[
                valid_speed_df["Speed (km/s)"].idxmax()
            ]

            # CME speed metrics

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Average CME Speed",
                f"{average_speed:.1f} km/s"
            )

            col2.metric(
                "Maximum CME Speed",
                f"{maximum_speed:.1f} km/s"
            )

            col3.metric(
                "Minimum CME Speed",
                f"{minimum_speed:.1f} km/s"
            )

            st.markdown("### 🏆 Fastest Recorded CME")

            st.write(
                "**CME Event ID:**",
                fastest_cme["CME ID"]
            )

            st.write(
                "**Start Time:**",
                fastest_cme["Start Time"]
            )

            st.write(
                "**Speed:**",
                f"{fastest_cme['Speed (km/s)']:.1f} km/s"
            )

            st.divider()

            # Compare CME speeds

            st.markdown("### 📈 CME Speed Comparison")

            chart_df = valid_speed_df.nlargest(
                10,
                "Speed (km/s)"
            ).sort_values("Speed (km/s)", ascending=True)

            fig = px.bar(
                chart_df,
                x="Speed (km/s)",
                y="CME ID",
                orientation="h",
                title="Top 10 Fastest CMEs",
                hover_data=["Start Time", "Half Angle"]
            )

            fig.update_layout(
                xaxis_title="Speed (km/s)",
                yaxis_title="CME Event",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            st.markdown("### 📋 CME Speed Records")

            st.dataframe(
                valid_speed_df.sort_values(
                    "Speed (km/s)",
                    ascending=False
                ),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "CME records were found, but no valid speed measurements are available."
            )

    else:

        st.info(
            "No CME analysis records available for this period."
        )

    # -----------------------------
    # DAILY SPACE WEATHER COMPARISON
    # -----------------------------

    st.divider()


    # ==========================================
    # MISSION 009: CME SPEED DISTRIBUTION
    # ==========================================

    st.subheader("📊 CME Speed Distribution Analysis")

    if "Speed (km/s)" in speed_df.columns:
        speed_df["Speed (km/s)"] = pd.to_numeric(
            speed_df["Speed (km/s)"],
            errors="coerce"
        )

        speed_df = speed_df.dropna(subset=["Speed (km/s)"])

        if not speed_df.empty:
            fig = px.histogram(
                speed_df,
                x="Speed (km/s)",
                nbins=15,
                title="Distribution of CME Speeds",
                labels={"Speed (km/s)": "CME Speed (km/s)"}
            )

            st.plotly_chart(fig, use_container_width=True)

        speed_df = speed_df.dropna(subset=["Speed (km/s)"])

        if not speed_df.empty:
            fig = px.histogram(
                speed_df,
                x="Speed (km/s)",
                nbins=15,
                title="Distribution of CME Speeds",
                labels={"Speed (km/s)": "CME Speed (km/s)"}
            )

            st.plotly_chart(
        fig,
        use_container_width=True,
        key="cme_speed_distribution_chart"
    )

            speed_df = speed_df.dropna(subset=["Speed (km/s)"])

            if not speed_df.empty:

                fig = px.histogram(
                    speed_df,
                    x="Speed (km/s)",
                    nbins=15,
                    title="Distribution of CME Speeds",
                    labels={
                        "Speed": "CME Speed (km/s)",
                        "count": "Number of CMEs"
                    }
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

                st.write(
                    "This histogram shows how CME speeds "
                    "are distributed across the selected period."
                )

            else:

                st.info("No valid CME speed values available.")

        else:

            st.warning("CME speed data is unavailable.")

    else:

        st.info("No CME analysis records available.")


    st.subheader("🌍 Daily Space Weather Activity Comparison")

    # Create date range
    date_range = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )

    daily_df = pd.DataFrame({
        "Date": date_range,
        "Solar Flares": 0,
        "CMEs": 0,
        "Geomagnetic Storms": 0
    })

    # Count solar flares
    for flare in solar_flares:
        event_date = flare.get("beginTime", "")[:10]

        if event_date:
            daily_df.loc[
                daily_df["Date"].dt.strftime("%Y-%m-%d") == event_date,
                "Solar Flares"
            ] += 1

    # Count CMEs
    for cme in cmes:
        event_date = cme.get("startTime", "")[:10]

        if event_date:
            daily_df.loc[
                daily_df["Date"].dt.strftime("%Y-%m-%d") == event_date,
                "CMEs"
            ] += 1

    # Count geomagnetic storms
    for storm in storms:
        event_date = storm.get("startTime", "")[:10]

        if event_date:
            daily_df.loc[
                daily_df["Date"].dt.strftime("%Y-%m-%d") == event_date,
                "Geomagnetic Storms"
            ] += 1

    # Convert date for display
    daily_df["Date"] = daily_df["Date"].dt.strftime("%Y-%m-%d")

    # Display comparison chart
    comparison_df = daily_df.melt(
        id_vars="Date",
        var_name="Event Type",
        value_name="Event Count"
    )

    fig = px.bar(
        comparison_df,
        x="Date",
        y="Event Count",
        color="Event Type",
        barmode="group",
        title="Daily Solar and Space Weather Events"
    )

    st.plotly_chart(fig, use_container_width=True)

    # Display records
    st.markdown("### 📋 Daily Activity Records")

    st.dataframe(
        daily_df,
        use_container_width=True,
        hide_index=True
    )


    # ==========================================
    # MISSION 009: ADVANCED SOLAR ACTIVITY ANALYTICS
    # ==========================================

    st.divider()

    st.header("📈 Advanced Solar Activity Analytics")

    st.write(
        "Analyze daily solar flares, CMEs, and geomagnetic "
        "storms using NASA DONKI records."
    )

    # Advanced Analytics Summary Metrics

    total_flares = len(solar_flares)
    total_cmes = len(cmes)
    total_storms = len(storms)

    st.subheader("📊 Solar Activity Analytics Summary")

    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            label="☀️ Total Solar Flares",
            value=total_flares
        )

    with metric2:
        st.metric(
            label="🌌 Total CMEs",
            value=total_cmes
        )

    with metric3:
        st.metric(
            label="🧲 Total Geomagnetic Storms",
            value=total_storms
        )

    st.divider()

    # Prepare daily activity data using data_processor.py
    daily_analysis_df = count_events_by_day(
        solar_flares, cmes, storms, start_date, end_date
    )

    # Display daily solar activity trend
    st.subheader("☀️ Daily Solar Activity Trends")

    fig = daily_activity_line_chart(daily_analysis_df)

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # Display daily activity data
    st.subheader("📋 Advanced Daily Activity Records")

    st.dataframe(
        daily_analysis_df,
        use_container_width=True,
        hide_index=True
    )


    # ==========================================
    # ADVANCED SOLAR ACTIVITY STATISTICAL INSIGHTS
    # ==========================================

    st.divider()

    st.subheader("🧠 Advanced Solar Activity Insights")

    # Calculate average daily activity
    avg_daily_flares = daily_analysis_df["Solar Flares"].mean()
    avg_daily_cmes = daily_analysis_df["CMEs"].mean()

    # Find the day with maximum solar activity
    daily_analysis_df = daily_activity_totals(daily_analysis_df)


    # ==========================================
    # SOLAR ACTIVITY INTENSITY CLASSIFICATION
    # ==========================================

    st.subheader("🌡️ Daily Solar Activity Intensity")

    # Classify daily solar activity
    def classify_solar_activity(total):
        if total <= 2:
            return "Low Activity"
        elif total <= 5:
            return "Moderate Activity"
        else:
            return "High Activity"

    daily_analysis_df["Activity Level"] = (
        daily_analysis_df["Total Activity"].apply(
            classify_solar_activity
        )
    )

    # Display classification chart
    intensity_counts = (
        daily_analysis_df["Activity Level"]
        .value_counts()
        .reindex(
            ["Low Activity", "Moderate Activity", "High Activity"],
            fill_value=0
        )
        .reset_index()
    )

    intensity_counts.columns = [
        "Activity Level",
        "Number of Days"
    ]

    fig_intensity = px.bar(
        intensity_counts,
        x="Activity Level",
        y="Number of Days",
        color="Activity Level",
        title="Daily Solar Activity Intensity Distribution",
        text="Number of Days"
    )

    st.plotly_chart(
        fig_intensity,
        use_container_width=True
    )

    # Display classified daily records
    st.subheader("📋 Daily Activity Classification Records")


    st.dataframe(
        daily_analysis_df[
            [
                "Date",
                "Total Activity",
                "Activity Level"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


    # ==========================================
    # SOLAR ACTIVITY CALENDAR HEATMAP
    # ==========================================

    st.divider()

    st.subheader("🗓️ Solar Activity Calendar Heatmap")

    # Prepare calendar heatmap data
    calendar_df = daily_analysis_df.copy()

    calendar_df["Date"] = pd.to_datetime(
        calendar_df["Date"]
    )

    calendar_df["Day"] = calendar_df["Date"].dt.day
    calendar_df["Month"] = calendar_df["Date"].dt.strftime("%b")

    # Create calendar heatmap
    fig_calendar = px.density_heatmap(
        calendar_df,
        x="Day",
        y="Month",
        z="Total Activity",
        histfunc="avg",
        text_auto=True,
        color_continuous_scale="YlOrRd",
        title="Daily Solar Activity Calendar Heatmap",
        labels={
            "Day": "Day of Month",
            "Month": "Month",
            "Total Activity": "Recorded Solar Events"
        }
    )

    fig_calendar.update_layout(
        xaxis=dict(dtick=1),
        yaxis=dict(autorange="reversed")
    )

    st.plotly_chart(
        fig_calendar,
        use_container_width=True
    )

    st.caption(
        "Darker and warmer colors indicate higher recorded "
        "solar event counts. This is an educational visualization."
    )


    # ==========================================
    # SOLAR ACTIVITY TREND FORECASTING
    # ==========================================

    st.divider()

    st.subheader("🔮 CME Activity Trend Estimation")

    # Calculate historical daily CME activity
    cme_daily_data = daily_analysis_df[
        ["Date", "CMEs"]
    ].copy()

    # Calculate 3-day moving average
    cme_daily_data["3-Day Moving Average"] = (
        cme_daily_data["CMEs"]
        .rolling(window=3, min_periods=1)
        .mean()
    )

    # Estimate next day's CME activity
    estimated_cmes = (
        cme_daily_data["CMEs"]
        .tail(3)
        .mean()
    )

    st.metric(
        label="Estimated CME Events for Next Day",
        value=f"{estimated_cmes:.2f}"
    )

    # Display historical trend
    fig_forecast = px.line(
        cme_daily_data,
        x="Date",
        y=["CMEs", "3-Day Moving Average"],
        markers=True,
        title="CME Activity and Moving Average Trend"
    )

    st.plotly_chart(
        fig_forecast,
        use_container_width=True
    )

    st.caption(
        "Estimation uses the average of the last three recorded "
        "daily CME counts. It is a simple statistical baseline, "
        "not a validated space-weather forecast."
    )


    # ==========================================
    # SOLAR FLARE VS CME ACTIVITY COMPARISON
    # ==========================================

    st.divider()

    st.subheader("🔬 Solar Flare vs CME Activity Analysis")

    # Prepare comparison dataset
    comparison_df = daily_analysis_df[
        ["Date", "Solar Flares", "CMEs"]
    ].copy()

    # Create scatter plot
    fig_comparison = px.scatter(
        comparison_df,
        x="Solar Flares",
        y="CMEs",
        hover_data=["Date"],
        size="CMEs",
        title="Daily Solar Flare and CME Activity Comparison",
        labels={
            "Solar Flares": "Daily Solar Flares",
            "CMEs": "Daily CME Events"
        }
    )

    st.plotly_chart(
        fig_comparison,
        use_container_width=True
    )

    # Calculate correlation when data varies
    if (
        len(comparison_df) >= 2
        and comparison_df["Solar Flares"].nunique() > 1
        and comparison_df["CMEs"].nunique() > 1
    ):

        correlation = comparison_df[
            ["Solar Flares", "CMEs"]
        ].corr().iloc[0, 1]

        st.metric(
            "Flare-CME Count Correlation",
            f"{correlation:.3f}"
        )

        if correlation > 0.5:
            st.info(
                "A positive association was observed "
                "between daily flare counts and CME counts."
            )

        elif correlation < -0.5:
            st.info(
                "A negative association was observed "
                "between daily flare counts and CME counts."
            )

        else:
            st.info(
                "The daily counts show a weak or moderate "
                "linear association."
            )

    else:
        st.info(
            "Insufficient variation in daily event counts "
            "to calculate a meaningful correlation."
        )

    st.caption(
        "Correlation between daily event counts does not establish "
        "a physical connection or confirm that a particular flare "
        "caused a CME."
    )



with tab_intel:
    # ==========================================
    # MISSION 009: AUTOMATED INTELLIGENCE REPORT
    # ==========================================

    st.divider()

    st.header("🧠 Solar Activity Intelligence Report")

    if not daily_analysis_df.empty:

        # Calculate report statistics
        total_events = int(
            daily_analysis_df["Total Activity"].sum()
        )

        average_activity = (
            daily_analysis_df["Total Activity"].mean()
        )

        most_active_day = daily_analysis_df.loc[
            daily_analysis_df["Total Activity"].idxmax()
        ]

        dominant_level = (
            daily_analysis_df["Activity Level"]
            .value_counts()
            .idxmax()
        )

        # Display report metrics
        st.subheader("📊 Intelligence Report Overview")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Total Recorded Events",
                total_events
            )

        with col2:
            st.metric(
                "Average Daily Events",
                round(average_activity, 2)
            )

        with col3:
            st.metric(
                "Dominant Activity Level",
                dominant_level
            )

        # Generate automated report
        st.subheader("📝 Automated Solar Activity Report")

        st.write(
            f"During the selected analysis period, "
            f"NASA DONKI recorded {total_events} solar events."
        )

        st.write(
            f"The highest recorded daily activity occurred on "
            f"{most_active_day['Date']}, with "
            f"{int(most_active_day['Total Activity'])} events."
        )

        st.write(
            f"The average daily recorded activity was "
            f"{average_activity:.2f} events."
        )

        st.write(
            f"The most frequently observed activity category "
            f"was {dominant_level}."
        )

        # Overall activity interpretation
        st.subheader("🔍 Overall Activity Assessment")

        if dominant_level == "High Activity":
            st.warning(
                "High recorded event counts were common "
                "during the selected period."
            )

        elif dominant_level == "Moderate Activity":
            st.info(
                "Moderate recorded event counts were common "
                "during the selected period."
            )

        else:
            st.success(
                "Low recorded event counts were common "
                "during the selected period."
            )

        st.caption(
            "This automated report summarizes recorded event counts. "
            "It is not an official NASA space-weather forecast "
            "or an assessment of actual Earth-impact risk."
        )

    else:
        st.info(
            "No solar activity records are available "
            "for generating the intelligence report."
        )


    if not daily_analysis_df.empty:

        max_activity_day = daily_analysis_df.loc[
            daily_analysis_df["Total Activity"].idxmax()
        ]

        # Calculate percentage of active days
        active_days = (
            daily_analysis_df["Total Activity"] > 0
        ).sum()

        total_days = len(daily_analysis_df)

        active_day_percentage = (
            (active_days / total_days) * 100
            if total_days > 0 else 0
        )

        # Display statistical metrics
        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Average Daily Solar Flares",
                round(avg_daily_flares, 2)
            )

            st.metric(
                "Average Daily CMEs",
                round(avg_daily_cmes, 2)
            )

        with col2:
            st.metric(
                "Days With Solar Activity",
                f"{active_days}/{total_days}"
            )

            st.metric(
                "Active Day Percentage",
                f"{active_day_percentage:.2f}%"
            )

        # Display highest activity day
        st.subheader("🏆 Highest Solar Activity Day")

        st.write(
            f"**Date:** {max_activity_day['Date']}"
        )

        st.write(
            f"**Total Recorded Events:** "
            f"{int(max_activity_day['Total Activity'])}"
        )

    else:
        st.info("No daily solar activity data available.")


    # ==========================================
    # MISSION 007: SOLAR EVENT CORRELATION
    # ==========================================

    st.divider()

    st.header("🔗 Solar Event Correlation Intelligence")

    st.write(
        "Explore potential relationships between solar flares "
        "and Coronal Mass Ejections (CMEs)."
    )

    # Prepare event DataFrames
    flare_df = pd.DataFrame(solar_flares)
    cme_df = pd.DataFrame(cmes)

    st.subheader("📊 Event Data Overview")

    col1, col2 = st.columns(2)

    col1.metric("Solar Flares Available", len(flare_df))
    col2.metric("CMEs Available", len(cme_df))

    # Initialize correlation results
    correlation_df = pd.DataFrame()

    # Compare solar flare and CME timestamps
    st.subheader("🔍 Potential Solar Event Associations")

    if not flare_df.empty and not cme_df.empty:

        correlations = []

        # Convert timestamps
        if "beginTime" in flare_df.columns and "startTime" in cme_df.columns:

            flare_df["beginTime"] = pd.to_datetime(
                flare_df["beginTime"],
                errors="coerce",
                utc=True
            )

            cme_df["startTime"] = pd.to_datetime(
                cme_df["startTime"],
                errors="coerce",
                utc=True
            )

            # Compare every flare with every CME
            for _, flare in flare_df.iterrows():

                for _, cme in cme_df.iterrows():

                    if pd.notna(flare["beginTime"]) and pd.notna(cme["startTime"]):

                        time_difference = abs(
                            (
                                cme["startTime"] - flare["beginTime"]
                            ).total_seconds()
                        ) / 60

                        # Six-hour comparison window
                        if time_difference <= 360:

                            if time_difference <= 60:
                                correlation_level = "High"

                            elif time_difference <= 180:
                                correlation_level = "Moderate"

                            else:
                                correlation_level = "Low"

                            correlations.append({
                                "Flare Time": flare["beginTime"],
                                "CME Time": cme["startTime"],
                                "Time Difference (Minutes)": round(
                                    time_difference, 2
                                ),
                                "Temporal Proximity": correlation_level
                            })

            # Display correlation results
            if correlations:

                correlation_df = pd.DataFrame(correlations)

                st.success(
                    f"Found {len(correlation_df)} potential "
                    "time-based associations!"
                )

                st.dataframe(
                    correlation_df,
                    use_container_width=True,
                    hide_index=True
                )

                # Temporal Proximity Distribution Chart
                st.subheader("📊 Temporal Proximity Distribution")

                proximity_counts = (
                    correlation_df["Temporal Proximity"]
                    .value_counts()
                    .reindex(
                        ["High", "Moderate", "Low"],
                        fill_value=0
                    )
                    .reset_index()
                )

                proximity_counts.columns = [
                    "Temporal Proximity",
                    "Number of Associations"
                ]

                fig = px.bar(
                    proximity_counts,
                    x="Temporal Proximity",
                    y="Number of Associations",
                    color="Temporal Proximity",
                    text="Number of Associations",
                    title="Solar Event Temporal Proximity Analysis"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No potential associations found within 6 hours."
                )

        else:

            st.warning(
                "Required event timestamp columns are unavailable."
            )

    else:

        st.warning(
            "Insufficient solar event data for comparison."
        )



    # ==========================================
    # MISSION 008 - STEP 2
    # CME THREAT INTELLIGENCE
    # ==========================================

    st.divider()

    st.subheader("☄️ CME Threat Intelligence")

    if cme_analysis_records:

        cme_threat_df = pd.DataFrame(cme_analysis_records)

        cme_threat_df["Speed (km/s)"] = pd.to_numeric(
            cme_threat_df["Speed (km/s)"],
            errors="coerce"
        )

        cme_threat_df = cme_threat_df.dropna(
            subset=["Speed (km/s)"]
        ).copy()

        if not cme_threat_df.empty:

            # Classify CME speeds
            def classify_cme_speed(speed):

                if speed >= 1000:
                    return "High"

                elif speed >= 500:
                    return "Moderate"

                else:
                    return "Low"

            cme_threat_df["Speed Category"] = (
                cme_threat_df["Speed (km/s)"]
                .apply(classify_cme_speed)
            )

            # Count speed categories
            threat_counts = (
                cme_threat_df["Speed Category"]
                .value_counts()
                .reindex(["High", "Moderate", "Low"], fill_value=0)
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("High Speed CMEs", int(threat_counts["High"]))
            col2.metric("Moderate Speed CMEs", int(threat_counts["Moderate"]))
            col3.metric("Low Speed CMEs", int(threat_counts["Low"]))

            # Display speed classification chart
            threat_chart_df = threat_counts.reset_index()

            threat_chart_df.columns = [
                "Speed Category",
                "Number of CMEs"
            ]

            fig = px.bar(
                threat_chart_df,
                x="Speed Category",
                y="Number of CMEs",
                color="Speed Category",
                text="Number of CMEs",
                title="CME Speed Category Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Intelligence summary
            fastest_cme = cme_threat_df.loc[
                cme_threat_df["Speed (km/s)"].idxmax()
            ]

            st.markdown("### 🔍 CME Intelligence Summary")

            st.info(
                f"Fastest CME speed: "
                f"{fastest_cme['Speed (km/s)']:.1f} km/s"
            )

            st.write(
                f"High-speed CMEs detected: {int(threat_counts['High'])}"
            )

            st.write(
                f"Moderate-speed CMEs detected: {int(threat_counts['Moderate'])}"
            )

            st.write(
                f"Low-speed CMEs detected: {int(threat_counts['Low'])}"
            )

            st.caption(
                "Speed categories are educational screening thresholds. "
                "CME speed alone cannot determine Earth impact or threat."
            )

        else:
            st.warning("No valid CME speed measurements available.")

    else:
        st.warning("No CME analysis records available.")


    # ==========================================
    # MISSION 008 - STEP 3
    # GEOMAGNETIC STORM INTELLIGENCE
    # ==========================================

    st.divider()

    st.subheader("🧲 Geomagnetic Storm Intelligence & Insights")

    if storms:

        storm_intelligence_records = []

        for storm in storms:

            kp_readings = storm.get("allKpIndex") or []

            kp_values = []

            for reading in kp_readings:

                try:
                    value = float(reading.get("kpIndex"))
                    kp_values.append(value)

                except (ValueError, TypeError, AttributeError):
                    continue

            if kp_values:

                max_kp = max(kp_values)

                # Classify storm intensity
                if max_kp >= 9:
                    category = "G5 - Extreme"

                elif max_kp >= 8:
                    category = "G4 - Severe"

                elif max_kp >= 7:
                    category = "G3 - Strong"

                elif max_kp >= 6:
                    category = "G2 - Moderate"

                elif max_kp >= 5:
                    category = "G1 - Minor"

                else:
                    category = "Below G1"

                storm_intelligence_records.append({
                    "Storm ID": storm.get("gstID", "Unknown"),
                    "Start Time": storm.get("startTime", "N/A"),
                    "Maximum Kp": max_kp,
                    "Storm Category": category
                })

        if storm_intelligence_records:

            storm_intelligence_df = pd.DataFrame(
                storm_intelligence_records
            )

            st.markdown("### 📊 Storm Severity Overview")

            category_order = [
                "Below G1",
                "G1 - Minor",
                "G2 - Moderate",
                "G3 - Strong",
                "G4 - Severe",
                "G5 - Extreme"
            ]

            severity_counts = (
                storm_intelligence_df["Storm Category"]
                .value_counts()
                .reindex(category_order, fill_value=0)
                .reset_index()
            )

            severity_counts.columns = [
                "Storm Category",
                "Number of Storms"
            ]

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Storms Analyzed",
                len(storm_intelligence_df)
            )

            col2.metric(
                "Maximum Kp Recorded",
                f"{storm_intelligence_df['Maximum Kp'].max():.1f}"
            )

            col3.metric(
                "G3 or Higher Storms",
                int(
                    storm_intelligence_df["Maximum Kp"].ge(7).sum()
                )
            )

            # Storm severity distribution
            fig = px.bar(
                severity_counts,
                x="Storm Category",
                y="Number of Storms",
                color="Storm Category",
                text="Number of Storms",
                title="Geomagnetic Storm Severity Distribution"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Identify strongest geomagnetic storm
            strongest_storm = storm_intelligence_df.loc[
                storm_intelligence_df["Maximum Kp"].idxmax()
            ]

            st.markdown("### 🏆 Strongest Geomagnetic Storm")

            st.success(
                f"Strongest Storm: {strongest_storm['Storm Category']}"
            )

            st.write(
                "**Storm ID:**",
                strongest_storm["Storm ID"]
            )

            st.write(
                "**Maximum Kp Index:**",
                strongest_storm["Maximum Kp"]
            )

            st.write(
                "**Start Time:**",
                strongest_storm["Start Time"]
            )

            # Detailed storm intelligence table
            st.markdown("### 📋 Storm Intelligence Records")

            st.dataframe(
                storm_intelligence_df,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Classification uses the NOAA geomagnetic storm scale. "
                "Peak Kp indicates the highest recorded intensity "
                "within each storm record."
            )

        else:
            st.info(
                "No valid Kp index measurements available for analysis."
            )

    else:
        st.warning("No geomagnetic storm records available.")


    # ==========================================
    # MISSION 008 - STEP 4
    # SOLAR EVENT CORRELATION INSIGHTS
    # ==========================================

    st.divider()
    st.subheader("🔗 Solar Event Correlation Insights")

    if (
        "correlation_df" in locals()
        and isinstance(correlation_df, pd.DataFrame)
        and not correlation_df.empty
    ):

        # Create a safe copy of existing correlation results
        insight_df = correlation_df.copy()

        # Convert time difference into numeric values
        insight_df["Time Difference (Minutes)"] = pd.to_numeric(
            insight_df["Time Difference (Minutes)"],
            errors="coerce"
        )

        insight_df = insight_df.dropna(
            subset=["Time Difference (Minutes)"]
        )

        if not insight_df.empty:

            # Count temporal proximity categories
            proximity_order = ["High", "Moderate", "Low"]

            insight_counts = (
                insight_df["Temporal Proximity"]
                .value_counts()
                .reindex(proximity_order, fill_value=0)
            )

            st.markdown("### 📊 Correlation Overview")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Associations",
                len(insight_df)
            )

            col2.metric(
                "High Proximity",
                int(insight_counts["High"])
            )

            col3.metric(
                "Moderate + Low",
                int(insight_counts["Moderate"] + insight_counts["Low"])
            )

            # Display proximity distribution
            chart_df = insight_counts.reset_index()
            chart_df.columns = [
                "Temporal Proximity",
                "Number of Associations"
            ]

            fig = px.bar(
                chart_df,
                x="Temporal Proximity",
                y="Number of Associations",
                color="Temporal Proximity",
                text="Number of Associations",
                title="Solar Flare and CME Correlation Insights"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            # Identify the closest flare-CME pair
            closest_pair = insight_df.loc[
                insight_df["Time Difference (Minutes)"].idxmin()
            ]

            st.markdown("### 🏆 Closest Solar Event Association")

            st.write(
                "**Solar Flare Time:**",
                closest_pair["Flare Time"]
            )

            st.write(
                "**CME Time:**",
                closest_pair["CME Time"]
            )

            st.write(
                "**Time Difference:**",
                f"{closest_pair['Time Difference (Minutes)']:.2f} minutes"
            )

            st.write(
                "**Temporal Proximity:**",
                closest_pair["Temporal Proximity"]
            )

            # Generate an automated interpretation
            st.markdown("### 🧠 Automated Correlation Interpretation")

            high_count = int(insight_counts["High"])
            total_count = len(insight_df)

            if high_count > 0:
                st.success(
                    f"{high_count} high-proximity association(s) "
                    "were identified between solar flares and CMEs."
                )
            else:
                st.info(
                    "No high-proximity associations were identified. "
                    "The detected associations have moderate or low proximity."
                )

            st.write(
                f"SolarWatch identified {total_count} potential "
                "time-based associations within the 6-hour comparison window."
            )

            st.caption(
                "These results indicate temporal proximity only. "
                "They do not establish physical causation or confirm "
                "that a CME was directed toward Earth."
            )

        else:
            st.info("No valid time differences available for correlation analysis.")

    else:
        st.info(
            "No solar flare-CME associations are currently available "
            "for intelligence analysis."
        )


    # ==========================================

with tab_reports:
    # PDF REPORT GENERATOR
    # ==========================================

    def generate_solarwatch_pdf():

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=40,
            leftMargin=40,
            topMargin=40,
            bottomMargin=40
        )

        styles = getSampleStyleSheet()

        story = []

        # Report title
        story.append(
            Paragraph(
                "SOLARWATCH",
                styles["Title"]
            )
        )

        story.append(
            Paragraph(
                "Solar Activity Intelligence Report",
                styles["Heading2"]
            )
        )

        story.append(Spacer(1, 0.3 * inch))

        # Analysis period
        story.append(
            Paragraph(
                f"Analysis Period: {start_date} to {end_date}",
                styles["Normal"]
            )
        )

        story.append(Spacer(1, 0.2 * inch))

        # Solar activity overview
        story.append(
            Paragraph(
                "Solar Activity Overview",
                styles["Heading2"]
            )
        )

        overview_data = [
            ["Event Category", "Total Records"],
            ["Solar Flares", str(len(solar_flares))],
            ["Coronal Mass Ejections", str(len(cmes))],
            ["Geomagnetic Storms", str(len(storms))]
        ]

        overview_table = Table(
            overview_data,
            colWidths=[250, 150]
        )

        overview_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 8),
            ])
        )

        story.append(overview_table)

        story.append(Spacer(1, 0.3 * inch))

        # Daily analytics
        story.append(
            Paragraph(
                "Daily Solar Activity Records",
                styles["Heading2"]
            )
        )

        daily_data = [
            ["Date", "Flares", "CMEs", "Storms"]
        ]

        for _, row in daily_analysis_df.iterrows():

            daily_data.append([
                str(row["Date"]),
                str(row["Solar Flares"]),
                str(row["CMEs"]),
                str(row["Geomagnetic Storms"])
            ])

        daily_table = Table(
            daily_data,
            repeatRows=1
        )

        daily_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("PADDING", (0, 0), (-1, -1), 6),
            ])
        )

        story.append(daily_table)

        story.append(Spacer(1, 0.3 * inch))

        # Report disclaimer
        story.append(
            Paragraph(
                "Data Source: NASA DONKI. "
                "This report is intended for educational "
                "and research purposes. It is not an "
                "official space-weather forecast.",
                styles["Italic"]
            )
        )

        document.build(story)

        buffer.seek(0)

        return buffer.getvalue()



    # ==========================================
    # MISSION 010: DATA EXPORT CENTER
    # ==========================================

    st.divider()

    st.header("📥 SolarWatch Data Export Center")

    st.write(
        "Download NASA DONKI solar activity records "
        "for offline analysis and research."
    )

    # Solar Flare CSV Export
    st.subheader("☀️ Solar Flare Data")

    if solar_flares:

        flare_export_df = pd.DataFrame(solar_flares)

        st.download_button(
            label="⬇️ Download Solar Flare CSV",
            data=flare_export_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="solar_flares.csv",
            mime="text/csv"
        )

    else:
        st.info("No solar flare records available.")

    # CME CSV Export
    st.subheader("☄️ CME Data")

    if cmes:

        cme_export_df = pd.DataFrame(cmes)

        st.download_button(
            label="⬇️ Download CME CSV",
            data=cme_export_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="cme_records.csv",
            mime="text/csv"
        )

    else:
        st.info("No CME records available.")

    # Geomagnetic Storm CSV Export
    st.subheader("🧲 Geomagnetic Storm Data")

    if storms:

        storm_export_df = pd.DataFrame(storms)

        st.download_button(
            label="⬇️ Download Geomagnetic Storm CSV",
            data=storm_export_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="geomagnetic_storms.csv",
            mime="text/csv"
        )

    else:
        st.info("No geomagnetic storm records available.")

    # Daily Analytics CSV Export
    st.subheader("📊 Daily Analytics Data")

    if not daily_analysis_df.empty:

        st.download_button(
            label="⬇️ Download Daily Analytics CSV",
            data=daily_analysis_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="daily_solar_analytics.csv",
            mime="text/csv"
        )

    else:
        st.info("No daily analytics records available.")

        # PDF Intelligence Report Download

    st.subheader("📄 SolarWatch PDF Intelligence Report")

    pdf_data = generate_solarwatch_pdf()

    st.download_button(
        label="⬇️ Download SolarWatch PDF Report",
        data=pdf_data,
        file_name="solarwatch_intelligence_report.pdf",
        mime="application/pdf"
    )

    # -----------------------------
    # FOOTER
    # -----------------------------

    st.divider()

    st.caption(
        "SOLARWATCH | Data source: NASA DONKI | "
        "Educational and research project"
    )

