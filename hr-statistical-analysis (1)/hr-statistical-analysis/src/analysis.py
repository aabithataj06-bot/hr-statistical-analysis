"""
Week 2 - Statistical Analysis & Trend Identification (HR data)
Run:  python src/analysis.py [path_to_clean_csv]
Outputs: outputs/figures/*.png, outputs/hr_analysis_results.xlsx, outputs/results.json
"""
import sys, json, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from stats_helpers import *

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parent.parent
DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "data" / "hr_clean.csv"
FIG = ROOT / "outputs" / "figures"; FIG.mkdir(parents=True, exist_ok=True)
ALPHA = 0.05
sns.set_theme(style="whitegrid", palette="deep", font_scale=1.0)
R = {}  # everything the report needs

def save(name):
    plt.tight_layout(); plt.savefig(FIG / name, dpi=150); plt.close()

# ------------------------------------------------------------------ 1. LOAD
df = pd.read_csv(DATA, parse_dates=["hire_date"])
df["hire_year"] = df["hire_date"].dt.year
df["attrition_flag"] = (df["attrition"] == "Yes").astype(int)
df["tenure_band"] = pd.cut(df["years_at_company"], [-0.01, 1, 3, 5, 10, 30],
                           labels=["<1 yr", "1-3 yrs", "3-5 yrs", "5-10 yrs", "10+ yrs"])
df["overtime_group"] = np.where(df["overtime_hours"] > 20, "High OT (>20h)", "Normal OT (<=20h)")
R["n_rows"], R["n_cols"] = int(df.shape[0]), int(df.shape[1] - 4)
R["attrition_rate"] = float(df["attrition_flag"].mean() * 100)
num_cols = ["age", "years_at_company", "total_experience", "monthly_salary", "overtime_hours",
            "training_hours", "absenteeism_days", "satisfaction_score", "performance_rating", "promotions_last5"]

# ------------------------------------------------------------------ 2. DESCRIPTIVE
desc = describe_full(df, num_cols)
R["desc"] = desc.set_index("variable")[["mean", "median", "std", "min", "max", "skewness"]].to_dict("index")
cat_summary = {c: df[c].value_counts().to_frame("count").assign(percent=lambda x: (x["count"] / len(df) * 100).round(1))
               for c in ["department", "gender", "education", "work_mode", "attrition"]}

# Normality
norm_rows = []
for c in num_cols:
    s = df[c].sample(min(len(df), 5000), random_state=1)
    w, p = stats.shapiro(s)
    norm_rows.append({"variable": c, "shapiro_W": w, "p_value": p, "skewness": stats.skew(df[c]),
                      "normal_at_5%": "Yes" if p > ALPHA else "No"})
norm = pd.DataFrame(norm_rows).round(4)

# Outliers
out_rows = []
for c in ["monthly_salary", "overtime_hours", "absenteeism_days", "training_hours", "satisfaction_score"]:
    mask, lo, hi = iqr_outliers(df[c])
    z = np.abs(stats.zscore(df[c]))
    out_rows.append({"variable": c, "iqr_lower": lo, "iqr_upper": hi, "iqr_outliers": int(mask.sum()),
                     "zscore>3_outliers": int((z > 3).sum()), "pct_outliers": mask.mean() * 100})
outliers = pd.DataFrame(out_rows).round(2)
R["outliers"] = outliers.set_index("variable")[["iqr_outliers", "zscore>3_outliers"]].to_dict("index")
sal_mask, sal_lo, sal_hi = iqr_outliers(df["monthly_salary"])
salary_outlier_rows = df.loc[sal_mask, ["employee_id", "department", "total_experience", "monthly_salary"]].sort_values("monthly_salary", ascending=False)

# ------------------------------------------------------------------ 3. VISUALS
# Fig 1 histograms
fig, axes = plt.subplots(2, 3, figsize=(14, 7))
for ax, c, col in zip(axes.ravel(), ["age", "monthly_salary", "overtime_hours", "training_hours", "satisfaction_score", "absenteeism_days"],
                      sns.color_palette("deep", 6)):
    sns.histplot(df[c], kde=True, ax=ax, color=col, bins=30)
    ax.axvline(df[c].mean(), color="red", ls="--", lw=1.2, label=f"mean {df[c].mean():.1f}")
    ax.axvline(df[c].median(), color="black", ls=":", lw=1.2, label=f"median {df[c].median():.1f}")
    ax.set_title(c.replace("_", " ").title()); ax.legend(fontsize=8)
