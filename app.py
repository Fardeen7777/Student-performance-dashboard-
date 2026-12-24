import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Student Performance Analytics",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- Theme / styling ----------
st.markdown("""
/* Professional dashboard styling */
h1, h2, h3 {
    font-weight: 700 !important;
    letter-spacing: -0.5px;
}

[data-testid="stMetric"] {
    background: linear-gradient(
        135deg,
        rgba(35, 80, 160, 0.16),
        rgba(120, 70, 190, 0.14)
    );
    border: 1px solid rgba(120, 140, 190, 0.3);
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.05);
}

[data-testid="stPlotlyChart"] {
    border: 1px solid rgba(120, 140, 190, 0.2);
    border-radius: 14px;
    padding: 8px;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
}

.block-container {
    max-width: 1400px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}<style>
    .block-container {padding-top: 1.6rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background: linear-gradient(135deg, rgba(45,95,190,.12), rgba(120,75,190,.10));
        border: 1px solid rgba(120,140,190,.22);
        padding: 16px 18px;
        border-radius: 14px;
    }
    div[data-testid="stMetricValue"] {font-size: 1.8rem;}
    .hero {
        padding: 24px 26px; border-radius: 18px; margin-bottom: 18px;
        background: linear-gradient(110deg, #101d3b, #203e78 60%, #552d82);
        color: white;
    }
    .hero p {color: #e1e9ff; margin-bottom: 0;}
    .small-note {color: #777; font-size: .88rem;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>🎓 Student Performance Analytics</h1>
  <p>Academic insights • Subject analysis • Grade distribution • Downloadable reports</p>
</div>
""", unsafe_allow_html=True)

REQUIRED = ["Name", "Python", "Statistics", "DBMS"]

