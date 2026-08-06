# Power BI Dashboard — Build Guide

This folder has ready-to-import CSVs so you can build the dashboard yourself in Power BI
Desktop and add real screenshots to your GitHub repo:

- `admissions.csv` — raw admission-level data
- `admissions_with_cohorts.csv` — same data plus AgeBand and PriorAdmitBucket cohort labels (output of `notebooks/02_patient_cohort_analysis.ipynb`)

## Steps

1. **Open Power BI Desktop → Get Data → Text/CSV** → import `admissions_with_cohorts.csv`.
2. **Suggested DAX measures** (`Modeling > New Measure`):
   ```
   Total Admissions = COUNTROWS(admissions_with_cohorts)
   Readmission Rate = DIVIDE(SUM(admissions_with_cohorts[Readmitted30Days]), [Total Admissions])
   Avg Length of Stay = AVERAGE(admissions_with_cohorts[LengthOfStayDays])
   High Utilizer Admissions = CALCULATE([Total Admissions], admissions_with_cohorts[PriorAdmitBucket]="3+ prior (high utilizer)")
   ```
3. **Suggested pages/visuals**:
   - **Overview**: KPI cards (Total Admissions, Readmission Rate, Avg LOS) + monthly admissions
     trend line + admissions-by-diagnosis bar chart
   - **Risk Cohorts**: Readmission rate by Age Band (bar chart), by Prior-Admission bucket (bar
     chart), and an Age Band x Diagnosis matrix/heatmap visual
   - **Discharge & Utilization**: Readmission rate by Discharge Disposition and Admission Type,
     Avg Length of Stay by Diagnosis Category
   - **Filters**: slicers for Diagnosis Category, Age Band, Insurance Type, and a date range slicer
4. **Export**: `File > Export > Export to PDF` or take screenshots, drop them into `images/`, and
   reference them in the main `README.md` so recruiters can see the dashboard without opening
   Power BI.
5. **Save the `.pbix` file into this folder** before pushing to GitHub, so the actual dashboard
   file is part of your portfolio, not just the data.

## Why this matters for your resume
Pairing the Python/ML notebooks with a real Power BI dashboard in the same repo demonstrates the
exact combination on your resume — Python, statistics/ML, and Power BI — applied to a healthcare
analytics use case, which broadens your portfolio beyond retail/e-commerce.