save("01_histograms.png")

# Fig 2 boxplots salary / performance by department
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
order = df.groupby("department")["monthly_salary"].median().sort_values(ascending=False).index
sns.boxplot(data=df, x="department", y="monthly_salary", order=order, ax=axes[0])
axes[0].set_title("Monthly Salary by Department"); axes[0].tick_params(axis="x", rotation=40)
sns.boxplot(data=df, x="department", y="satisfaction_score", order=order, ax=axes[1])
axes[1].set_title("Satisfaction Score by Department"); axes[1].tick_params(axis="x", rotation=40)
save("02_boxplots_department.png")

# Fig 3 categorical counts
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
sns.countplot(data=df, x="performance_rating", ax=axes[0]); axes[0].set_title("Performance Rating Distribution")
sns.countplot(data=df, y="department", order=df["department"].value_counts().index, ax=axes[1]); axes[1].set_title("Headcount by Department")
df["attrition"].value_counts().plot.pie(autopct="%1.1f%%", ax=axes[2], colors=["#4C72B0", "#C44E52"], startangle=90)
axes[2].set_ylabel(""); axes[2].set_title("Attrition Split")
save("03_categorical_overview.png")

# ------------------------------------------------------------------ 4. CORRELATION
corr_p = df[num_cols].corr(method="pearson")
corr_s = df[num_cols].corr(method="spearman")
plt.figure(figsize=(10, 8))
mask = np.triu(np.ones_like(corr_p, dtype=bool))
sns.heatmap(corr_p, mask=mask, annot=True, fmt=".2f", cmap="coolwarm", center=0, vmin=-1, vmax=1, square=True, cbar_kws={"shrink": .8})
plt.title("Pearson Correlation Matrix")
save("04_correlation_heatmap.png")

pairs = [("training_hours", "performance_rating"), ("satisfaction_score", "performance_rating"),
         ("years_at_company", "monthly_salary"), ("total_experience", "monthly_salary"),
         ("overtime_hours", "satisfaction_score"), ("overtime_hours", "absenteeism_days"),
         ("monthly_salary", "satisfaction_score"), ("performance_rating", "promotions_last5")]
corr_rows = []
for x, y in pairs:
    r, p = stats.pearsonr(df[x], df[y]); rho, ps = stats.spearmanr(df[x], df[y])
    strength = "weak" if abs(r) < .3 else "moderate" if abs(r) < .6 else "strong"
    corr_rows.append({"variable_x": x, "variable_y": y, "pearson_r": r, "pearson_p": p, "spearman_rho": rho,
                      "spearman_p": ps, "r_squared": r ** 2, "strength": strength, "result": verdict(p)})
corr_tests = pd.DataFrame(corr_rows)
R["corr"] = {f"{r.variable_x}~{r.variable_y}": {"r": float(r.pearson_r), "p": float(r.pearson_p), "rho": float(r.spearman_rho)}
             for r in corr_tests.itertuples()}

fig, axes = plt.subplots(2, 2, figsize=(13, 10))
for ax, (x, y, lab) in zip(axes.ravel(), [("training_hours", "performance_rating", "Training hours vs Performance"),
                                          ("satisfaction_score", "performance_rating", "Satisfaction vs Performance"),
                                          ("total_experience", "monthly_salary", "Experience vs Salary"),
                                          ("overtime_hours", "satisfaction_score", "Overtime vs Satisfaction")]):
    jitter = 0.08 * np.random.default_rng(0).standard_normal(len(df)) if y == "performance_rating" else 0
    ax.scatter(df[x], df[y] + jitter, alpha=.35, s=14)
    m, b, r, p, _ = stats.linregress(df[x], df[y])
    xs = np.linspace(df[x].min(), df[x].max(), 50); ax.plot(xs, m * xs + b, color="red", lw=2)
    ax.set_title(f"{lab}\nr = {r:.2f}, p {'< 0.001' if p < .001 else f'= {p:.3f}'}"); ax.set_xlabel(x); ax.set_ylabel(y)
