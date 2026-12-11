1. Project Overview(WEEK2)

HR teams collect large amounts of employee data, but value comes from understanding what the numbers mean. This project analyses a cleaned HR dataset to answer questions such as:

What does a typical employee look like, and how much do employees vary?
Which HR metrics are related (experience and pay, training and performance, overtime and satisfaction)?
Do employees who leave differ from those who stay?
Do departments, genders or work modes differ in salary, performance or satisfaction?
Where are the attrition hot-spots, and what drives them?
2. Objectives
Conduct descriptive statistics: central tendency, variability and distribution shape.
Use visualizations (histograms, box plots, scatter plots, heatmaps) to depict patterns.
Apply inferential statistics: correlation analysis, t-tests, ANOVA, chi-square, regression.
Document the rationale for each method and interpret the results.
Deliver a reproducible analysis with exported results.
3. Dataset

data/hr_clean.csv contains 1,000 employee records (no missing values, no duplicate IDs).

Group	Columns
Identity / demographics	employee_id, age, gender, education
Job details	department, work_mode, years_at_company, total_experience, hire_date
Compensation	monthly_salary (INR)
Work patterns	overtime_hours, training_hours, absenteeism_days
Outcomes	satisfaction_score (1-10), performance_rating (1-5), promotions_last5, attrition (Yes/No)

Derived fields created during analysis: tenure_band, overtime_group (high if above 20 hours/month), attrition_flag, hire_year.

The included dataset is a simulated, already-cleaned HR dataset (see src/generate_dataset.py). You can replace it with your own cleaned file (see section 10).

4. Project Structure
hr-statistical-analysis/
├── data/
│   └── hr_clean.csv                         # Input dataset
├── src/
│   ├── analysis.py                          # Full pipeline: stats, charts, Excel export
│   ├── stats_helpers.py                     # Effect sizes, outlier rules, logistic regression (numpy)
│   └── generate_dataset.py                  # Optional simulated dataset generator
├── notebooks/
│   └── week2_statistical_analysis.ipynb     # Step-by-step documented notebook
├── outputs/
│   ├── hr_analysis_results.xlsx             # 19-sheet export of all statistical outputs
│   ├── results.json                         # Machine-readable summary of results
│   └── figures/                             # 9 charts (PNG)
├── report/
│   ├── Week2_Statistical_Analysis_Report.docx   # Full written report
│   └── build_report.js                      # Optional: rebuilds the Word report
├── requirements.txt
└── README.md
5. Methodology
Step	Technique	Why
Descriptive statistics	Mean, median, mode, std, variance, IQR, CV, skewness, kurtosis	Summarise centre, spread and shape
Normality check	Shapiro-Wilk	Decide parametric vs non-parametric tests
Outlier detection	1.5 x IQR rule and z-score (abs > 3)	Flag anomalies without deleting valid data
Correlation	Pearson and Spearman	Linear and rank-based relationships (ratings are ordinal)
Two-group comparison	Welch t-test, Mann-Whitney U	Robust to unequal variances and skewness
Multi-group comparison	One-way ANOVA, Kruskal-Wallis, Tukey HSD	Compare 3+ groups, then find which pairs differ
Categorical association	Chi-square test	Attrition vs department / overtime group
Effect sizes	Cohen's d, eta squared, Cramer's V	With n = 1,000 even trivial differences are "significant", so size matters
Confidence intervals	95% CI of the mean	Quantify estimate uncertainty
Attrition drivers	Logistic regression on standardised features	Rank drivers by odds ratio
Trends	Group summaries by department, tenure, work mode, hire year	Identify hot-spots and patterns

Significance level: alpha = 0.05.

6. Key Findings

(Results from the included dataset; attrition rate = 17.7%.)

Attrition