def prepare_data(raw):
    data = raw.copy()
    data.columns = [str(c).strip() for c in data.columns]
    missing = [c for c in REQUIRED if c not in data.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))

    for col in ["Python", "Statistics", "DBMS"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")

    if "Student_ID" not in data.columns:
        data.insert(0, "Student_ID", range(1, len(data) + 1))

    data["Name"] = data["Name"].fillna("Unknown").astype(str)
    data = data.drop_duplicates()
    data = data.dropna(subset=["Python", "Statistics", "DBMS"]).copy()

    data["Total"] = data[["Python", "Statistics", "DBMS"]].sum(axis=1)
    data["Percentage"] = data["Total"] / 300 * 100

    def grade(p):
        if p >= 90: return "A+"
        if p >= 80: return "A"
        if p >= 70: return "B"
        if p >= 60: return "C"
        if p >= 40: return "D"
        return "Fail"

    data["Grade"] = data["Percentage"].apply(grade)

    if "Attendance" in data.columns:
        data["Attendance"] = pd.to_numeric(data["Attendance"], errors="coerce")
    if "Study_Hours" in data.columns:
        data["Study_Hours"] = pd.to_numeric(data["Study_Hours"], errors="coerce")
    return data

@st.cache_data
def load_default():
    file_path = Path(__file__).parent / "Final_Student_Report.csv"
    return pd.read_csv(file_path)

with st.sidebar:
    st.title("⚙️ Dashboard Controls")
    uploaded = st.file_uploader("Upload student data", type=["csv", "xlsx"])
    st.caption("Required columns: Name, Python, Statistics, DBMS")
    st.divider()
    st.markdown("**About this dashboard**")
    st.caption("Built with Python, Pandas, NumPy, Streamlit and Plotly.")

try:
    if uploaded is not None:
        if uploaded.name.lower().endswith(".xlsx"):
            raw_df = pd.read_excel(uploaded)
        else:
            raw_df = pd.read_csv(uploaded)
    else:
        raw_df = load_default()
    df = prepare_data(raw_df)
except Exception as e:
    st.error(f"Could not load the dataset: {e}")
    st.info("Check the column names and upload a CSV or Excel file.")
    st.stop()

if df.empty:
    st.warning("No valid student records remain after cleaning.")
    st.stop()

# ---------- Sidebar filters ----------
with st.sidebar:
    st.divider()
    grade_options = sorted(df["Grade"].dropna().unique().tolist())
    selected_grades = st.multiselect("Filter by grade", grade_options, default=grade_options)
    search_name = st.text_input("Search student", placeholder="Enter a name")

filtered = df[df["Grade"].isin(selected_grades)].copy()
if search_name.strip():
    filtered = filtered[filtered["Name"].str.contains(search_name.strip(), case=False, na=False)]

if filtered.empty:
    st.warning("No students match the selected filters.")
    st.stop()

# ---------- KPI row ----------
topper = filtered.loc[filtered["Percentage"].idxmax()]
pass_count = int((filtered["Percentage"] >= 40).sum())
pass_rate = pass_count / len(filtered) * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("Students", f"{len(filtered):,}")
c2.metric("Class average", f"{filtered['Percentage'].mean():.2f}%")
c3.metric("Top performer", str(topper["Name"]), f"{topper['Percentage']:.2f}%")
c4.metric("Pass rate", f"{pass_rate:.1f}%")

overview, students, subjects, grades, data_tab, ml_tab = st.tabs([
    "📊 Overview", "👩‍🎓 Student Explorer", "📚 Subject Analysis",
    "🏅 Grade Analysis", "🧹 Data Quality", "🤖 ML Readiness"
])

with overview:
    left, right = st.columns([1.35, 1])
    with left:
        st.subheader("Student performance")
        chart_df = filtered.sort_values("Percentage", ascending=True)
        fig = px.bar(chart_df, x="Percentage", y="Name", orientation="h",
                     color="Percentage", color_continuous_scale="Blues",
                     hover_data=["Total", "Grade"], labels={"Percentage": "Percentage"})
        fig.update_layout(height=470, coloraxis_showscale=False,
                          margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Grade distribution")
        grade_counts = filtered["Grade"].value_counts().reindex(
            ["A+", "A", "B", "C", "D", "Fail"], fill_value=0
        ).reset_index()
        grade_counts.columns = ["Grade", "Students"]
        fig = px.pie(grade_counts[grade_counts["Students"] > 0],
                     names="Grade", values="Students", hole=.52)
        fig.update_layout(height=350, margin=dict(l=5, r=5, t=20, b=5))
        st.plotly_chart(fig, use_container_width=True)
        st.subheader("Quick insights")
        st.write(f"- **Highest score:** {topper['Name']} ({topper['Percentage']:.2f}%)")
        st.write(f"- **Lowest score:** {filtered.loc[filtered['Percentage'].idxmin(), 'Name']} ({filtered['Percentage'].min():.2f}%)")
        st.write(f"- **Median percentage:** {filtered['Percentage'].median():.2f}%")

with students:
    st.subheader("Student Explorer")
    display_cols = [c for c in ["Student_ID", "Name", "Python", "Statistics", "DBMS", "Total", "Percentage", "Grade"] if c in filtered.columns]
    st.dataframe(filtered[display_cols].sort_values("Percentage", ascending=False),
                 use_container_width=True, hide_index=True)
    names = filtered["Name"].drop_duplicates().sort_values().tolist()
    chosen = st.selectbox("View an individual student", names)
    person = filtered[filtered["Name"] == chosen].iloc[0]
    a, b, c = st.columns(3)
    a.metric("Total marks", f"{person['Total']:.0f}/300")
    b.metric("Percentage", f"{person['Percentage']:.2f}%")
    c.metric("Grade", person["Grade"])
    subject_person = pd.DataFrame({"Subject": ["Python", "Statistics", "DBMS"],
                                   "Marks": [person["Python"], person["Statistics"], person["DBMS"]]})
    fig = px.bar(subject_person, x="Subject", y="Marks", color="Subject",
                 text="Marks", title=f"{chosen} — subject breakdown")
    fig.update_layout(showlegend=False, yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)

with subjects:
    st.subheader("Subject-wise performance")
    subject_cols = ["Python", "Statistics", "DBMS"]
    averages = filtered[subject_cols].mean().rename_axis("Subject").reset_index(name="Average marks")
    fig = px.bar(averages, x="Subject", y="Average marks", color="Subject",
                 text_auto=".2f", title="Average marks by subject")
    fig.update_layout(showlegend=False, yaxis_range=[0, 100])
    st.plotly_chart(fig, use_container_width=True)
    fig = px.box(filtered.melt(id_vars="Name", value_vars=subject_cols,
                               var_name="Subject", value_name="Marks"),
                 x="Subject", y="Marks", color="Subject",
                 title="Marks spread by subject")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(averages, use_container_width=True, hide_index=True)

with grades:
    st.subheader("Grade Analysis")
    counts = filtered["Grade"].value_counts().reindex(["A+", "A", "B", "C", "D", "Fail"], fill_value=0)
    grade_table = counts.rename_axis("Grade").reset_index(name="Student count")
    fig = px.bar(grade_table, x="Grade", y="Student count", color="Grade",
                 text="Student count", title="Number of students in each grade")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(grade_table, use_container_width=True, hide_index=True)

with data_tab:
    st.subheader("Data Quality & Summary")
    q1, q2, q3 = st.columns(3)
    q1.metric("Duplicate rows in cleaned data", int(df.duplicated().sum()))
    q2.metric("Missing values in cleaned data", int(df.isna().sum().sum()))
    q3.metric("Records displayed", len(filtered))
    st.caption("The app removes exact duplicate rows and records missing one or more subject marks. Total, percentage and grade are recalculated from subject marks.")
    st.subheader("Descriptive statistics")
    st.dataframe(filtered[["Python", "Statistics", "DBMS", "Total", "Percentage"]].describe().round(2),
                 use_container_width=True)
    st.subheader("Current filtered records")
    st.dataframe(filtered, use_container_width=True, hide_index=True)

with ml_tab:
    st.subheader("Machine Learning readiness")
    if {"Study_Hours", "Attendance"}.issubset(df.columns):
        st.success("Study_Hours and Attendance columns are available. A regression workflow can be added.")
        st.info("Before training, check dataset size, missing values, target leakage and validate with cross-validation. A tiny dataset is not suitable for reliable predictions.")
    else:
        st.warning("The uploaded report does not contain Study_Hours or Attendance.")
        st.write("The current CSV contains student ID, name, three subject marks, total, percentage and grade.")
        st.write("We are not training a model from this report because using subject marks to predict a percentage calculated from those same marks would cause target leakage.")
        st.write("To enable the Phase 5 model, upload a dataset that includes at least Study_Hours, Attendance and a suitable outcome column, ideally with many more student records.")

# ---------- Downloads ----------
st.divider()
st.subheader("⬇️ Download reports")
csv_bytes = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered CSV", data=csv_bytes,
                   file_name="student_performance_report.csv", mime="text/csv")
try:
    import io
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        filtered.to_excel(writer, index=False, sheet_name="Student Report")
        filtered[["Python", "Statistics", "DBMS", "Total", "Percentage"]].describe().to_excel(
            writer, sheet_name="Summary"
        )
    st.download_button("Download Excel report", data=output.getvalue(),
                       file_name="student_performance_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
except Exception:
    st.caption("Excel export requires openpyxl. CSV export is available regardless.")

st.caption("Student Performance Analytics Dashboard • Educational project")