save("05_scatter_relationships.png")

# Simple linear regression performance ~ training
lr = stats.linregress(df["training_hours"], df["performance_rating"])
R["linreg"] = {"slope": lr.slope, "intercept": lr.intercept, "r2": lr.rvalue ** 2, "p": lr.pvalue}

# ------------------------------------------------------------------ 5. HYPOTHESIS TESTS
tests = []
def add(name, h0, test, stat, p, effect_name, effect, conclusion):
    tests.append({"test": name, "H0": h0, "method": test, "statistic": stat, "p_value": p, "effect_size_type": effect_name,
                  "effect_size": effect, "decision_at_5%": "Reject H0" if p < ALPHA else "Fail to reject H0", "interpretation": conclusion})

# T1: salary Left vs Stayed
a, b = df.loc[df.attrition == "Yes", "monthly_salary"], df.loc[df.attrition == "No", "monthly_salary"]
lev_p = stats.levene(a, b).pvalue
t, p = stats.ttest_ind(a, b, equal_var=False); u, pu = stats.mannwhitneyu(a, b)
d = cohens_d(a, b)
add("T1 Salary: leavers vs stayers", "Mean salary equal in both groups", "Welch t-test", t, p, "Cohen's d", d,
    f"Leavers earn Rs {a.mean():,.0f} vs {b.mean():,.0f} (effect {effect_label(d)}). Mann-Whitney p={pu:.4g} agrees.")
# T2: satisfaction
a2, b2 = df.loc[df.attrition == "Yes", "satisfaction_score"], df.loc[df.attrition == "No", "satisfaction_score"]
t2, p2 = stats.ttest_ind(a2, b2, equal_var=False); pu2 = stats.mannwhitneyu(a2, b2).pvalue; d2 = cohens_d(a2, b2)
add("T2 Satisfaction: leavers vs stayers", "Mean satisfaction equal", "Welch t-test", t2, p2, "Cohen's d", d2,
    f"Leavers {a2.mean():.2f} vs stayers {b2.mean():.2f} (effect {effect_label(d2)}). Mann-Whitney p={pu2:.4g}.")
# T3: overtime
a3, b3 = df.loc[df.attrition == "Yes", "overtime_hours"], df.loc[df.attrition == "No", "overtime_hours"]
t3, p3 = stats.ttest_ind(a3, b3, equal_var=False); d3 = cohens_d(a3, b3)
add("T3 Overtime: leavers vs stayers", "Mean overtime equal", "Welch t-test", t3, p3, "Cohen's d", d3,
    f"Leavers {a3.mean():.1f}h vs stayers {b3.mean():.1f}h per month (effect {effect_label(d3)}).")
# T4: gender salary
m_, f_ = df.loc[df.gender == "Male", "monthly_salary"], df.loc[df.gender == "Female", "monthly_salary"]
t4, p4 = stats.ttest_ind(m_, f_, equal_var=False); d4 = cohens_d(m_, f_)
add("T4 Salary: male vs female", "Mean salary equal across gender", "Welch t-test", t4, p4, "Cohen's d", d4,
    f"Male {m_.mean():,.0f} vs Female {f_.mean():,.0f} (effect {effect_label(d4)}). Raw gap only; not controlled for dept/experience.")
# T5: ANOVA performance by dept
groups = [g["performance_rating"].values for _, g in df.groupby("department")]
F, pF = stats.f_oneway(*groups); H, pH = stats.kruskal(*groups); e2 = eta_squared(groups)
add("T5 Performance across departments", "Mean rating equal across departments", "One-way ANOVA", F, pF, "eta squared", e2,
    f"Kruskal-Wallis p={pH:.4g}. Effect {'small' if e2 < .06 else 'medium' if e2 < .14 else 'large'}.")
# T6: ANOVA salary by dept
groups_s = [g["monthly_salary"].values for _, g in df.groupby("department")]
F2, pF2 = stats.f_oneway(*groups_s); e22 = eta_squared(groups_s)
add("T6 Salary across departments", "Mean salary equal across departments", "One-way ANOVA", F2, pF2, "eta squared", e22,
    f"Department explains {e22*100:.1f}% of salary variance.")
