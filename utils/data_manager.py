from __future__ import annotations

import re
import uuid
from datetime import date, timedelta
from pathlib import Path
from typing import List
from urllib.parse import urlparse

import pandas as pd

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
JOBS_FILE = DATA_DIR / "jobs.csv"
APPLICATIONS_FILE = DATA_DIR / "applications.csv"

DEFAULT_JOBS: List[str] = [
    "Data Analyst",
    "Business Analyst",
    "Data Scientist",
    "ML Engineer",
    "Software Engineer",
]
APPLICATION_COLUMNS = [
    "Application_ID",
    "Candidate_Name",
    "Email",
    "Resume_Link",
    "Job_Title",
    "Status",
    "Applied_Date",
]
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
VALID_STATUSES = ["Pending", "Shortlisted", "Rejected"]


def ensure_data_store() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    if not JOBS_FILE.exists() or JOBS_FILE.stat().st_size == 0:
        jobs_df = pd.DataFrame({"Job_Title": DEFAULT_JOBS})
        jobs_df.to_csv(JOBS_FILE, index=False)

    if not APPLICATIONS_FILE.exists() or APPLICATIONS_FILE.stat().st_size == 0:
        today = date.today()
        sample_entries = [
            {
                "Application_ID": uuid.uuid4().hex,
                "Candidate_Name": "Ava Patel",
                "Email": "ava.patel@example.com",
                "Resume_Link": "https://example.com/resume/ava",
                "Job_Title": "Data Analyst",
                "Status": "Pending",
                "Applied_Date": (today - timedelta(days=5)).isoformat(),
            },
            {
                "Application_ID": uuid.uuid4().hex,
                "Candidate_Name": "Luis Martinez",
                "Email": "luis.martinez@example.com",
                "Resume_Link": "https://example.com/resume/luis",
                "Job_Title": "Business Analyst",
                "Status": "Shortlisted",
                "Applied_Date": (today - timedelta(days=4)).isoformat(),
            },
            {
                "Application_ID": uuid.uuid4().hex,
                "Candidate_Name": "Maya Chen",
                "Email": "maya.chen@example.com",
                "Resume_Link": "https://example.com/resume/maya",
                "Job_Title": "Data Scientist",
                "Status": "Rejected",
                "Applied_Date": (today - timedelta(days=3)).isoformat(),
            },
            {
                "Application_ID": uuid.uuid4().hex,
                "Candidate_Name": "Noah Kim",
                "Email": "noah.kim@example.com",
                "Resume_Link": "https://example.com/resume/noah",
                "Job_Title": "ML Engineer",
                "Status": "Pending",
                "Applied_Date": (today - timedelta(days=2)).isoformat(),
            },
            {
                "Application_ID": uuid.uuid4().hex,
                "Candidate_Name": "Zara Singh",
                "Email": "zara.singh@example.com",
                "Resume_Link": "https://example.com/resume/zara",
                "Job_Title": "Software Engineer",
                "Status": "Shortlisted",
                "Applied_Date": (today - timedelta(days=1)).isoformat(),
            },
        ]
        pd.DataFrame(sample_entries, columns=APPLICATION_COLUMNS).to_csv(APPLICATIONS_FILE, index=False)


def load_jobs() -> List[str]:
    ensure_data_store()
    jobs = pd.read_csv(JOBS_FILE, dtype=str)
    return jobs["Job_Title"].dropna().astype(str).sort_values().tolist()


def load_applications() -> pd.DataFrame:
    ensure_data_store()
    df = pd.read_csv(APPLICATIONS_FILE, dtype=str)
    if "Applied_Date" in df.columns:
        df["Applied_Date"] = pd.to_datetime(df["Applied_Date"], errors="coerce").dt.date
    return df


def save_applications(applications: pd.DataFrame) -> None:
    applications.to_csv(APPLICATIONS_FILE, index=False)


def normalize_email(email: str) -> str:
    return email.strip().lower()


def validate_email(email: str) -> bool:
    return bool(EMAIL_PATTERN.match(str(email).strip()))


def validate_url(url: str) -> bool:
    parsed = urlparse(str(url).strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def find_duplicate_application(email: str, job_title: str) -> bool:
    applications = load_applications()
    normalized = normalize_email(email)
    return ((applications["Email"].str.lower() == normalized) & (applications["Job_Title"] == job_title)).any()


def append_application(
    candidate_name: str,
    email: str,
    resume_link: str,
    job_title: str,
    status: str = "Pending",
) -> dict:
    applications = load_applications()
    new_record = {
        "Application_ID": uuid.uuid4().hex,
        "Candidate_Name": candidate_name.strip(),
        "Email": normalize_email(email),
        "Resume_Link": resume_link.strip(),
        "Job_Title": job_title,
        "Status": status,
        "Applied_Date": date.today().isoformat(),
    }
    applications = pd.concat([applications, pd.DataFrame([new_record])], ignore_index=True)
    save_applications(applications)
    return new_record


def update_application_status(application_id: str, status: str) -> bool:
    if status not in VALID_STATUSES:
        return False
    applications = load_applications()
    mask = applications["Application_ID"] == application_id
    if not mask.any():
        return False
    applications.loc[mask, "Status"] = status
    save_applications(applications)
    return True
