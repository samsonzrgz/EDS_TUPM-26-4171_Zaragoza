"""Stage 5: statistics with NumPy. Variance/std use cfg['ddof'] (1 = sample)."""
import numpy as np
import pandas as pd
from .pipeline import InsufficientDataError, numeric_columns


def _f(x):
    return None if x is None or (isinstance(x, float) and not np.isfinite(x)) else float(x)


def skewness(x):
    """Fisher-Pearson moment coefficient g1 = m3 / m2^1.5 (population moments)."""
    x = np.asarray(x, float)
    m2 = np.mean((x - x.mean()) ** 2)
    return None if m2 == 0 else float(np.mean((x - x.mean()) ** 3) / m2 ** 1.5)


def describe(x, ddof):
    x = np.asarray(x, float)
    if len(x) <= ddof:
        raise InsufficientDataError("Not enough observations for the chosen ddof.")
    q1, q3 = np.percentile(x, [25, 75])
    return {"count": int(len(x)), "mean": _f(np.mean(x)), "median": _f(np.median(x)),
            "std": _f(np.std(x, ddof=ddof)), "variance": _f(np.var(x, ddof=ddof)),
            "min": _f(x.min()), "max": _f(x.max()), "range": _f(np.ptp(x)),
            "q1": _f(q1), "q3": _f(q3), "iqr": _f(q3 - q1), "skewness": _f(skewness(x))}


def iqr_outliers(x, k):
    x = np.asarray(x, float)
    q1, q3 = np.percentile(x, [25, 75]); iqr = q3 - q1
    lo, hi = q1 - k * iqr, q3 + k * iqr
    mask = (x < lo) | (x > hi)
    return {"lower_fence": _f(lo), "upper_fence": _f(hi), "flagged": int(mask.sum()),
            "flagged_pct": _f(100 * mask.mean())}, mask


def pearson(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if np.std(x) == 0 or np.std(y) == 0:
        return None  # constant variable: coefficient undefined
    return _f(np.corrcoef(x, y)[0, 1])


def spearman(x, y):
    return pearson(pd.Series(x).rank().to_numpy(), pd.Series(y).rank().to_numpy())


def analyze(df, cfg):
    ddof, k = cfg["ddof"], cfg["outlier_k"]
    m = cfg["metal"]; inds = list(cfg["indicators"])
    cols = numeric_columns(cfg)
    res = {"n": int(len(df)), "ddof": ddof, "descriptive": {}, "outliers": {}, "correlation": [], "corr_matrix": {}}
    flag_cols = {}
    for c in cols:
        res["descriptive"][c] = describe(df[c], ddof)
        res["outliers"][c], mask = iqr_outliers(df[c], k)
        flag_cols[c] = mask
    res["correlation"] = [{"x": i, "y": m, "n": int(len(df)),
                           "pearson": pearson(df[i], df[m]), "spearman": spearman(df[i], df[m])} for i in inds]
    cm = df[cols].corr(method="pearson")
    res["corr_matrix"] = {"labels": cols, "values": [[_f(v) for v in row] for row in cm.to_numpy()]}

    groups = cfg.get("group_values")
    counts = df[cfg["group_col"]].value_counts()
    if not groups:  # all groups that have enough rows (max 6)
        groups = [g for g in counts.index if counts[g] >= cfg["min_group_rows"]][:6]
    if len(groups) < 2 or any(g not in counts.index for g in groups):
        raise InsufficientDataError("Two valid comparison groups are required; found "
                                    f"{list(counts.index)} in the filtered data.")
    gres = {}
    for g in groups:
        sub = df.loc[df[cfg["group_col"]] == g]
        if len(sub) < cfg["min_group_rows"]:
            raise InsufficientDataError(f"Group '{g}' has only {len(sub)} rows.")
        gres[str(g)] = {c: describe(sub[c], ddof) for c in cols}
    ordered = sorted(groups, key=lambda g: -counts[g])  # the two LARGEST groups are contrasted
    a, b = [df.loc[df[cfg["group_col"]] == g, m].to_numpy(float) for g in ordered[:2]]
    na, nb = len(a), len(b)
    sp = np.sqrt(((na - 1) * a.var(ddof=1) + (nb - 1) * b.var(ddof=1)) / (na + nb - 2)) if na + nb > 2 else 0
    res["groups"] = {"labels": [str(g) for g in groups], "contrast": [str(g) for g in ordered[:2]], "stats": gres,
                     "mean_difference": _f(a.mean() - b.mean()),
                     "cohens_d": _f((a.mean() - b.mean()) / sp) if sp else None}
    res["_flags"] = flag_cols
    return res


def interpret(res, cfg):
    """Plain-language findings generated FROM the computed numbers (nothing hard-coded)."""
    m, ml, mu = cfg["metal"], cfg["metal_label"], cfg["metal_unit"]
    d = res["descriptive"][m]; o = res["outliers"][m]
    out = {}
    skew = d["skewness"]
    shape = ("right-skewed (a tail of high values)" if skew and skew > 0.5 else
             "left-skewed" if skew and skew < -0.5 else "roughly symmetric")
    gap = d["mean"] - d["median"]
    out["descriptive"] = (f"{ml} has mean {d['mean']:.2f} {mu} and median {d['median']:.2f} {mu} "
                          f"(n = {d['count']}). The mean is {'above' if gap > 0 else 'below'} the median "
                          f"by {abs(gap):.2f} {mu}; the distribution is {shape} (skewness {skew:.2f}). "
                          f"Standard deviation is {d['std']:.2f} {mu} ({'sample' if res['ddof']==1 else 'population'}).")
    out["outliers"] = (f"The IQR rule (k = {cfg['outlier_k']}) flags {o['flagged']} of {d['count']} "
                       f"{ml} observations ({o['flagged_pct']:.1f}%) outside [{o['lower_fence']:.2f}, "
                       f"{o['upper_fence']:.2f}] {mu}. Flags are statistical only; they may reflect real "
                       "contamination events, measurement problems, or valid variation.")
    best = None
    for c in res["correlation"]:
        if c["pearson"] is not None and (best is None or abs(c["pearson"]) > abs(best["pearson"])):
            best = c
    if best:
        r = best["pearson"]; s = abs(r)
        strength = "strong" if s >= .7 else "moderate" if s >= .4 else "weak"
        out["correlation"] = (f"The strongest linear association with {ml} is {best['x']} "
                              f"(Pearson r = {r:.2f}, Spearman rho = {best['spearman']:.2f}, n = {best['n']}): "
                              f"a {strength}, {'positive' if r > 0 else 'negative'} relationship. "
                              "This is association, not causation, and it describes this sample only.")
    else:
        out["correlation"] = "No Pearson coefficient is defined because the variables are constant."
    g = res["groups"]; a, b = g["contrast"]
    allg = "; ".join(f"{k} = {g['stats'][k][m]['mean']:.2f} {mu} (n = {g['stats'][k][m]['count']})" for k in g["labels"])
    out["groups"] = (f"Mean {ml} by {cfg['group_col']}: {allg}. Contrast of the two largest groups ({a} minus {b}): "
                     f"{g['mean_difference']:.2f} {mu}"
                     + (f", Cohen's d = {g['cohens_d']:.2f}." if g["cohens_d"] is not None else "."))
    return out
