# Week 2 - Statistical Analysis & Trend Identification (HR Data)

## Folder structure
```
hr-statistical-analysis/
├── data/hr_clean.csv                      <- input (REPLACE with your Week 1 clean file if column names match)
├── src/
│   ├── generate_dataset.py                <- fallback dataset generator (only if you don't have Week 1 file)
│   ├── stats_helpers.py                   <- Cohen's d, Cramer's V, eta^2, IQR outliers, describe table
│   └── analysis.py                        <- full pipeline: stats + charts + Excel + results.json
├── notebooks/week2_statistical_analysis.ipynb   <- step-by-step documented notebook (already executed)
├── outputs/
│   ├── hr_analysis_results.xlsx           <- exported analysis file (19 sheets)
│   ├── results.json
│   └── figures/*.png                      <- 9 charts
├── report/
│   ├── Week2_Statistical_Analysis_Report.docx / .pdf
│   └── build_report.js                    <- (optional) rebuilds the Word report
└── requirements.txt
```

## How to run (Windows)
```
python -m pip install -r requirements.txt
python src\analysis.py
jupyter notebook notebooks\week2_statistical_analysis.ipynb
```
(Use `python -m pip` because pip.exe is blocked on your laptop.)

## Using your own Week 1 data
Expected columns: employee_id, age, gender, department, education, work_mode, years_at_company, total_experience,
hire_date, monthly_salary, overtime_hours, training_hours, absenteeism_days, satisfaction_score, performance_rating,
promotions_last5, attrition (Yes/No).
If your names differ, rename columns in the CSV or edit the load section of analysis.py and the notebook.
Then run `python src\analysis.py path\to\your_file.csv`. Numbers in the Word report are from the included dataset,
so update the text if you swap in different data.