# T7: ANOVA satisfaction by work mode
groups_w = [g["satisfaction_score"].values for _, g in df.groupby("work_mode")]
F3, pF3 = stats.f_oneway(*groups_w); e23 = eta_squared(groups_w)
add("T7 Satisfaction across work modes", "Mean satisfaction equal across work modes", "One-way ANOVA", F3, pF3, "eta squared", e23,
    "Means: " + ", ".join(f"{k} {v:.2f}" for k, v in df.groupby('work_mode')['satisfaction_score'].mean().items()))
# T8-9: chi-square
ct1 = pd.crosstab(df["department"], df["attrition"]); c1, pc1, dof1, _ = stats.chi2_contingency(ct1); v1 = cramers_v(ct1)
add("T8 Attrition vs department", "Attrition independent of department", "Chi-square", c1, pc1, "Cramer's V", v1,
    f"dof={dof1}. Highest attrition: {df.groupby('department')['attrition_flag'].mean().idxmax()}.")
ct2 = pd.crosstab(df["overtime_group"], df["attrition"]); c2, pc2, dof2, _ = stats.chi2_contingency(ct2); v2 = cramers_v(ct2)
rates_ot = df.groupby("overtime_group")["attrition_flag"].mean() * 100
add("T9 Attrition vs overtime group", "Attrition independent of overtime group", "Chi-square", c2, pc2, "Cramer's V", v2,
    "Attrition: " + ", ".join(f"{k} {v:.1f}%" for k, v in rates_ot.items()))
# T10: perf vs promotions (Spearman)
rho, pr = stats.spearmanr(df["performance_rating"], df["promotions_last5"])
add("T10 Performance vs promotions", "No monotonic relationship", "Spearman correlation", rho, pr, "rho", rho,
    f"Higher-rated employees are promoted more often (rho={rho:.2f}).")
hyp = pd.DataFrame(tests)
R["tests"] = [{"test": r.test, "method": r.method, "stat": float(r.statistic), "p": float(r.p_value),
               "effect_type": r.effect_size_type, "effect": float(r.effect_size), "decision": r._8,
               "interp": r.interpretation} for r in hyp.itertuples()]

# Post-hoc Tukey on department salary
tk = stats.tukey_hsd(*groups_s)
names = [n for n, _ in df.groupby("department")]
tuk_rows = []
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        tuk_rows.append({"group_1": names[i], "group_2": names[j], "mean_diff": groups_s[i].mean() - groups_s[j].mean(),
                         "p_adj": tk.pvalue[i, j], "significant": tk.pvalue[i, j] < ALPHA})
tukey = pd.DataFrame(tuk_rows).round(4)

# Confidence intervals
ci_rows = []
for c in ["monthly_salary", "satisfaction_score", "training_hours", "overtime_hours"]:
    s = df[c]; lo, hi = stats.t.interval(0.95, len(s) - 1, loc=s.mean(), scale=stats.sem(s))
    ci_rows.append({"variable": c, "mean": s.mean(), "ci95_lower": lo, "ci95_upper": hi})
ci = pd.DataFrame(ci_rows).round(2)

# ------------------------------------------------------------------ 6. TRENDS
dept_stats = df.groupby("department").agg(headcount=("employee_id", "count"), avg_salary=("monthly_salary", "mean"),
    avg_satisfaction=("satisfaction_score", "mean"), avg_performance=("performance_rating", "mean"),
    avg_overtime=("overtime_hours", "mean"), attrition_pct=("attrition_flag", lambda s: s.mean() * 100)).round(2).sort_values("attrition_pct", ascending=False)
tenure_stats = df.groupby("tenure_band", observed=True).agg(headcount=("employee_id", "count"), attrition_pct=("attrition_flag", lambda s: s.mean() * 100),
    avg_salary=("monthly_salary", "mean"), avg_satisfaction=("satisfaction_score", "mean")).round(2)
