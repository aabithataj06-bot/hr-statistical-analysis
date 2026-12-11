const fs = require('fs');
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, HeadingLevel, AlignmentType,
  WidthType, BorderStyle, ShadingType, LevelFormat, PageBreak, Footer, PageNumber } = require('docx');
const sizeOf = (p) => { const b = fs.readFileSync(p); return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) }; };
const R = JSON.parse(fs.readFileSync('outputs/results.json'));
const F = (n) => `outputs/figures/${n}`;
const FONT = 'Arial';
const P = (t, o = {}) => new Paragraph({ spacing: { after: 120, line: 300 }, ...o.p, children: Array.isArray(t) ? t : [new TextRun({ text: t, font: FONT, size: 22, ...o.r })] });
const B = (t) => new TextRun({ text: t, bold: true, font: FONT, size: 22 });
const T = (t) => new TextRun({ text: t, font: FONT, size: 22 });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const bullet = (parts) => new Paragraph({ numbering: { reference: 'b', level: 0 }, spacing: { after: 60, line: 288 }, children: typeof parts === 'string' ? [T(parts)] : parts });
const img = (name, caption, wIn = 6.2) => {
  const s = sizeOf(F(name)); const w = Math.round(wIn * 96), h = Math.round(w * s.h / s.w);
  return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: true,
      children: [new ImageRun({ type: 'png', data: fs.readFileSync(F(name)), transformation: { width: w, height: h }, altText: { title: caption, description: caption, name } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: caption, italics: true, font: FONT, size: 18, color: '555555' })] })];
};
const border = { style: BorderStyle.SINGLE, size: 4, color: 'BFBFBF' };
const borders = { top: border, bottom: border, left: border, right: border };
function table(head, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const cell = (t, w, hd) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders,
    shading: hd ? { fill: '1F4E78', type: ShadingType.CLEAR, color: 'auto' } : undefined,
    margins: { top: 60, bottom: 60, left: 90, right: 90 },
    children: [new Paragraph({ children: [new TextRun({ text: String(t), font: FONT, size: 18, bold: hd, color: hd ? 'FFFFFF' : '000000' })] })] });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, widths[i], true)) }),
      ...rows.map(r => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false)) }))] });
}
const fmtP = (p) => p < 0.001 ? '< 0.001' : p.toFixed(3);
const d = R.desc;
const descRows = Object.entries(d).map(([k, v]) => [k, v.mean.toFixed(1), v.median.toFixed(1), v.std.toFixed(1), v.min.toFixed(1), v.max.toFixed(1), v.skewness.toFixed(2)]);
const testRows = R.tests.map(t => [t.test.replace(/^T\d+ /, ''), t.method, t.stat.toFixed(2), fmtP(t.p), `${t.effect_type} ${t.effect.toFixed(2)}`, t.decision === 'Reject H0' ? 'Significant' : 'Not significant']);
const deptRows = Object.entries(R.dept_attr).map(([k, v]) => [k, v.toFixed(1) + '%', 'Rs ' + Math.round(R.dept_salary[k]).toLocaleString('en-IN')]);
const tenRows = Object.entries(R.tenure_attr).map(([k, v]) => [k, v.toFixed(1) + '%']);
const logitRows = Object.entries(R.logit).sort((a, b) => Math.abs(Math.log(b[1])) - Math.abs(Math.log(a[1]))).map(([k, v]) => [k, v.toFixed(2), v > 1 ? 'Raises leaving risk' : 'Lowers leaving risk']);
const c = R.corr;
const rr = (k) => c[k].r.toFixed(2);

