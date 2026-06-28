import streamlit as st
import pandas as pd
import plotly.express as px
from utils.data_manager import ensure_data_store, load_applications


def render_page() -> None:
    """Render the Funnel Analytics page."""

    st.header("📊 Funnel Analytics")
    st.markdown("Monitor the application funnel, job trends, and daily activity.")

    ensure_data_store()

    applications = load_applications()

    if applications.empty:
        st.warning("There are no applications to analyze yet.")
        return

    # ----------------------------
    # Status Counts
    # ----------------------------
    status_order = ["Pending", "Shortlisted", "Rejected"]

    status_counts = (
        applications["Status"]
        .value_counts()
        .reindex(status_order, fill_value=0)
        .rename_axis("Status")
        .reset_index(name="Count")
    )

    # ----------------------------
    # Job Counts
    # ----------------------------
    job_counts = (
        applications["Job_Title"]
        .value_counts()
        .rename_axis("Job_Title")
        .reset_index(name="Applications")
    )

    # ----------------------------
    # Daily Trend
    # ----------------------------
    applications["Applied_Date"] = pd.to_datetime(
        applications["Applied_Date"],
        errors="coerce"
    )

    daily_trend = (
        applications
        .groupby(applications["Applied_Date"].dt.date)
        .size()
        .reset_index(name="Applications")
    )

    daily_trend.columns = ["Applied_Date", "Applications"]

    # ----------------------------
    # KPI Metrics
    # ----------------------------
    total = len(applications)
    pending = (applications["Status"] == "Pending").sum()
    shortlisted = (applications["Status"] == "Shortlisted").sum()
    rejected = (applications["Status"] == "Rejected").sum()

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Applications", total)
    col2.metric("Pending", pending)
    col3.metric("Shortlisted", shortlisted)
    col4.metric("Rejected", rejected)

    st.divider()

    # ----------------------------
    # Funnel Chart
    # ----------------------------
    funnel_fig = px.funnel(
        status_counts,
        x="Count",
        y="Status",
        color="Status",
        title="Application Funnel"
    )

    st.plotly_chart(funnel_fig, use_container_width=True)

    # ----------------------------
    # Pie + Bar
    # ----------------------------
    col_left, col_right = st.columns(2)

    with col_left:
        pie_fig = px.pie(
            status_counts,
            names="Status",
            values="Count",
            hole=0.4,
            title="Status Distribution"
        )

        st.plotly_chart(pie_fig, use_container_width=True)

    with col_right:
        bar_fig = px.bar(
            job_counts,
            x="Job_Title",
            y="Applications",
            color="Applications",
            text="Applications",
            title="Applications by Job"
        )

        st.plotly_chart(bar_fig, use_container_width=True)

    # ----------------------------
    # Daily Trend
    # ----------------------------
    line_fig = px.line(
        daily_trend,
        x="Applied_Date",
        y="Applications",
        markers=True,
        title="Daily Applications Trend"
    )

    st.plotly_chart(line_fig, use_container_width=True)

    # ----------------------------
    # Tables
    # ----------------------------
    with st.expander("📋 View Raw Data"):
        st.subheader("Status Summary")
        st.dataframe(status_counts, use_container_width=True)

        st.subheader("Applications by Job")
        st.dataframe(job_counts, use_container_width=True)