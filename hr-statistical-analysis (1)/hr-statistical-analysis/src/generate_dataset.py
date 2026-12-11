"""
Fallback dataset generator.

Use this ONLY if you do not have your Week 1 cleaned file.
It produces a realistic, already-clean HR dataset (1,000 employees) with
built-in (but noisy) relationships so the Week 2 analysis has real patterns to find.

Run:  python src/generate_dataset.py
Out:  data/hr_clean.csv
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
N = 1000
rng = np.random.default_rng(SEED)

departments = ["Engineering", "Sales", "HR", "Finance", "Marketing", "Operations", "Customer Support"]
dept_p = [0.28, 0.17, 0.06, 0.09, 0.10, 0.16, 0.14]
dept_salary_mult = {"Engineering": 1.30, "Sales": 1.05, "HR": 0.95, "Finance": 1.15,
                    "Marketing": 1.00, "Operations": 0.90, "Customer Support": 0.75}
dept_attr_bump = {"Engineering": 0.00, "Sales": 0.06, "HR": -0.02, "Finance": -0.03,
                  "Marketing": 0.01, "Operations": 0.03, "Customer Support": 0.08}

df = pd.DataFrame({"employee_id": [f"EMP{1000+i}" for i in range(N)]})
df["age"] = np.clip(rng.normal(34, 7.5, N).round(), 21, 60).astype(int)
df["gender"] = rng.choice(["Male", "Female"], N, p=[0.56, 0.44])
df["department"] = rng.choice(departments, N, p=dept_p)
df["education"] = rng.choice(["Diploma", "Bachelor", "Master", "PhD"], N, p=[0.08, 0.57, 0.31, 0.04])
df["work_mode"] = rng.choice(["Onsite", "Hybrid", "Remote"], N, p=[0.45, 0.40, 0.15])

# Tenure (years) loosely tied to age
max_tenure = np.clip(df["age"] - 21, 0.5, 20)
df["years_at_company"] = np.round(rng.uniform(0.2, 1, N) * np.minimum(max_tenure, 15), 1)
df["total_experience"] = np.round(df["years_at_company"] + np.clip(df["age"] - 22 - df["years_at_company"], 0, 8) * rng.uniform(0.2, 0.9, N), 1)
hire_dates = pd.Timestamp("2026-06-30") - pd.to_timedelta((df["years_at_company"] * 365).round(), unit="D")
df["hire_date"] = hire_dates.dt.date
df["hire_year"] = pd.to_datetime(df["hire_date"]).dt.year

# Salary (INR / month): driven by department, experience, education + noise (right-skewed)
edu_mult = df["education"].map({"Diploma": 0.85, "Bachelor": 1.0, "Master": 1.15, "PhD": 1.35})
base = 28000 + 2600 * df["total_experience"]
salary = base * df["department"].map(dept_salary_mult) * edu_mult * rng.lognormal(0, 0.12, N)
df["monthly_salary"] = (np.round(salary / 500) * 500).astype(int)

# Work patterns
df["overtime_hours"] = np.clip(rng.gamma(2.0, 5.0, N) * np.where(df["department"].isin(["Engineering", "Operations"]), 1.3, 0.9), 0, 60).round().astype(int)
df["training_hours"] = np.clip(rng.normal(32, 14, N), 0, 90).round().astype(int)
df["absenteeism_days"] = np.clip(rng.poisson(4.5, N) + (df["overtime_hours"] > 25) * rng.poisson(1.5, N), 0, 30)

# Satisfaction (1-10): lower with overtime, higher with salary & remote/hybrid
sal_z = (df["monthly_salary"] - df["monthly_salary"].mean()) / df["monthly_salary"].std()
sat = 6.6 - 0.07 * (df["overtime_hours"] - 10) + 0.35 * sal_z + df["work_mode"].map({"Onsite": 0, "Hybrid": 0.4, "Remote": 0.6}) + rng.normal(0, 1.1, N)
df["satisfaction_score"] = np.clip(sat, 1, 10).round(1)

# Performance rating (1-5): training + satisfaction + experience + noise
perf = 2.2 + 0.018 * df["training_hours"] + 0.17 * df["satisfaction_score"] + 0.03 * df["years_at_company"] + rng.normal(0, 0.55, N)
df["performance_rating"] = np.clip(np.round(perf), 1, 5).astype(int)

# Promotions in last 5 years
lam = 0.15 + 0.12 * (df["performance_rating"] - 1) + 0.04 * df["years_at_company"]
df["promotions_last5"] = np.clip(rng.poisson(lam), 0, 4)

# Attrition (Yes/No): low satisfaction, high overtime, low salary, short tenure, dept effect
logit = (-1.35 - 0.45 * (df["satisfaction_score"] - 6.5) + 0.035 * (df["overtime_hours"] - 12)
         - 0.55 * sal_z - 0.06 * df["years_at_company"] + df["department"].map(dept_attr_bump) * 5
         - 0.15 * df["promotions_last5"])
p = 1 / (1 + np.exp(-logit))
df["attrition"] = np.where(rng.uniform(size=N) < p, "Yes", "No")

# A few genuine anomalies (kept on purpose so outlier detection has something real to find)
idx = rng.choice(N, 6, replace=False)
df.loc[idx[:3], "monthly_salary"] = (df.loc[idx[:3], "monthly_salary"] * rng.uniform(2.4, 3.0, 3)).astype(int)
df.loc[idx[3:5], "absenteeism_days"] = [28, 30]
df.loc[idx[5], "overtime_hours"] = 60

df = df.drop(columns=["hire_year"]).sort_values("employee_id").reset_index(drop=True)
out = Path(__file__).resolve().parent.parent / "data" / "hr_clean.csv"
df.to_csv(out, index=False)
print(f"Saved {len(df)} rows x {df.shape[1]} cols -> {out}")
