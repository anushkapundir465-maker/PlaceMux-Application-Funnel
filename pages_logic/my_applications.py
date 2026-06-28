import streamlit as st
from utils.data_manager import ensure_data_store, load_applications, validate_email

def render_page() -> None:
    st.header("My Applications")
    st.markdown("Enter the email you used to apply and review all of your applications below.")
    ensure_data_store()

    with st.form("my_applications_form"):
        email = st.text_input("Candidate Email")
        submitted = st.form_submit_button("Show My Applications")

    if not submitted:
        return

    if not email.strip():
        st.error("Please enter your email address to continue.")
        return

    if not validate_email(email):
        st.error("Please enter a valid email address.")
        return

    applications = load_applications()
    normalized = email.strip().lower()
    user_apps = applications[applications["Email"].str.lower() == normalized].copy()

    if user_apps.empty:
        st.warning("No applications were found for this email.")
        return

    user_apps = user_apps.sort_values(by="Applied_Date", ascending=False)
    total = len(user_apps)
    pending = (user_apps["Status"] == "Pending").sum()
    shortlisted = (user_apps["Status"] == "Shortlisted").sum()
    rejected = (user_apps["Status"] == "Rejected").sum()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Applications", total)
    col2.metric("Pending", pending)
    col3.metric("Shortlisted", shortlisted)
    col4.metric("Rejected", rejected)

    with st.expander("Application history"):
        st.dataframe(
            user_apps[["Job_Title", "Status", "Applied_Date"]].reset_index(drop=True),
            use_container_width=True,
        )
