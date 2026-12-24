# Student Performance Analytics Dashboard

A Streamlit dashboard built from the supplied `Final_Student_Report.csv`.

## Features
- KPI cards: student count, average percentage, topper, pass rate
- Interactive grade and student-name filters
- Student explorer and subject breakdown
- Subject averages and marks distribution
- Grade distribution
- Data-quality and descriptive-statistics views
- CSV and Excel report downloads
- ML readiness explanation

## Dataset columns
`Student_ID`, `Name`, `Python`, `Statistics`, `DBMS`, `Total`, `Percentage`, `Grade`

The dashboard recalculates Total, Percentage and Grade from the three subject marks. It does not train the Phase 5 model on this report because `Study_Hours` and `Attendance` are absent, and predicting a percentage from marks used to calculate that percentage would cause target leakage.

## Run locally
1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the dashboard:

   ```bash
   streamlit run app.py
   ```

5. Open the local URL printed in the terminal (usually `http://localhost:8501`).

## Use another dataset
Use the sidebar uploader to upload CSV or XLSX. Required columns:
- `Name`
- `Python`
- `Statistics`
- `DBMS`

Optional columns such as `Student_ID`, `Attendance`, and `Study_Hours` are supported.

## Mobile note
On Android, use a cloud development environment that supports running Streamlit (for example, a hosted development workspace). `vscode.dev` alone edits files but does not run a local Streamlit server.