Employees working more than 20 overtime hours per month leave at about 43.5%, versus 14.4% for others (roughly 3x).
Attrition falls with tenure: 40.7% in the first year, down to 7.1% after 10+ years.
Leavers have much lower satisfaction (Cohen's d about -0.87, large), lower salary (d about -0.61) and more overtime (d about 0.60).
Operations (25.5%) and Customer Support (20.0%) have the highest attrition, though the department difference is not statistically significant at 5%.

Correlations

Experience and salary: r = 0.65 (strong).
Overtime and satisfaction: r = -0.41.
Training hours and performance: r = 0.34 (about +0.17 rating points per 10 training hours).
Satisfaction and performance: r = 0.33.

Group differences

Salary differs by department (department explains about 23% of salary variance); Engineering is highest and Customer Support lowest.
Performance ratings do not differ significantly across departments.
No significant raw gender pay difference (unadjusted comparison).
Satisfaction is higher for hybrid and remote employees than onsite (small effect).

Logistic regression (odds ratio per +1 SD)

Feature	Odds ratio	Effect
satisfaction_score	0.52	Lowers leaving risk
monthly_salary	0.53	Lowers leaving risk
overtime_hours	1.45	Raises leaving risk
years_at_company	0.81	Lowers leaving risk
7. Visualizations
	
Histograms	Boxplots
Correlation	Scatter
Attrition trends	Attrition drivers

All 9 figures are in outputs/figures/.

8. Recommendations
Reduce overtime: cap and monitor overtime, especially in Operations and Engineering.
Strengthen first-year onboarding: mentoring and 90-day check-ins, since early-tenure attrition is highest.
Track satisfaction: run pulse surveys and stay interviews for low-satisfaction employees.
Invest in training: it shows a clear association with performance and is a low-cost lever.
Review pay bands: especially for Customer Support, where pay is lowest and attrition high.
Offer flexibility: hybrid and remote staff report higher satisfaction.
Audit pay equity properly: adjust for role, experience and education before drawing gender-pay conclusions.
9. How to Run

Requirements: Python 3.10 or newer.

bash
# 1. Go to the project folder (the one containing src/, data/, notebooks/)
cd hr-statistical-analysis

# 2. Install dependencies
python -m pip install -r requirements.txt

# 3. Run the full pipeline (creates charts, Excel and JSON in outputs/)
python src/analysis.py

# 4. Open the notebook
jupyter notebook notebooks/week2_statistical_analysis.ipynb

In the notebook choose Kernel > Restart & Run All. In VS Code, open the .ipynb, select your Python kernel and click Run All.

Outputs generated by analysis.py: 9 PNG charts, hr_analysis_results.xlsx (descriptive stats, normality tests, outliers, correlations, hypothesis tests, Tukey post-hoc, confidence intervals, logistic regression, trend tables and the analysed dataset) and results.json.

10. Using Your Own Data

Replace data/hr_clean.csv with your own cleaned file, keeping these column names:

employee_id, age, gender, department, education, work_mode, years_at_company, total_experience, hire_date, monthly_salary, overtime_hours, training_hours, absenteeism_days, satisfaction_score, performance_rating, promotions_last5, attrition

Then rerun python src/analysis.py and the notebook. You can also pass a custom path:

bash
python src/analysis.py path/to/your_file.csv

If your column names differ, rename them in the CSV or edit the load section of src/analysis.py and the notebook. Note that the numbers quoted in this README and the Word report describe the included dataset.

11. Troubleshooting
Problem	Fix
can't open file ... src\analysis.py	You are in the wrong folder. cd into the folder that directly contains src/. Zip files often create a folder inside a folder.
pip is blocked or not recognised	Use python -m pip install -r requirements.txt
DLL load failed ... Application Control policy has blocked this file	Your system blocks some compiled libraries. This project avoids scikit-learn for that reason. Use VS Code or Google Colab if another library is blocked.
jupyter not recognised	Use python -m notebook, or run the notebook in VS Code
ModuleNotFoundError	Rerun python -m pip install -r requirements.txt
12. Tech Stack

Python, pandas, NumPy, SciPy, Matplotlib, Seaborn, openpyxl, Jupyter Notebook.

13. Limitations
Results show associations, not causation.
The included dataset is simulated and cleaned; real-world effect sizes may differ.
The gender pay comparison is unadjusted for role, experience and education.
The hire-year trend counts current employees only, so older cohorts are understated (survivorship effect).
Multiple tests were run without p-value correction; borderline results should be treated cautiously.
