import io
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Student Analytics Pro", page_icon="🎓", layout="wide")
st.markdown("""
<style>
.block-container{max-width:1450px;padding-top:1.4rem;padding-bottom:3rem}
.hero{padding:25px 28px;border-radius:20px;color:white;margin-bottom:18px;background:linear-gradient(115deg,#101b3c,#214b86 58%,#673b91)}
.hero h1{font-size:clamp(1.8rem,4vw,2.7rem);margin:0 0 8px}
.hero p{color:#e7edff;margin:0}
[data-testid="stMetric"]{background:linear-gradient(135deg,rgba(45,95,190,.13),rgba(120,75,190,.12));border:1px solid rgba(120,140,190,.25);border-radius:16px;padding:16px 18px}
[data-testid="stPlotlyChart"]{border:1px solid rgba(120,140,190,.18);border-radius:14px;padding:5px}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🎓 Student Analytics Pro</h1><p>Interactive academic insights · Student report cards · Attendance · ML · Reports</p></div>', unsafe_allow_html=True)

REQUIRED = ["Name", "Python", "Statistics", "DBMS"]
SUBJECTS = ["Python", "Statistics", "DBMS"]
GRADE_ORDER = ["A+", "A", "B", "C", "D", "Fail"]

def grade(p):
    if p >= 90: return "A+"
    if p >= 80: return "A"
    if p >= 70: return "B"
    if p >= 60: return "C"
    if p >= 40: return "D"
    return "Fail"

def prepare_data(raw):
    if raw is None: raise ValueError("No dataset was loaded.")
    d = raw.copy()
    d.columns = [str(c).strip() for c in d.columns]
    missing = [c for c in REQUIRED if c not in d.columns]
    if missing: raise ValueError("Missing columns: " + ", ".join(missing))
    for c in SUBJECTS: d[c] = pd.to_numeric(d[c], errors="coerce")
    if "Student_ID" not in d.columns: d.insert(0, "Student_ID", range(1, len(d)+1))
    d["Name"] = d["Name"].fillna("Unknown").astype(str).str.strip()
    d = d.drop_duplicates().dropna(subset=SUBJECTS).copy()
    for c in SUBJECTS: d[c] = d[c].clip(0, 100)
    d["Total"] = d[SUBJECTS].sum(axis=1)
    d["Percentage"] = d["Total"] / 3
    d["Grade"] = d["Percentage"].apply(grade)
    for c in ["Attendance", "Study_Hours"]:
        if c in d.columns: d[c] = pd.to_numeric(d[c], errors="coerce")
    return d

def default_file():
    base = Path(__file__).parent
    for p in [base/"Final_Student_Report.csv", base/"data"/"Final_Student_Report.csv", base/"student_performance.csv"]:
        if p.exists(): return p
    return None

with st.sidebar:
    st.header("⚙️ Dashboard controls")
    upload = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])
    st.caption("Required: Name, Python, Statistics, DBMS")

try:
    if upload:
        raw = pd.read_excel(upload) if upload.name.lower().endswith(".xlsx") else pd.read_csv(upload)
        source = upload.name
    else:
        path = default_file()
        if path is None:
            st.info("Upload your student CSV/XLSX in the sidebar to begin.")
            st.stop()
        raw, source = pd.read_csv(path), path.name
    df = prepare_data(raw)
except Exception as e:
    st.error(f"Could not load dataset: {e}")
    st.stop()

if df.empty:
    st.warning("No valid student records found.")
    st.stop()

with st.sidebar:
    st.divider()
    grades = [g for g in GRADE_ORDER if g in df["Grade"].unique()]
    selected_grades = st.multiselect("Grade filter", grades, default=grades)
    search = st.text_input("Search student")
    lo, hi = float(df.Percentage.min()), float(df.Percentage.max())
    pct = st.slider("Percentage range", float(np.floor(lo)), float(np.ceil(hi)),
                    (float(np.floor(lo)), float(np.ceil(hi)))) if lo < hi else (lo, hi)

f = df[df.Grade.isin(selected_grades) & df.Percentage.between(*pct)].copy()
if search.strip(): f = f[f.Name.str.contains(search.strip(), case=False, na=False)]
if f.empty:
    st.warning("No students match these filters.")
    st.stop()

topper = f.loc[f.Percentage.idxmax()]
k = st.columns(4)
k[0].metric("Students", len(f))
k[1].metric("Class average", f"{f.Percentage.mean():.2f}%")
k[2].metric("Top performer", topper.Name, f"{topper.Percentage:.2f}%")
k[3].metric("Pass rate", f"{(f.Percentage.ge(40).mean()*100):.1f}%")
st.caption(f"Data source: {source} · {len(df)} valid records")

overview, report, subjects, attendance, ml, data_tab = st.tabs([
    "📊 Overview", "👤 Student report card", "📚 Subject insights",
    "🕒 Attendance", "🤖 ML prediction", "🧾 Data & downloads"
])

with overview:
    st.subheader("Interactive class overview")
    c1, c2 = st.columns([1.4, 1])
    with c1:
        sort = st.selectbox("Sort students", ["Highest percentage", "Lowest percentage", "Name"])
        order = {"Highest percentage":False, "Lowest percentage":True, "Name":True}[sort]
        p = f.sort_values("Name" if sort=="Name" else "Percentage", ascending=order)
        fig = px.bar(p, x="Name", y="Percentage", color="Grade", hover_data=["Total"]+SUBJECTS,
                     text=p.Percentage.round(1), title="Student performance (tap/hover for details)")
        fig.update_yaxes(range=[0,105]); fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        counts = f.Grade.value_counts().reindex(GRADE_ORDER, fill_value=0)
        gd = counts[counts>0].rename_axis("Grade").reset_index(name="Students")
        fig = px.pie(gd, names="Grade", values="Students", hole=.55, title="Grade distribution")
        fig.update_layout(height=430); st.plotly_chart(fig, use_container_width=True)
    long = f.melt(id_vars="Name", value_vars=SUBJECTS, var_name="Subject", value_name="Marks")
    fig = px.box(long, x="Subject", y="Marks", color="Subject", points="all",
                 hover_data=["Name"], title="Subject marks distribution")
    st.plotly_chart(fig, use_container_width=True)

with report:
    st.subheader("Individual student report card")
    name = st.selectbox("Select student", sorted(f.Name.unique()), key="student_card")
    s = f[f.Name==name].iloc[0]
    st.markdown(f"### {s.Name}  ·  Student ID: {s.Student_ID}")
    a,b,c = st.columns(3)
    a.metric("Total marks", f"{s.Total:.0f}/300")
    b.metric("Percentage", f"{s.Percentage:.2f}%")
    c.metric("Grade", s.Grade)
    sd = pd.DataFrame({"Subject":SUBJECTS, "Marks":[s[x] for x in SUBJECTS]})
    fig = px.bar(sd, x="Subject", y="Marks", color="Subject", text="Marks",
                 title=f"{name} — subject-wise marks")
    fig.update_yaxes(range=[0,105]); fig.update_layout(showlegend=False)
    st.plotly_chart(fig, use_container_width=True)
    avg = df[SUBJECTS].mean()
    comp = pd.DataFrame({"Subject":SUBJECTS,"Student":[s[x] for x in SUBJECTS],
                         "Class average":[avg[x] for x in SUBJECTS]})
    comp = comp.melt("Subject", var_name="Measure", value_name="Marks")
    fig = px.bar(comp, x="Subject", y="Marks", color="Measure", barmode="group",
                 title="Student vs class average")
    fig.update_yaxes(range=[0,105]); st.plotly_chart(fig, use_container_width=True)
    if "Attendance" in df and pd.notna(s.get("Attendance")):
        st.metric("Attendance", f"{s.Attendance:.1f}%")
    else:
        st.info("Attendance is not in this dataset. Add an Attendance column to show it.")
    st.download_button("Download individual report CSV", s.to_frame().T.to_csv(index=False).encode(),
                       file_name=f"{name.replace(' ','_')}_report.csv", mime="text/csv")

with subjects:
    st.subheader("Subject insights")
    av = f[SUBJECTS].mean().rename_axis("Subject").reset_index(name="Average marks")
    best, low = av.loc[av["Average marks"].idxmax()], av.loc[av["Average marks"].idxmin()]
    x,y = st.columns(2)
    x.metric("Strongest subject", best.Subject, f"{best['Average marks']:.2f}/100")
    y.metric("Needs attention", low.Subject, f"{low['Average marks']:.2f}/100")
    fig = px.bar(av, x="Subject", y="Average marks", color="Subject", text_auto=".2f",
                 title="Average marks by subject")
    fig.update_yaxes(range=[0,105]); st.plotly_chart(fig, use_container_width=True)
    corr = f[SUBJECTS+["Percentage"]].corr(numeric_only=True)
    fig = px.imshow(corr, text_auto=".2f", zmin=-1, zmax=1, color_continuous_scale="RdBu_r",
                    title="Subject / percentage correlation")
    st.plotly_chart(fig, use_container_width=True)

with attendance:
    st.subheader("Attendance analysis")
    if "Attendance" not in df or df.Attendance.notna().sum()==0:
        st.warning("Attendance data is not present in the uploaded report.")
        st.write("Add genuine attendance percentages (0–100) in a column named `Attendance`.")
        st.code("Student_ID,Name,Python,Statistics,DBMS,Attendance,Study_Hours")
        st.info("No attendance values or charts are fabricated.")
    else:
        att = f.dropna(subset=["Attendance"]).copy()
        att["Attendance"] = att.Attendance.clip(0,100)
        a,b,c = st.columns(3)
        a.metric("Average attendance", f"{att.Attendance.mean():.1f}%")
        b.metric("Below 75%", int(att.Attendance.lt(75).sum()))
        c.metric("Attendance records", len(att))
        fig = px.scatter(att, x="Attendance", y="Percentage", color="Grade", text="Name",
                         hover_data=["Total"], title="Attendance vs academic percentage")
        fig.update_traces(textposition="top center")
        st.plotly_chart(fig, use_container_width=True)
        bands = pd.cut(att.Attendance, [-.1,59.9,74.9,89.9,100],
                       labels=["Below 60%","60–74%","75–89%","90–100%"])
        bd = att.assign(Band=bands).groupby("Band", observed=False).size().reset_index(name="Students")
        fig = px.bar(bd, x="Band", y="Students", color="Band", text="Students",
                     title="Students by attendance band")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(att[["Student_ID","Name","Attendance","Percentage","Grade"]],
                     use_container_width=True, hide_index=True)

with ml:
    st.subheader("ML: predict academic percentage")
    if not {"Attendance","Study_Hours"}.issubset(df.columns):
        st.warning("Prediction is unavailable: Attendance and Study_Hours columns are missing.")
        st.write("Upload a larger dataset with real values for both fields. The model will use them to estimate Percentage.")
        st.info("Subject marks are not used as model inputs because Percentage is calculated from those marks (target leakage).")
    else:
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import make_pipeline
        from sklearn.impute import SimpleImputer
        from sklearn.preprocessing import StandardScaler
        from sklearn.linear_model import LinearRegression
        from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
        ml_df = df[["Attendance","Study_Hours","Percentage"]].dropna()
        if len(ml_df)<30:
            st.warning(f"Only {len(ml_df)} complete rows. At least 30–50 are recommended for this basic demonstration; more data is better.")
        else:
            test = st.slider("Test fraction", .15, .40, .20, .05)
            X, target = ml_df[["Attendance","Study_Hours"]], ml_df.Percentage
            Xtr,Xte,ytr,yte = train_test_split(X,target,test_size=test,random_state=42)
            model = make_pipeline(SimpleImputer(strategy="median"),StandardScaler(),LinearRegression())
            model.fit(Xtr,ytr); pred = model.predict(Xte)
            mae = mean_absolute_error(yte,pred)
            rmse = np.sqrt(mean_squared_error(yte,pred))
            r2 = r2_score(yte,pred) if len(yte)>1 else float("nan")
            a,b,c = st.columns(3)
            a.metric("MAE",f"{mae:.2f} points"); b.metric("RMSE",f"{rmse:.2f}")
            c.metric("R²",f"{r2:.3f}" if np.isfinite(r2) else "N/A")
            fig = px.scatter(x=yte,y=pred,labels={"x":"Actual percentage","y":"Predicted percentage"},
                             title="Actual vs predicted")
            fig.add_trace(go.Scatter(x=[0,100],y=[0,100],mode="lines",name="Ideal"))
            st.plotly_chart(fig,use_container_width=True)
            st.markdown("#### Try a prediction")
            a,b = st.columns(2)
            attendance_value = a.slider("Attendance (%)",0,100,85)
            study_value = b.slider("Study hours/day",0.0,12.0,3.0,.5)
            result = model.predict(pd.DataFrame({"Attendance":[attendance_value],"Study_Hours":[study_value]}))[0]
            st.metric("Estimated percentage",f"{np.clip(result,0,100):.2f}%")
            st.caption("Educational estimate only. Validate with larger representative data and cross-validation.")

with data_tab:
    st.subheader("Data quality and exports")
    a,b,c = st.columns(3)
    a.metric("Valid students",len(df))
    b.metric("Duplicate rows after cleaning",int(df.duplicated().sum()))
    c.metric("Missing cells",int(df.isna().sum().sum()))
    st.dataframe(df.describe(include="all").transpose(),use_container_width=True)
    st.dataframe(f,use_container_width=True,hide_index=True)
    st.download_button("Download filtered CSV",f.to_csv(index=False).encode(),
                       file_name="student_performance_filtered.csv",mime="text/csv")
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer,engine="openpyxl") as writer:
        f.to_excel(writer,index=False,sheet_name="Student Report")
        f[SUBJECTS+["Total","Percentage"]].describe().to_excel(writer,sheet_name="Summary")
    st.download_button("Download Excel report",buffer.getvalue(),
                       file_name="student_performance_report.xlsx",
                       mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

st.divider()
st.caption("Student Analytics Pro · Python · Pandas · NumPy · Streamlit · Plotly · Scikit-learn")
