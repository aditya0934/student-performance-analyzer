import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.title("🎓 Student Performance Analyzer")

st.write(
    "Analyze student performance using Python, Pandas and Streamlit."
)


# ============================================================
# CSV FILE LOCATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

DATA_FILE = BASE_DIR / "data" / "students.csv"


# ============================================================
# UPLOAD CSV
# ============================================================

uploaded_file = st.file_uploader(
    "Upload Student CSV File",
    type=["csv"]
)


# ============================================================
# LOAD DATA
# ============================================================

if uploaded_file is not None:

    df = pd.read_csv(uploaded_file)

else:

    if DATA_FILE.exists():

        df = pd.read_csv(DATA_FILE)

    else:

        st.error("❌ students.csv file not found!")

        st.write(
            f"Expected location: {DATA_FILE}"
        )

        st.info(
            "Please make sure your folder structure is:\n\n"
            "new pro/\n"
            "├── app.py\n"
            "└── data/\n"
            "    └── students.csv"
        )

        st.stop()


# ============================================================
# REQUIRED COLUMNS
# ============================================================

required_columns = [
    "Name",
    "Gender",
    "Age",
    "Department",
    "Math",
    "Science",
    "English",
    "Computer"
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:

    st.error("❌ Missing columns in CSV:")

    st.write(missing_columns)

    st.stop()


# ============================================================
# DATA CLEANING
# ============================================================

df = df.drop_duplicates()


subjects = [
    "Math",
    "Science",
    "English",
    "Computer"
]


for subject in subjects:

    df[subject] = pd.to_numeric(
        df[subject],
        errors="coerce"
    )


for subject in subjects:

    df[subject] = df[subject].fillna(
        df[subject].mean()
    )


# ============================================================
# CALCULATIONS
# ============================================================

df["Total"] = df[subjects].sum(axis=1)

df["Average"] = df[subjects].mean(axis=1)


# Pass / Fail

df["Result"] = np.where(
    df["Average"] >= 40,
    "Pass",
    "Fail"
)


# Grade

def calculate_grade(marks):

    if marks >= 90:
        return "A+"

    elif marks >= 80:
        return "A"

    elif marks >= 70:
        return "B"

    elif marks >= 60:
        return "C"

    elif marks >= 40:
        return "D"

    else:
        return "F"


df["Grade"] = df["Average"].apply(
    calculate_grade
)


# ============================================================
# SIDEBAR FILTERS
# ============================================================

st.sidebar.header("🔎 Filters")


departments = sorted(
    df["Department"]
    .dropna()
    .unique()
    .tolist()
)


selected_department = st.sidebar.selectbox(
    "Select Department",
    ["All"] + departments
)


search_name = st.sidebar.text_input(
    "🔍 Search Student"
)


# ============================================================
# FILTER DATA
# ============================================================

filtered_df = df.copy()


if selected_department != "All":

    filtered_df = filtered_df[
        filtered_df["Department"]
        == selected_department
    ]


if search_name:

    filtered_df = filtered_df[
        filtered_df["Name"]
        .astype(str)
        .str.contains(
            search_name,
            case=False,
            na=False
        )
    ]


# ============================================================
# DASHBOARD
# ============================================================

st.subheader("📊 Dashboard")


col1, col2, col3, col4 = st.columns(4)


# Total Students

with col1:

    st.metric(
        "👨‍🎓 Total Students",
        len(filtered_df)
    )


# Average Marks

with col2:

    if len(filtered_df) > 0:

        average_marks = filtered_df[
            "Average"
        ].mean()

        st.metric(
            "📈 Average Marks",
            f"{average_marks:.2f}"
        )

    else:

        st.metric(
            "📈 Average Marks",
            "0"
        )


# Highest Average

with col3:

    if len(filtered_df) > 0:

        highest_average = filtered_df[
            "Average"
        ].max()

        st.metric(
            "🏆 Highest Average",
            f"{highest_average:.2f}"
        )

    else:

        st.metric(
            "🏆 Highest Average",
            "0"
        )


# Pass Percentage

with col4:

    if len(filtered_df) > 0:

        pass_percentage = (
            filtered_df["Result"]
            .eq("Pass")
            .mean()
            * 100
        )

        st.metric(
            "✅ Pass Percentage",
            f"{pass_percentage:.2f}%"
        )

    else:

        st.metric(
            "✅ Pass Percentage",
            "0%"
        )


# ============================================================
# STUDENT DATA
# ============================================================

st.subheader("👨‍🎓 Student Data")


display_columns = [
    "Name",
    "Gender",
    "Age",
    "Department",
    "Math",
    "Science",
    "English",
    "Computer",
    "Total",
    "Average",
    "Grade",
    "Result"
]


st.dataframe(
    filtered_df[display_columns],
    use_container_width=True,
    hide_index=True
)


# ============================================================
# TOP 5 STUDENTS
# ============================================================

st.subheader("🏆 Top 5 Students")


top_students = (
    filtered_df
    .sort_values(
        "Average",
        ascending=False
    )
    .head(5)
)


if len(top_students) > 0:

    st.dataframe(
        top_students[
            [
                "Name",
                "Department",
                "Total",
                "Average",
                "Grade"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# SUBJECT PERFORMANCE
# ============================================================

st.subheader("📚 Subject Performance")


if len(filtered_df) > 0:

    subject_average = (
        filtered_df[subjects]
        .mean()
        .sort_values(
            ascending=False
        )
    )

    st.bar_chart(
        subject_average
    )


# ============================================================
# DEPARTMENT PERFORMANCE
# ============================================================

st.subheader("🏫 Department Performance")


if len(filtered_df) > 0:

    department_average = (
        filtered_df
        .groupby("Department")["Average"]
        .mean()
        .sort_values(
            ascending=False
        )
    )

    st.bar_chart(
        department_average
    )


# ============================================================
# GRADE DISTRIBUTION
# ============================================================

st.subheader("🎯 Grade Distribution")


if len(filtered_df) > 0:

    grade_count = (
        filtered_df["Grade"]
        .value_counts()
        .sort_index()
    )

    st.bar_chart(
        grade_count
    )


# ============================================================
# SUBJECT ANALYSIS
# ============================================================

st.subheader("🥇 Subject Analysis")


if len(filtered_df) > 0:

    subject_average = filtered_df[
        subjects
    ].mean()

    best_subject = subject_average.idxmax()

    weakest_subject = subject_average.idxmin()


    col1, col2 = st.columns(2)


    with col1:

        st.success(
            f"🥇 Best Subject: **{best_subject}**\n\n"
            f"Average: **{subject_average[best_subject]:.2f}**"
        )


    with col2:

        st.warning(
            f"⚠️ Weakest Subject: **{weakest_subject}**\n\n"
            f"Average: **{subject_average[weakest_subject]:.2f}**"
        )


# ============================================================
# DOWNLOAD PROCESSED DATA
# ============================================================

st.subheader("📥 Download Processed Data")


csv_data = filtered_df.to_csv(
    index=False
)


st.download_button(
    label="⬇️ Download Processed CSV",
    data=csv_data,
    file_name="processed_students.csv",
    mime="text/csv"
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.caption(
    "🎓 Student Performance Analyzer | "
    "Built with Python, Pandas, NumPy and Streamlit"
)