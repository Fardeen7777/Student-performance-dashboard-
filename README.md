# Student Analytics Pro 🎓

An interactive Streamlit portfolio project for student academic performance analysis.

## Features
- KPI cards: student count, class average, topper and pass rate
- Interactive filters for grade, name and percentage range
- Interactive Plotly charts: rankings, grade distribution, box plots, subject averages and correlation heatmap
- Individual student report cards with subject marks and comparison against class averages
- Downloadable individual student CSV report
- Attendance analysis when genuine attendance data is supplied
- Baseline ML prediction using Attendance and Study_Hours when enough records are supplied
- Data-quality view and CSV/Excel exports
- CSV and Excel upload support

## Tech stack
Python, Pandas, NumPy, Streamlit, Plotly, Scikit-learn and OpenPyXL.

## Dataset columns
Required: `Name`, `Python`, `Statistics`, `DBMS` (subject marks from 0 to 100).

Optional: `Student_ID`, `Attendance` (0–100), `Study_Hours` (hours per day).

The app recalculates Total, Percentage and Grade from subject marks. It does not invent missing attendance or study-hour data.

## Machine-learning note
The ML baseline uses Attendance and Study_Hours to estimate Percentage. It intentionally does not use subject marks as predictors because Percentage is calculated from those same marks (target leakage). At least 30 complete records are required for the demonstration; more representative data and cross-validation are recommended. This is an educational model, not a reliable academic decision tool.

The supplied sample file contains 15 students and does not include Attendance or Study_Hours. Therefore, report cards and subject analytics work immediately; attendance and ML features unlock when those real columns are added.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy on Streamlit Community Cloud
1. Upload `app.py`, `requirements.txt`, `README.md` and the CSV to GitHub.
2. Keep `Final_Student_Report.csv` in the repository root or `data/` folder.
3. Create a Streamlit Community Cloud app from the GitHub repository.
4. Choose branch `main`, main file `app.py`, then deploy.

## Privacy
Use anonymized or synthetic records in a public repository. Do not publish identifiable or confidential student data.