const children = [
  new Paragraph({ spacing: { before: 2400, after: 200 }, alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Week 2 Task', font: FONT, size: 28, color: '1F4E78' })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: [new TextRun({ text: 'Statistical Analysis & Trend Identification', bold: true, font: FONT, size: 52, color: '1F4E78' })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 600 }, children: [new TextRun({ text: 'HR Analytics - Descriptive & Inferential Analysis', font: FONT, size: 28, color: '595959' })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'December 2026', font: FONT, size: 22 })] }),
  new Paragraph({ children: [new PageBreak()] }),

  H1('1. Objective & Scope'),
  P('This report applies descriptive and inferential statistics to the cleaned HR dataset prepared in Week 1. The goal is to identify patterns, trends and anomalies, test hypotheses about what drives performance, pay and attrition, and convert the results into actionable HR recommendations.'),
  P([B('Questions answered: '), T('(1) What does a typical employee look like and how variable is the workforce? (2) Which HR metrics are related? (3) Do leavers differ from stayers? (4) Do departments, genders or work modes differ in pay, performance or satisfaction? (5) Where are the attrition hot-spots?')]),

  H1('2. Dataset'),
  P(`The analysis uses ${R.n_rows.toLocaleString()} employee records with ${R.n_cols} original variables: demographics (age, gender, education), job attributes (department, work mode, tenure, experience, hire date), compensation (monthly salary in Rs), work patterns (overtime, training hours, absenteeism), and outcomes (satisfaction score 1-10, performance rating 1-5, promotions in the last five years, attrition Yes/No). The data contains no missing values or duplicate IDs. The overall attrition rate is ${R.attrition_rate.toFixed(1)}%.`),
  P([B('Derived fields: '), T('tenure band (<1, 1-3, 3-5, 5-10, 10+ years), overtime group (high if above 20 hours/month), attrition flag (0/1) and hire year.')]),

  H1('3. Methodology & Rationale'),
  bullet([B('Descriptive statistics '), T('(mean, median, mode, standard deviation, IQR, coefficient of variation, skewness, kurtosis) to summarise centre, spread and shape.')]),
  bullet([B('Shapiro-Wilk test '), T('to check normality and decide between parametric and non-parametric methods.')]),
  bullet([B('IQR (1.5 x IQR) and z-score (|z| > 3) rules '), T('to flag anomalies. Outliers were flagged, not removed.')]),
  bullet([B('Pearson and Spearman correlation: '), T('linear and rank-based relationships; Spearman because ratings are ordinal.')]),
  bullet([B('Welch t-test / Mann-Whitney U '), T('for two-group comparisons; '), B('one-way ANOVA / Kruskal-Wallis + Tukey HSD '), T('for three or more groups; '), B('Chi-square '), T('for categorical association.')]),
  bullet([B('Effect sizes '), T('(Cohen\'s d, eta squared, Cramer\'s V) are reported with every p-value, because with n = 1,000 even trivial differences can be statistically significant.')]),
  bullet([B('Logistic regression '), T('on standardised features to rank attrition drivers by odds ratio.')]),
  P('The significance level is alpha = 0.05 throughout.'),

  H1('4. Descriptive Statistics'),
  table(['Variable', 'Mean', 'Median', 'Std', 'Min', 'Max', 'Skew'], descRows, [2400, 1100, 1100, 1100, 1100, 1200, 1026]),
  P('', { p: { spacing: { after: 80 } } }),
  P([B('Interpretation. '), T(`The average employee is about ${d.age.mean.toFixed(0)} years old with ${d.years_at_company.mean.toFixed(1)} years at the company. Salary (skew ${d.monthly_salary.skewness.toFixed(2)}), overtime (${d.overtime_hours.skewness.toFixed(2)}) and absenteeism (${d.absenteeism_days.skewness.toFixed(2)}) are right-skewed: the mean sits above the median, so the median (salary Rs ${Math.round(d.monthly_salary.median).toLocaleString('en-IN')}) is the better "typical" figure. Satisfaction (mean ${d.satisfaction_score.mean.toFixed(1)}/10) and performance (mean ${d.performance_rating.mean.toFixed(1)}/5) are slightly left-skewed, i.e. most employees rate themselves and are rated favourably. Shapiro-Wilk rejects normality for the skewed variables, which is why non-parametric tests were used as a cross-check.`)]),
  ...img('01_histograms.png', 'Figure 1: Distributions with mean (red dashed) and median (black dotted)'),
  ...img('03_categorical_overview.png', 'Figure 2: Performance ratings, headcount by department and attrition split'),

  H1('5. Outliers & Anomalies'),
  P(`The IQR rule flags ${R.outliers.monthly_salary.iqr_outliers} salary outliers (${R.outliers.monthly_salary['zscore>3_outliers']} with |z| > 3), ${R.outliers.overtime_hours.iqr_outliers} overtime outliers, and ${R.outliers.absenteeism_days.iqr_outliers} absenteeism outliers. Salary outliers are senior or specialist staff paid well above their peer group and should be reviewed for pay-equity rather than deleted. Extreme overtime (up to 60 hours/month) and absenteeism of 28-30 days are genuine anomalies worth a manager conversation.`),
  ...img('02_boxplots_department.png', 'Figure 3: Salary and satisfaction by department (box plots show spread and outliers)'),
  P('Engineering has the highest median salary and Customer Support the lowest. Satisfaction is broadly similar across departments (about 6.5 to 7.1), with Operations the lowest.'),

  H1('6. Correlation Analysis'),
  ...img('04_correlation_heatmap.png', 'Figure 4: Pearson correlation matrix', 5.4),
  ...img('05_scatter_relationships.png', 'Figure 5: Key relationships with regression lines', 6.0),
  bullet([B('Experience and salary: '), T(`r = ${rr('total_experience~monthly_salary')} (strong). Experience is the main pay driver.`)]),
  bullet([B('Overtime and satisfaction: '), T(`r = ${rr('overtime_hours~satisfaction_score')} (moderate, negative). More overtime goes with lower satisfaction.`)]),
  bullet([B('Training hours and performance: '), T(`r = ${rr('training_hours~performance_rating')}; simple regression gives rating = ${R.linreg.intercept.toFixed(2)} + ${R.linreg.slope.toFixed(4)} x training hours (R-squared ${R.linreg.r2.toFixed(2)}), about +${(R.linreg.slope * 10).toFixed(2)} rating points per 10 training hours.`)]),
  bullet([B('Satisfaction and performance: '), T(`r = ${rr('satisfaction_score~performance_rating')} (weak-moderate).`)]),
  bullet([B('Overtime and absenteeism: '), T(`r = ${rr('overtime_hours~absenteeism_days')}.`)]),
  P('All of these correlations are statistically significant (p < 0.001), but the overtime-absenteeism and performance-promotion links are weak (r about 0.1). Correlation does not prove causation: for example, motivated employees may both train more and perform better.'),

  H1('7. Hypothesis Testing'),
  table(['Test', 'Method', 'Statistic', 'p-value', 'Effect size', 'Result'], testRows, [2700, 1500, 950, 950, 1900, 1426]),
  P('', { p: { spacing: { after: 80 } } }),
  P([B('Attrition (T1-T3, T9). '), T('Leavers have significantly lower satisfaction (large effect), lower salary and more overtime (both medium effects). Mann-Whitney tests agree, confirming results are not driven by skewness. Employees working more than 20 overtime hours leave at about three times the rate of others.')]),
  P([B('Gender pay (T4). '), T('No significant raw difference in mean salary between male and female employees (negligible effect). This is an unadjusted comparison; a fair pay audit should control for role, experience and education.')]),
  P([B('Departments (T5, T6, T8). '), T('Performance ratings do not differ significantly across departments, but salary does (department explains about 23% of salary variance; Tukey HSD shows Engineering is paid significantly more than most other departments and Customer Support significantly less). Attrition differences between departments are suggestive but not significant at 5%.')]),
  P([B('Work mode (T7). '), T('Satisfaction differs significantly by work mode: Remote and Hybrid employees are more satisfied than Onsite, though the effect size is small.')]),
  P([B('Performance and promotions (T10). '), T('Higher-rated employees are promoted more often, but the relationship is weak, suggesting promotions also depend on factors other than ratings.')]),
  ...img('08_attrition_drivers.png', 'Figure 6: Satisfaction and overtime for employees who stayed vs left', 6.0),

  H1('8. Trend Identification'),
  ...img('06_attrition_trends.png', 'Figure 7: Attrition by department and by tenure band'),
  table(['Department', 'Attrition', 'Avg monthly salary'], deptRows, [3400, 2600, 3000]),
  P('', { p: { spacing: { after: 80 } } }),
  table(['Tenure band', 'Attrition'], tenRows, [3400, 2600]),
  P('', { p: { spacing: { after: 80 } } }),
  P([B('Trend 1 - early-tenure risk: '), T(`attrition falls steadily with tenure, from ${R.tenure_attr['<1 yr'].toFixed(1)}% in the first year to ${R.tenure_attr['10+ yrs'].toFixed(1)}% after ten years.`)]),
  P([B('Trend 2 - hot-spots: '), T('Operations and Customer Support have the highest attrition, both departments with heavier overtime or lower pay.')]),
  P([B('Trend 3 - hiring pattern: '), T('hiring peaked around 2021-2022 and has slowed since. Note that this counts current employees, so older cohorts are understated by survivorship effects.')]),
  ...img('07_hiring_cohort_trends.png', 'Figure 8: Employees by hire year and average salary by cohort'),

  H1('9. Attrition Drivers (Logistic Regression)'),
  table(['Feature (standardised)', 'Odds ratio per +1 SD', 'Effect'], logitRows, [3600, 2600, 2800]),
  P('', { p: { spacing: { after: 80 } } }),
  P('Salary and satisfaction have the strongest protective effect (odds ratios around 0.5: each +1 SD roughly halves the odds of leaving), while overtime is the strongest risk factor (odds up about 45% per +1 SD). Performance, training and promotions have little independent effect on leaving once the other factors are accounted for.'),
  ...img('09_attrition_logit.png', 'Figure 9: Standardised logistic regression coefficients', 5.2),

  H1('10. Key Insights & Recommendations'),
  bullet([B('Reduce overtime. '), T('Overtime above 20 hours/month triples attrition and lowers satisfaction. Review workload and staffing in Operations and Engineering.')]),
  bullet([B('Fix the first year. '), T('About four in ten new joiners leave within a year. Strengthen onboarding, mentoring and 90-day check-ins.')]),
  bullet([B('Monitor satisfaction. '), T('Satisfaction is the single strongest signal of attrition. Run pulse surveys and stay interviews for employees scoring below about 5.5.')]),
  bullet([B('Invest in training. '), T('Training hours show a clear positive association with performance and are a low-cost lever.')]),
  bullet([B('Review pay bands. '), T('Customer Support has the lowest pay and high attrition; low salary is a significant attrition factor.')]),
  bullet([B('Promote flexibility. '), T('Hybrid and remote staff report higher satisfaction than onsite staff.')]),
  bullet([B('Audit pay equity properly. '), T('Follow up the raw gender comparison with a regression adjusted for role and experience, and review salary outliers.')]),

  H1('11. Limitations'),
  bullet('Findings are associations, not proof of causation.'),
  bullet('The dataset is the cleaned simulated Week 1 dataset; real-world effects and magnitudes may differ.'),
  bullet('The gender pay test is unadjusted; the hire-year trend is affected by survivorship.'),
  bullet('Multiple hypothesis tests were run without p-value correction; borderline results should be treated cautiously.'),

  H1('12. Reproducibility'),
  P('All steps are scripted. Install requirements and run:'),
  P('pip install -r requirements.txt', { r: { font: 'Consolas' }, p: { indent: { left: 360 } } }),
  P('python src/analysis.py   (regenerates all figures, results.json and the Excel file)', { r: { font: 'Consolas' }, p: { indent: { left: 360 } } }),
  P('jupyter notebook notebooks/week2_statistical_analysis.ipynb   (step-by-step version)', { r: { font: 'Consolas' }, p: { indent: { left: 360 } } }),
  P('The random seed for the fallback dataset generator is fixed (42), so results are repeatable. The Excel file hr_analysis_results.xlsx contains every statistical output table plus the analysed dataset.'),
];

const doc = new Document({
  creator: '', title: 'Week 2 - Statistical Analysis & Trend Identification',
  styles: { default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: '1F4E78' }, paragraph: { spacing: { before: 360, after: 140 }, keepNext: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 26, bold: true, color: '2E75B6' }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 1 } } ] },
  numbering: { config: [{ reference: 'b', levels: [{ level: 0, format: LevelFormat.BULLET, text: '\u2022', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1300, left: 1440, right: 1440 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: 'Week 2 - HR Statistical Analysis | Page ', font: FONT, size: 16, color: '777777' }), new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 16, color: '777777' })] })] }) },
    children }]
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync('report/Week2_Statistical_Analysis_Report.docx', b); console.log('ok'); });