hire_stats = df.groupby("hire_year").agg(hires=("employee_id", "count"), avg_salary=("monthly_salary", "mean"),
    avg_performance=("performance_rating", "mean"), attrition_pct=("attrition_flag", lambda s: s.mean() * 100)).round(2)
mode_stats = df.groupby("work_mode").agg(headcount=("employee_id", "count"), avg_satisfaction=("satisfaction_score", "mean"),
    avg_performance=("performance_rating", "mean"), attrition_pct=("attrition_flag", lambda s: s.mean() * 100)).round(2)
perf_stats = df.groupby("performance_rating").agg(headcount=("employee_id", "count"), avg_training=("training_hours", "mean"),
    avg_satisfaction=("satisfaction_score", "mean"), avg_promotions=("promotions_last5", "mean")).round(2)
R["dept_attr"] = dept_stats["attrition_pct"].to_dict(); R["tenure_attr"] = tenure_stats["attrition_pct"].to_dict()
R["mode_sat"] = mode_stats["avg_satisfaction"].to_dict(); R["hire_hires"] = {int(k): int(v) for k, v in hire_stats["hires"].items()}
R["dept_salary"] = dept_stats["avg_salary"].to_dict()

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
ds = dept_stats.reset_index()
sns.barplot(data=ds, x="attrition_pct", y="department", ax=axes[0], color="#C44E52")
axes[0].axvline(R["attrition_rate"], color="black", ls="--", label=f"Overall {R['attrition_rate']:.1f}%"); axes[0].legend()
axes[0].set_title("Attrition Rate by Department (%)")
ts = tenure_stats.reset_index()
sns.barplot(data=ts, x="tenure_band", y="attrition_pct", ax=axes[1], color="#4C72B0"); axes[1].set_title("Attrition Rate by Tenure Band (%)")
save("06_attrition_trends.png")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
hs = hire_stats.reset_index()
axes[0].bar(hs["hire_year"], hs["hires"], color="#55A868"); axes[0].set_title("Hiring Trend (Employees by Hire Year)")
axes[0].set_xlabel("Hire year"); axes[0].set_ylabel("Employees currently on record")
axes[1].plot(hs["hire_year"], hs["avg_salary"], marker="o"); axes[1].set_title("Average Salary by Hire-Year Cohort")
axes[1].set_xlabel("Hire year"); axes[1].set_ylabel("Avg monthly salary (Rs)")
save("07_hiring_cohort_trends.png")

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
sns.boxplot(data=df, x="attrition", y="satisfaction_score", ax=axes[0]); axes[0].set_title("Satisfaction: Stayed vs Left")
sns.boxplot(data=df, x="attrition", y="overtime_hours", ax=axes[1]); axes[1].set_title("Overtime Hours: Stayed vs Left")
save("08_attrition_drivers.png")

# ------------------------------------------------------------------ 7. LOGISTIC REGRESSION (attrition drivers)
feat = ["satisfaction_score", "overtime_hours", "monthly_salary", "years_at_company", "training_hours", "performance_rating", "promotions_last5"]
Xs = standardize(df[feat]); _icpt, _coef = logistic_irls(Xs, df["attrition_flag"])
logit_df = pd.DataFrame({"feature": feat, "std_coefficient": _coef, "odds_ratio_per_1SD": np.exp(_coef)}).sort_values("std_coefficient", key=abs, ascending=False).round(3)
R["logit"] = logit_df.set_index("feature")["odds_ratio_per_1SD"].to_dict()
plt.figure(figsize=(8, 5))
colors = ["#C44E52" if v > 0 else "#4C72B0" for v in logit_df["std_coefficient"]]
plt.barh(logit_df["feature"], logit_df["std_coefficient"], color=colors); plt.gca().invert_yaxis()
plt.axvline(0, color="black", lw=.8); plt.title("Attrition Drivers (Std. Logistic Coefficients)\nred = raises leaving risk, blue = lowers it")
save("09_attrition_logit.png")

