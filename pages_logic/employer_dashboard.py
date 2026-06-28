import streamlit as st
from utils.data_manager import ensure_data_store, load_applications, load_jobs, update_application_status

def render_page() -> None:
    st.header("Employer Dashboard")
    st.markdown("Review, search, and update application status in real time.")
    ensure_data_store()

    applications = load_applications()
    jobs = ["All"] + load_jobs()
    statuses = ["All", "Pending", "Shortlisted", "Rejected"]

    with st.expander("Search and filter applications", expanded=True):
        email_search = st.text_input("Search by Email")
        job_filter = st.selectbox("Filter by Job", jobs)
        status_filter = st.selectbox("Filter by Status", statuses)

    filtered = applications.copy()
    if email_search.strip():
        filtered = filtered[filtered["Email"].str.contains(email_search.strip(), case=False, na=False)]

    if job_filter != "All":
        filtered = filtered[filtered["Job_Title"] == job_filter]

    if status_filter != "All":
        filtered = filtered[filtered["Status"] == status_filter]

    total = len(filtered)
    pending = (filtered["Status"] == "Pending").sum()
    shortlisted = (filtered["Status"] == "Shortlisted").sum()
    rejected = (filtered["Status"] == "Rejected").sum()

    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    metric_col1.metric("Total Applications", total)
    metric_col2.metric("Pending", pending)
    metric_col3.metric("Shortlisted", shortlisted)
    metric_col4.metric("Rejected", rejected)

    if filtered.empty:
        st.warning("No applications match the current filters.")
        return

    filtered = filtered.sort_values(by="Applied_Date", ascending=False)

    with st.expander("Application list", expanded=True):
        st.dataframe(
            filtered[["Candidate_Name", "Email", "Job_Title", "Status", "Applied_Date"]].reset_index(drop=True),
            use_container_width=True,
        )

    st.markdown("### Update Application Status")
    for _, row in filtered.iterrows():
        container = st.container()
        name_col, email_col, job_col, status_col, shortlist_col, reject_col = container.columns([2, 2, 2, 1, 1, 1])
        name_col.write(f"**{row['Candidate_Name']}**")
        email_col.write(row["Email"])
        job_col.write(row["Job_Title"])
        status_col.write(row["Status"])

        if row["Status"] != "Shortlisted":
            if shortlist_col.button("Shortlist", key=f"shortlist_{row['Application_ID']}"):
                update_application_status(row["Application_ID"], "Shortlisted")
                st.success("Application status updated to Shortlisted.")
                st.experimental_rerun()

        if row["Status"] != "Rejected":
            if reject_col.button("Reject", key=f"reject_{row['Application_ID']}"):
                update_application_status(row["Application_ID"], "Rejected")
                st.error("Application status updated to Rejected.")
                st.experimental_rerun()
