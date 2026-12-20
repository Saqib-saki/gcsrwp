"""
Chapter 3 -- Exploratory Data Analysis and Data Quality
Computes every number in the chapter's worked examples and draws
its figures. Needs numpy, matplotlib and scikit-learn.

Run:  python ch03_eda.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

FIG = "../../figures/"
plt.rcParams.update({"font.size": 9, "font.family": "serif"})
BLUE, ORANGE, GREEN, GREY = "#1F4E79", "#B3541E", "#2E6B30", "#7F7F7F"

# =====================================================================
# Anscombe's quartet (Anscombe 1973)
# =====================================================================
x123 = np.array([10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5], float)
x4 = np.array([8, 8, 8, 8, 8, 8, 8, 19, 8, 8, 8], float)
Y = {
    "I":   np.array([8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68]),
    "II":  np.array([9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74]),
    "III": np.array([7.46, 6.77, 12.74, 7.11, 7.81, 8.84, 6.08, 5.39, 8.15, 6.42, 5.73]),
    "IV":  np.array([6.58, 5.76, 7.71, 8.84, 8.47, 7.04, 5.25, 12.50, 5.56, 7.91, 6.89]),
}
print("Anscombe's quartet")
fig, axes = plt.subplots(1, 4, figsize=(6.6, 1.9), sharey=True)
for ax, (k, y) in zip(axes, Y.items()):
    x = x4 if k == "IV" else x123
    b1, b0 = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1]
    print(f"  {k:>3}: mean x={x.mean():.2f} var x={x.var(ddof=1):.2f} mean y={y.mean():.2f} "
          f"var y={y.var(ddof=1):.2f} r={r:.3f} line y={b0:.2f}+{b1:.3f}x")
    ax.scatter(x, y, s=10, color=BLUE, zorder=3)
    xx = np.array([3, 20]); ax.plot(xx, b0 + b1 * xx, color=ORANGE, lw=1)
    ax.set_title(k, fontsize=9); ax.set_xticks([5, 10, 15, 20])
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG + "ch03_anscombe.pdf")

# =====================================================================
# Robust summaries of a small income sample (thousand rupees / month)
# =====================================================================
inc = np.array([25, 30, 32, 35, 38, 40, 42, 45, 50, 900], float)
med = np.median(inc)
mad = np.median(np.abs(inc - med))
trim = np.sort(inc)[1:-1].mean()
q1, q3 = np.percentile(inc, [25, 75])          # numpy default (linear) method
iqr = q3 - q1
print("\nIncome sample")
print(f"  mean={inc.mean():.1f} sd={inc.std(ddof=1):.1f} median={med:.1f} "
      f"10%-trimmed mean={trim:.1f} MAD={mad:.1f} scaled MAD={1.4826*mad:.2f}")
print(f"  without 900: mean={inc[:-1].mean():.2f} sd={inc[:-1].std(ddof=1):.2f}")
print(f"  Q1={q1:.2f} Q3={q3:.2f} IQR={iqr:.2f} upper fence={q3+1.5*iqr:.2f}")
print(f"  z-score of 900 = {(900-inc.mean())/inc.std(ddof=1):.2f}, "
      f"robust z = {(900-med)/(1.4826*mad):.1f}")

# =====================================================================
# Skewed income: raw versus log scale (simulated lognormal)
# =====================================================================
rng = np.random.default_rng(2026)
sim_inc = np.exp(rng.normal(np.log(40), 0.7, 5000))
print(f"\nSimulated lognormal incomes: mean={sim_inc.mean():.1f} median={np.median(sim_inc):.1f}")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.0, 2.2))
a1.hist(sim_inc, bins=60, color=BLUE, alpha=0.8)
a1.set_xlabel("Monthly income (thousand Rs)"); a1.set_title("(a) Original scale", fontsize=9)
a1.axvline(sim_inc.mean(), color=ORANGE, lw=1, label="mean")
a1.axvline(np.median(sim_inc), color=GREEN, lw=1, ls="--", label="median")
a1.legend(frameon=False, fontsize=7)
a2.hist(np.log(sim_inc), bins=60, color=BLUE, alpha=0.8)
a2.set_xlabel("log(income)"); a2.set_title("(b) Log scale", fontsize=9)
for a in (a1, a2):
    a.set_yticks([]); a.spines[["top", "right", "left"]].set_visible(False)
fig.tight_layout(); fig.savefig(FIG + "ch03_income.pdf")

# =====================================================================
# Simpson's paradox: UC Berkeley admissions 1973 (Bickel et al. 1975)
# =====================================================================
adm_m = np.array([512, 353, 120, 138, 53, 22]); app_m = adm_m + np.array([313, 207, 205, 279, 138, 351])
adm_f = np.array([89, 17, 202, 131, 94, 24]);   app_f = adm_f + np.array([19, 8, 391, 244, 299, 317])
print("\nBerkeley admissions")
for d, am, pm, af, pf in zip("ABCDEF", adm_m, app_m, adm_f, app_f):
    print(f"  {d}: men {am}/{pm} = {am/pm:.2f}   women {af}/{pf} = {af/pf:.2f}")
print(f"  total: men {adm_m.sum()}/{app_m.sum()} = {adm_m.sum()/app_m.sum():.3f}   "
      f"women {adm_f.sum()}/{app_f.sum()} = {adm_f.sum()/app_f.sum():.3f}")
print(f"  share of women applying to A+B: {(app_f[:2].sum()/app_f.sum()):.3f}, men: {(app_m[:2].sum()/app_m.sum()):.3f}")

# =====================================================================
# PCA and t-SNE of handwritten digits
# =====================================================================
dig = load_digits(); X, lab = dig.data, dig.target
pca = PCA().fit(X)
cum = np.cumsum(pca.explained_variance_ratio_)
print("\nDigits: n=%d, p=%d" % X.shape)
print(f"  variance explained by PC1, PC2 = {pca.explained_variance_ratio_[:2].round(3)}, "
      f"first 2 = {cum[1]:.3f}, first 10 = {cum[9]:.3f}")
print(f"  components needed for 90% = {np.searchsorted(cum, 0.90)+1}, for 95% = {np.searchsorted(cum, 0.95)+1}")
Z_pca = pca.transform(X)[:, :2]
Z_tsne = TSNE(n_components=2, perplexity=30, random_state=2026, init="pca").fit_transform(X)
cmap = plt.get_cmap("tab10")
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 3.0))
for a, Z, t in [(a1, Z_pca, "(a) First two principal components"), (a2, Z_tsne, "(b) t-SNE")]:
    for k in range(10):
        m = lab == k
        a.scatter(Z[m, 0], Z[m, 1], s=3, color=cmap(k), alpha=0.7)
        cx, cy = np.median(Z[m], axis=0)
        a.text(cx, cy, str(k), fontsize=10, weight="bold", ha="center", va="center",
               bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7))
    a.set_title(t, fontsize=9); a.set_xticks([]); a.set_yticks([])
fig.tight_layout(); fig.savefig(FIG + "ch03_digits.pdf")

# =====================================================================
# Missing data: complete cases, mean imputation, regression imputation
# and multiple imputation under MAR
# =====================================================================
rng = np.random.default_rng(7)
n = 2000
edu = rng.integers(0, 17, n).astype(float)               # years of schooling
log_inc = 3.0 + 0.08 * edu + rng.normal(0, 0.5, n)         # log income
p_miss = 1 / (1 + np.exp(-(-3.0 + 0.25 * edu)))            # MAR: depends on edu only
miss = rng.random(n) < p_miss
obs = ~miss
true_mean = log_inc.mean()
true_sd = log_inc.std(ddof=1)
true_r = np.corrcoef(edu, log_inc)[0, 1]
print(f"\nMissing data (MAR): {miss.mean():.3f} of incomes missing")
print(f"  missing rate edu<=5: {miss[edu<=5].mean():.3f}, edu>=12: {miss[edu>=12].mean():.3f}")
res = {}
res["Full data (unknowable)"] = (true_mean, true_sd, true_r)
cc = log_inc[obs]
res["Complete cases"] = (cc.mean(), cc.std(ddof=1), np.corrcoef(edu[obs], cc)[0, 1])
mi_y = log_inc.copy(); mi_y[miss] = cc.mean()
res["Mean imputation"] = (mi_y.mean(), mi_y.std(ddof=1), np.corrcoef(edu, mi_y)[0, 1])
Xo = np.column_stack([np.ones(obs.sum()), edu[obs]])
beta = np.linalg.lstsq(Xo, cc, rcond=None)[0]
ri_y = log_inc.copy(); ri_y[miss] = beta[0] + beta[1] * edu[miss]
res["Regression imputation"] = (ri_y.mean(), ri_y.std(ddof=1), np.corrcoef(edu, ri_y)[0, 1])

# proper multiple imputation (normal linear model, parameters drawn from posterior)
M = 20
XtX_inv = np.linalg.inv(Xo.T @ Xo)
resid = cc - Xo @ beta
dfree = obs.sum() - 2
s2 = resid @ resid / dfree
Q, U, sds, rs = [], [], [], []
for m in range(M):
    sig2 = s2 * dfree / rng.chisquare(dfree)
    b = rng.multivariate_normal(beta, sig2 * XtX_inv)
    y_m = log_inc.copy()
    y_m[miss] = b[0] + b[1] * edu[miss] + rng.normal(0, np.sqrt(sig2), miss.sum())
    Q.append(y_m.mean()); U.append(y_m.var(ddof=1) / n)
    sds.append(y_m.std(ddof=1)); rs.append(np.corrcoef(edu, y_m)[0, 1])
Q, U = np.array(Q), np.array(U)
qbar, W, B = Q.mean(), U.mean(), Q.var(ddof=1)
T = W + (1 + 1 / M) * B
res[f"Multiple imputation (M={M})"] = (qbar, np.mean(sds), np.mean(rs))
for k, (a, b_, c) in res.items():
    print(f"  {k:<28} mean={a:.3f}  sd={b_:.3f}  corr={c:.3f}")
print(f"  Rubin: qbar={qbar:.4f} W={W:.6f} B={B:.6f} T={T:.6f} SE={np.sqrt(T):.4f} "
      f"frac. missing info approx={(1+1/M)*B/T:.3f}")
print(f"  MI 95% CI = ({qbar-1.96*np.sqrt(T):.3f}, {qbar+1.96*np.sqrt(T):.3f}); "
      f"complete-case 95% CI = ({cc.mean()-1.96*cc.std(ddof=1)/np.sqrt(len(cc)):.3f}, "
      f"{cc.mean()+1.96*cc.std(ddof=1)/np.sqrt(len(cc)):.3f})")

fig, axes = plt.subplots(1, 3, figsize=(6.6, 2.2), sharey=True)
jit = rng.uniform(-0.25, 0.25, n)
for a, yy, t in [(axes[0], mi_y, "(a) Mean imputation"), (axes[1], ri_y, "(b) Regression imputation"),
                 (axes[2], y_m, "(c) One multiple imputation")]:
    a.scatter(edu[obs] + jit[obs], log_inc[obs], s=2, color=GREY, alpha=0.4)
    a.scatter(edu[miss] + jit[miss], yy[miss], s=3, color=ORANGE, alpha=0.8)
    a.set_title(t, fontsize=9); a.set_xlabel("Years of schooling")
    a.spines[["top", "right"]].set_visible(False)
axes[0].set_ylabel("log income")
fig.tight_layout(); fig.savefig(FIG + "ch03_impute.pdf")

# =====================================================================
# Data leakage: feature selection before cross-validation
# (the "wrong way" example of Hastie, Tibshirani and Friedman, 2009, 7.10.2)
# =====================================================================
def nearest_centroid_cv(X, y, k_select, select_inside, folds=5, seed=0):
    r = np.random.default_rng(seed)
    idx = r.permutation(len(y)); parts = np.array_split(idx, folds); errs = []
    def top_features(Xa, ya):
        Xc = Xa - Xa.mean(0); yc = ya - ya.mean()
        score = np.abs(Xc.T @ yc) / (np.sqrt((Xc ** 2).sum(0)) * np.sqrt((yc ** 2).sum()))
        return np.argsort(score)[-k_select:]
    if not select_inside:
        feats = top_features(X, y)              # WRONG: uses all labels
    for te in parts:
        tr = np.setdiff1d(idx, te)
        if select_inside:
            feats = top_features(X[tr], y[tr])  # RIGHT: training fold only
        c0 = X[tr][y[tr] == 0][:, feats].mean(0); c1 = X[tr][y[tr] == 1][:, feats].mean(0)
        d0 = ((X[te][:, feats] - c0) ** 2).sum(1); d1 = ((X[te][:, feats] - c1) ** 2).sum(1)
        errs.append(np.mean((d1 < d0).astype(int) != y[te]))
    return np.mean(errs)

rng = np.random.default_rng(11)
wrong, right = [], []
for rep in range(50):
    Xn = rng.normal(size=(50, 5000)); yn = rng.permutation(np.repeat([0, 1], 25))
    wrong.append(nearest_centroid_cv(Xn, yn, 100, False, seed=rep))
    right.append(nearest_centroid_cv(Xn, yn, 100, True, seed=rep))
print(f"\nLeakage (50 replications, pure-noise features): "
      f"wrong-way CV error = {np.mean(wrong):.3f}, right-way CV error = {np.mean(right):.3f}")

# =====================================================================
# Survey weights
# =====================================================================
N = np.array([370_000, 630_000]); nh = np.array([500, 500]); ybar = np.array([60.0, 35.0])
w = N / nh
print("\nSurvey weights")
print(f"  weights = {w}, unweighted mean = {ybar.mean():.2f}, "
      f"weighted mean = {(w*nh*ybar).sum()/(w*nh).sum():.2f}")
wi = np.repeat(w, nh)
print(f"  Kish deff from weighting = {1 + wi.var()/wi.mean()**2:.4f}, "
      f"effective n = {wi.sum()**2/(wi**2).sum():.1f}")
print("\nFigures written to", FIG)
