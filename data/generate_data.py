"""
generate_data.py
-----------------
Generates a realistic, synthetic hospital admissions dataset for this portfolio project.
Data is entirely synthetic (not real patient data / no PHI) but built to reflect real-world
patterns seen in hospital readmission analytics — modeled loosely on the structure of the
well-known UCI "Diabetes 130-US hospitals" readmission dataset, with risk factors (age, prior
admissions, length of stay, diagnosis category, discharge disposition) that genuinely drive the
30-day readmission label, so the analysis and modeling below reflect real healthcare-analytics
workflows rather than a toy dataset.

Run: python generate_data.py
Output: admissions.csv (in this folder)
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(7)

N_PATIENTS = 5000
N_ADMISSIONS = 8500
START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2025, 12, 31)

DIAGNOSIS_CATEGORIES = [
    "Circulatory", "Respiratory", "Diabetes", "Digestive",
    "Musculoskeletal", "Injury", "Genitourinary", "Other",
]
ADMISSION_TYPES = ["Emergency", "Urgent", "Elective"]
DISCHARGE_DISPOSITIONS = ["Home", "Home Health Service", "Skilled Nursing Facility", "Rehab Facility"]
INSURANCE_TYPES = ["Medicare", "Medicaid", "Private", "Self-Pay"]

# --- Patients ---
patient_ids = [f"PT{str(i).zfill(5)}" for i in range(1, N_PATIENTS + 1)]
ages = np.clip(np.random.normal(58, 18, N_PATIENTS), 18, 95).astype(int)
genders = np.random.choice(["Female", "Male"], size=N_PATIENTS, p=[0.52, 0.48])
insurance = np.random.choice(INSURANCE_TYPES, size=N_PATIENTS, p=[0.42, 0.20, 0.30, 0.08])

patients = pd.DataFrame({
    "PatientID": patient_ids,
    "Age": ages,
    "Gender": genders,
    "InsuranceType": insurance,
})

# each patient has a baseline "chronic illness burden" driving both admission frequency and readmission risk
chronic_burden = np.clip(np.random.gamma(2, 1.1, N_PATIENTS), 0, 8)
patients["_chronic_burden"] = chronic_burden

days_range = (END_DATE - START_DATE).days

# patients with higher chronic burden get admitted more often
admit_weights = (chronic_burden + 0.3) / (chronic_burden + 0.3).sum()
admission_patient_idx = np.random.choice(N_PATIENTS, size=N_ADMISSIONS, p=admit_weights)
admission_day_offset = np.random.randint(0, days_range + 1, size=N_ADMISSIONS)

rows = []
# track prior admission count per patient as we go (sorted by date)
order = np.argsort(admission_day_offset)
prior_count = {pid: 0 for pid in patient_ids}

for i in order:
    p_idx = admission_patient_idx[i]
    pat = patients.iloc[p_idx]
    admit_date = START_DATE + timedelta(days=int(admission_day_offset[i]))

    diag_probs = [0.22, 0.15, 0.13, 0.12, 0.10, 0.10, 0.08, 0.10]
    diagnosis = np.random.choice(DIAGNOSIS_CATEGORIES, p=diag_probs)
    admission_type = np.random.choice(ADMISSION_TYPES, p=[0.55, 0.25, 0.20])

    burden = pat["_chronic_burden"]
    los_mean = 2.5 + burden * 0.7 + (2 if diagnosis in ("Circulatory", "Respiratory") else 0)
    length_of_stay = max(1, int(np.random.poisson(los_mean)))

    num_lab_procedures = max(0, int(np.random.normal(35 + burden * 2, 12)))
    num_medications = max(0, int(np.random.normal(10 + burden * 1.5, 4)))

    prior_admissions = prior_count[pat["PatientID"]]

    disposition_probs = [0.68, 0.15, 0.11, 0.06]
    if burden > 4:
        disposition_probs = [0.50, 0.22, 0.18, 0.10]
    discharge_disposition = np.random.choice(DISCHARGE_DISPOSITIONS, p=disposition_probs)

    # --- readmission risk model (logistic combination of real risk factors + noise) ---
    risk_score = (
        -4.55
        + 0.28 * burden
        + 0.012 * pat["Age"]
        + 0.22 * prior_admissions
        + 0.06 * length_of_stay
        + (0.45 if admission_type == "Emergency" else 0)
        + (0.40 if discharge_disposition == "Skilled Nursing Facility" else 0)
        + (0.30 if diagnosis in ("Circulatory", "Respiratory") else 0)
    )
    prob_readmit = 1 / (1 + np.exp(-risk_score))
    readmitted_30d = np.random.binomial(1, min(prob_readmit, 0.85))

    rows.append({
        "AdmissionID": f"ADM{str(len(rows)+1).zfill(6)}",
        "PatientID": pat["PatientID"],
        "AdmissionDate": admit_date.date().isoformat(),
        "Age": int(pat["Age"]),
        "Gender": pat["Gender"],
        "InsuranceType": pat["InsuranceType"],
        "AdmissionType": admission_type,
        "PrimaryDiagnosisCategory": diagnosis,
        "LengthOfStayDays": length_of_stay,
        "NumLabProcedures": num_lab_procedures,
        "NumMedications": num_medications,
        "PriorAdmissions12Mo": prior_admissions,
        "DischargeDisposition": discharge_disposition,
        "Readmitted30Days": int(readmitted_30d),
    })

    prior_count[pat["PatientID"]] += 1

admissions = pd.DataFrame(rows).sort_values("AdmissionDate").reset_index(drop=True)
patients = patients.drop(columns=["_chronic_burden"])

admissions.to_csv("admissions.csv", index=False)
patients.to_csv("patients.csv", index=False)

print(f"Generated {len(admissions)} admissions across {len(patients)} patients.")
print(f"30-day readmission rate: {admissions['Readmitted30Days'].mean():.1%}")
