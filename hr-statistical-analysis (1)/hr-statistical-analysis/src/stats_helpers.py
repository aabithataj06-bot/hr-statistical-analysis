"""Small reusable statistics helpers (effect sizes, outlier detection, formatting)."""
import numpy as np
import pandas as pd
from scipy import stats


def cohens_d(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2))
    return (a.mean() - b.mean()) / sp


def cramers_v(table):
    chi2 = stats.chi2_contingency(table, correction=False)[0]
    n = table.values.sum()
    r, k = table.shape
    return np.sqrt(chi2 / (n * (min(r, k) - 1)))


def eta_squared(groups):
    allv = np.concatenate(groups)
    gm = allv.mean()
    ssb = sum(len(g) * (np.mean(g) - gm) ** 2 for g in groups)
    sst = ((allv - gm) ** 2).sum()
    return ssb / sst


def iqr_outliers(s):
    q1, q3 = s.quantile([0.25, 0.75])
    iqr = q3 - q1
    lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
    return (s < lo) | (s > hi), lo, hi


def verdict(p, alpha=0.05):
    return "Significant" if p < alpha else "Not significant"


def effect_label(d):
    d = abs(d)
    return "negligible" if d < 0.2 else "small" if d < 0.5 else "medium" if d < 0.8 else "large"


def describe_full(df, cols):
    rows = []
    for c in cols:
        s = df[c].dropna()
        mode = s.mode().iloc[0] if not s.mode().empty else np.nan
        rows.append({
            "variable": c, "count": len(s), "mean": s.mean(), "median": s.median(), "mode": mode,
            "std": s.std(), "variance": s.var(), "min": s.min(), "q1": s.quantile(.25),
            "q3": s.quantile(.75), "max": s.max(), "range": s.max() - s.min(),
            "iqr": s.quantile(.75) - s.quantile(.25), "cv_%": s.std() / s.mean() * 100,
            "skewness": stats.skew(s), "kurtosis": stats.kurtosis(s),
        })
    return pd.DataFrame(rows).round(3)


def standardize(X):
    X = np.asarray(X, float)
    return (X - X.mean(axis=0)) / X.std(axis=0)


def logistic_irls(X, y, max_iter=50, tol=1e-8):
    """Unregularised logistic regression (Newton-Raphson / IRLS) using only numpy.
    Returns (intercept, coefficients). Pass standardised X so coefficients are comparable."""
    X = np.asarray(X, float); y = np.asarray(y, float)
    A = np.column_stack([np.ones(len(X)), X])
    beta = np.zeros(A.shape[1])
    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-A @ beta))
        W = p * (1 - p)
        step = np.linalg.solve(A.T @ (A * W[:, None]) + 1e-10 * np.eye(A.shape[1]), A.T @ (y - p))
        beta += step
        if np.abs(step).max() < tol:
            break
    return beta[0], beta[1:]
