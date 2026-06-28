import streamlit as st
from utils.data_manager import (
    append_application,
    ensure_data_store,
    find_duplicate_application,
    load_jobs,
    validate_email,
    validate_url,
)

def render_page() -> None:
    st.header("Apply for a Job")
    st.markdown("Complete the application form carefully. All fields are required and duplicate applications are blocked.")
    ensure_data_store()
    jobs = load_jobs()

    with st.form("application_form"):
        candidate_name = st.text_input("Candidate Name")
        email = st.text_input("Email")
        resume_link = st.text_input("Resume Link")
        job_title = st.selectbox("Job Dropdown", jobs)
        submitted = st.form_submit_button("Submit Application")

    if not submitted:
        return

    if not candidate_name.strip() or not email.strip() or not resume_link.strip() or not job_title.strip():
        st.error("Please complete every field before submitting the application.")
        return

    if not validate_email(email):
        st.error("Enter a valid email address.")
        return

    if not validate_url(resume_link):
        st.error("Enter a valid resume URL starting with http:// or https://.")
        return

    if find_duplicate_application(email, job_title):
        st.warning("This email has already applied for the selected job.")
        return

    record = append_application(candidate_name, email, resume_link, job_title)
    st.success("Application submitted successfully.")
    st.write(f"Application ID: **{record['Application_ID']}**")
    st.write(f"Status: **{record['Status']}**")
    st.write(f"Applied Date: **{record['Applied_Date']}**")
