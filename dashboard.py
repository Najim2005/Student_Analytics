import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sqlite3
import os
st.set_page_config(page_title="Student Dashboard", layout="wide")
st.title("Student Performance Analytics Dashboard")
st.write("Analysis of student academic performance")
if not os.path.exists("data"):
    os.makedirs("data")
if not os.path.exists("data/students.csv"):
    np.random.seed(42)
    df = pd.DataFrame({
        "student_id": range(1, 101),
        "gender": np.random.choice(["Male", "Female"], 100),
        "subject": np.random.choice(
            ["Maths", "Science", "English", "Computer"], 100
        ),
        "marks": np.random.randint(25, 100, 100),
        "attendance": np.random.randint(50, 101, 100),
        "study_hours": np.random.randint(1, 9, 100)
    })
    df.loc[5, "marks"] = np.nan
    df.loc[10, "attendance"] = np.nan
    df = pd.concat([df, df.iloc[:2]])
    df.to_csv("data/students.csv", index=False)
df = pd.read_csv("data/students.csv")
df = df.drop_duplicates()
df["marks"] = df["marks"].fillna(df["marks"].median())
df["attendance"] = df["attendance"].fillna(df["attendance"].median())
df["study_hours"] = df["study_hours"].fillna(df["study_hours"].median())
df["result"] = np.where(df["marks"] >= 40, "Pass", "Fail")
df.to_csv("data/cleaned_students.csv", index=False)
conn = sqlite3.connect("data/students.db")
df.to_sql("students", conn, if_exists="replace", index=False)
st.subheader("Filters")
col1, col2 = st.columns(2)
with col1:
    subject = st.selectbox(
        "Select Subject",
        ["All", "Maths", "Science", "English", "Computer"]
    )
with col2:
    gender = st.selectbox(
        "Select Gender",
        ["All", "Male", "Female"]
    )
filtered = df.copy()
if subject != "All":
    filtered = filtered[filtered["subject"] == subject]
if gender != "All":
    filtered = filtered[filtered["gender"] == gender]
total = len(filtered)
if total > 0:
    avg_marks = filtered["marks"].mean()
    avg_attendance = filtered["attendance"].mean()
    pass_percent = (len(filtered[filtered["result"] == "Pass"]) / total) * 100
else:
    avg_marks = 0
    avg_attendance = 0
    pass_percent = 0
st.divider()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Students", total)
c2.metric("Average Marks", round(avg_marks, 2))
c3.metric("Pass Percentage", str(round(pass_percent, 2)) + "%")
c4.metric("Average Attendance", str(round(avg_attendance, 2)) + "%")
subject_sql = pd.read_sql_query(
    "SELECT subject, AVG(marks) AS average_marks FROM students GROUP BY subject",
    conn
)
result_sql = pd.read_sql_query(
    "SELECT result, COUNT(*) AS total FROM students GROUP BY result",
    conn
)
st.divider()
st.subheader("Performance Analysis")
ch1, ch2, ch3 = st.columns(3)
with ch1:
    st.write("Average Marks by Subject")
    data = filtered.groupby("subject")["marks"].mean()
    fig, ax = plt.subplots()
    data.plot(kind="bar", ax=ax)
    ax.set_ylabel("Average Marks")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)
with ch2:
    st.write("Pass and Fail Distribution")
    result = filtered["result"].value_counts()
    fig, ax = plt.subplots()
    ax.pie(result, labels=result.index, autopct="%1.1f%%")
    st.pyplot(fig)
    plt.close(fig)
with ch3:
    st.write("Attendance vs Marks")
    fig, ax = plt.subplots()
    ax.scatter(filtered["attendance"], filtered["marks"])
    ax.set_xlabel("Attendance")
    ax.set_ylabel("Marks")
    st.pyplot(fig)
    plt.close(fig)
st.divider()
st.subheader("Student Records")
st.dataframe(filtered, use_container_width=True)
st.download_button(
    "Download Student Data",
    filtered.to_csv(index=False),
    "student_data.csv",
    "text/csv"
)
with st.expander("View SQL Analysis"):
    st.write("Average Marks by Subject")
    st.dataframe(subject_sql)
    st.write("Pass and Fail Count")
    st.dataframe(result_sql)
conn.close()
