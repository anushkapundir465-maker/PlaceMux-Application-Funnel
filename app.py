import streamlit as st
from pages_logic import apply, funnel_chart, my_applications, employer_dashboard
from utils.data_manager import ensure_data_store

st.set_page_config(
    page_title="PlaceMux | Application Funnel & Shortlisting",
    page_icon="📌",
    layout="wide",
)

ensure_data_store()

st.title("PlaceMux")
st.subheader("Application Funnel & Shortlisting Dashboard")

page = st.sidebar.selectbox(
    "Navigate to",
    ["Apply", "My Applications", "Employer Dashboard", "Funnel Analytics"],
)

if page == "Apply":
    apply.render_page()
elif page == "My Applications":
    my_applications.render_page()
elif page == "Employer Dashboard":
    employer_dashboard.render_page()
else:
    funnel_chart.render_page()