# ------------------------------------------------------------------ 8. EXPORT EXCEL
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
xl_path = ROOT / "outputs" / "hr_analysis_results.xlsx"
readme = pd.DataFrame({"Sheet": ["Descriptive_Stats", "Categorical_Summary", "Normality_Tests", "Outliers", "Correlation_Pearson", "Correlation_Spearman",
    "Correlation_Tests", "Hypothesis_Tests", "Tukey_PostHoc_Salary", "Confidence_Intervals", "Attrition_Logit", "Dept_Summary", "Tenure_Summary",
    "HireYear_Trend", "WorkMode_Summary", "Performance_Summary", "Salary_Outliers", "Analyzed_Data"],
    "Contents": ["Mean/median/mode/std/IQR/skew/kurtosis for numeric variables", "Counts and % for categorical variables", "Shapiro-Wilk results",
    "IQR and z-score outlier counts", "Pearson correlation matrix", "Spearman correlation matrix", "Selected variable-pair correlation tests",
    "10 hypothesis tests with effect sizes and decisions", "Tukey HSD pairwise department salary comparison", "95% CI for the mean",
    "Standardised logistic regression for attrition", "Metrics by department", "Metrics by tenure band", "Hiring/cohort trend",
    "Metrics by work mode", "Metrics by performance rating", "Employees flagged as salary outliers", "Full dataset with derived columns"]})
with pd.ExcelWriter(xl_path, engine="openpyxl") as w:
    readme.to_excel(w, sheet_name="README", index=False)
    desc.to_excel(w, sheet_name="Descriptive_Stats", index=False)
    cs = pd.concat([t.reset_index().set_axis(["category", "count", "percent"], axis=1).assign(variable=k) for k, t in cat_summary.items()])[["variable", "category", "count", "percent"]]
    cs.to_excel(w, sheet_name="Categorical_Summary", index=False)
    norm.to_excel(w, sheet_name="Normality_Tests", index=False)
    outliers.to_excel(w, sheet_name="Outliers", index=False)
    corr_p.round(3).to_excel(w, sheet_name="Correlation_Pearson"); corr_s.round(3).to_excel(w, sheet_name="Correlation_Spearman")
    corr_tests.round(5).to_excel(w, sheet_name="Correlation_Tests", index=False)
    hyp.round(5).to_excel(w, sheet_name="Hypothesis_Tests", index=False)
    tukey.to_excel(w, sheet_name="Tukey_PostHoc_Salary", index=False)
    ci.to_excel(w, sheet_name="Confidence_Intervals", index=False)
    logit_df.to_excel(w, sheet_name="Attrition_Logit", index=False)
    dept_stats.reset_index().to_excel(w, sheet_name="Dept_Summary", index=False)
    tenure_stats.reset_index().to_excel(w, sheet_name="Tenure_Summary", index=False)
    hire_stats.reset_index().to_excel(w, sheet_name="HireYear_Trend", index=False)
    mode_stats.reset_index().to_excel(w, sheet_name="WorkMode_Summary", index=False)
    perf_stats.reset_index().to_excel(w, sheet_name="Performance_Summary", index=False)
    salary_outlier_rows.to_excel(w, sheet_name="Salary_Outliers", index=False)
    df.drop(columns=["attrition_flag"]).to_excel(w, sheet_name="Analyzed_Data", index=False)
    for ws in w.book.worksheets:
        for c in ws[1]:
            c.font = Font(name="Arial", bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F4E78")
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        for col in ws.columns:
            width = max(len(str(c.value)) if c.value is not None else 0 for c in list(col)[:60])
            ws.column_dimensions[get_column_letter(col[0].column)].width = min(max(12, width + 2), 60)
        ws.freeze_panes = "A2"
        for row in ws.iter_rows(min_row=2):
            for c in row:
                c.font = Font(name="Arial", size=10)
                if isinstance(c.value, float): c.number_format = "0.000"
        if ws.title == "Hypothesis_Tests":
            ws.column_dimensions["I"].width = 70
            for row in ws.iter_rows(min_row=2, min_col=9, max_col=9):
                for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
        if ws.title == "Analyzed_Data":
            ws.auto_filter.ref = ws.dimensions

(ROOT / "outputs" / "results.json").write_text(json.dumps(R, indent=2, default=float))
print("DONE. rows:", len(df), "| attrition %:", round(R["attrition_rate"], 1))
print(hyp[["test", "p_value", "effect_size", "decision_at_5%"]].round(4).to_string())
