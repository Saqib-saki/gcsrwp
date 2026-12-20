"""
Chapter 2 -- Probability as the Language of Uncertainty
Computes every number in the chapter's worked examples and draws
Figures 2.2 (law of large numbers) and 2.3 (central limit theorem).

Run:  python ch02_probability.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from math import comb, log, log2, sqrt, exp

rng = np.random.default_rng(2026)

# ---- Example 2.2: joint distribution of education and employment ----
#            Primary-or-less  Secondary  Tertiary
P = np.array([[0.30, 0.33, 0.27],     # Employed
              [0.02, 0.04, 0.04]])    # Unemployed
print("Example 2.2")
print("  P(employment) =", P.sum(axis=1).round(2))
print("  P(education)  =", P.sum(axis=0).round(2))
print("  P(Unemployed | education) =", (P[1] / P.sum(axis=0)).round(4))
print("  P(Primary | Unemployed)    =", (P[1] / P[1].sum()).round(2))

# ---- Example 2.3: expectation and variance of a discrete variable ----
x = np.array([0, 1, 2, 3]); px = np.array([0.1, 0.3, 0.4, 0.2])
EX = (x * px).sum(); VX = ((x - EX) ** 2 * px).sum()
print(f"\nExample 2.3: E(X) = {EX:.2f}, Var(X) = {VX:.2f}, SD = {sqrt(VX):.4f}")

# ---- Example 2.4: diagnostic test and the base rate ----
prev, sens, spec = 0.01, 0.95, 0.90
p_pos = sens * prev + (1 - spec) * (1 - prev)
print(f"\nExample 2.4: P(+) = {p_pos:.4f}, P(D|+) = {sens*prev/p_pos:.4f}")
for prev2 in [0.01, 0.10, 0.30]:
    pp = sens * prev2 + (1 - spec) * (1 - prev2)
    print(f"  prevalence {prev2:.2f}: P(D|+) = {sens*prev2/pp:.4f}")
# second positive test, independent given disease status
prior2 = sens * prev / p_pos
pp2 = sens * prior2 + (1 - spec) * (1 - prior2)
print(f"  after a second positive test: P(D|++) = {sens*prior2/pp2:.4f}")

# ---- Example 2.5: naive Bayes spam filter ----
p_spam = 0.4
lik_spam = 0.50 * 0.05     # P(free|spam) P(meeting|spam)
lik_ham = 0.05 * 0.30      # P(free|ham)  P(meeting|ham)
odds = p_spam / (1 - p_spam) * lik_spam / lik_ham
print(f"\nExample 2.5: posterior odds = {odds:.4f}, P(spam|words) = {odds/(1+odds):.4f}")
odds_free = p_spam / (1 - p_spam) * 0.50 / 0.05
print(f"  'free' only: odds = {odds_free:.4f}, P(spam) = {odds_free/(1+odds_free):.4f}")

# ---- Example 2.6: binomial model for test-set accuracy ----
n, p = 20, 0.85
print("\nExample 2.6")
print(f"  P(all 20 correct) = {p**20:.4f}")
print(f"  P(at least 18 correct) = {sum(comb(n,k)*p**k*(1-p)**(n-k) for k in range(18,21)):.4f}")
print(f"  E = {n*p:.1f}, SD = {sqrt(n*p*(1-p)):.4f}")

# ---- Example 2.7: standard error of accuracy and Hoeffding sample size ----
acc, m = 0.85, 1000
se = sqrt(acc * (1 - acc) / m)
print(f"\nExample 2.7: SE = {se:.4f}, 95% CI = ({acc-1.96*se:.3f}, {acc+1.96*se:.3f})")
eps, delta = 0.02, 0.05
print(f"  Hoeffding n >= {log(2/delta)/(2*eps**2):.1f}")
print(f"  Normal-approx n (p=0.5) >= {(1.96**2*0.25)/eps**2:.1f}")

# ---- Example 2.8: entropy, cross-entropy, KL divergence (bits) ----
p_true = np.array([0.5, 0.25, 0.25]); q = np.array([0.4, 0.4, 0.2])
H = -(p_true * np.log2(p_true)).sum()
CE = -(p_true * np.log2(q)).sum()
KL = (p_true * np.log2(p_true / q)).sum()
KLqp = (q * np.log2(q / p_true)).sum()
print(f"\nExample 2.8: H(p) = {H:.4f}, CE(p,q) = {CE:.4f}, KL(p||q) = {KL:.4f}, KL(q||p) = {KLqp:.4f}")
print(f"  perplexity of p = {2**H:.4f}, of q under p = {2**CE:.4f}")
for probs in [(0.84, 0.11, 0.04)]:
    z = np.array([4, 2, 1.]); s = np.exp(z) / np.exp(z).sum()
    print("  softmax(4,2,1) =", s.round(4), " entropy (bits) =", round(-(s*np.log2(s)).sum(), 4))

# ---- Monte Carlo example: P(sum of two dice >= 10) ----
rolls = rng.integers(1, 7, size=(100_000, 2)).sum(axis=1)
print(f"\nMonte Carlo: P(sum>=10) approx {np.mean(rolls >= 10):.4f}  (exact {6/36:.4f})")

# ---- Figure 2.2: law of large numbers ----
plt.rcParams.update({"font.size": 10, "font.family": "serif"})
fig, ax = plt.subplots(figsize=(5.6, 3.0))
N = 5000
for k, c in zip(range(4), ["#1F4E79", "#B3541E", "#2E6B30", "#7A5195"]):
    flips = rng.random(N) < 0.85
    ax.plot(np.arange(1, N + 1), np.cumsum(flips) / np.arange(1, N + 1), lw=0.9, color=c)
ax.axhline(0.85, color="black", ls="--", lw=0.8)
ax.set_xscale("log"); ax.set_ylim(0.6, 1.0)
ax.set_xlabel("Number of test items $n$ (log scale)")
ax.set_ylabel("Running accuracy $\\hat p_n$")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("../../figures/ch02_lln.pdf")

# ---- Figure 2.3: central limit theorem for exponential data ----
fig, axes = plt.subplots(1, 3, figsize=(6.4, 2.3), sharey=False)
for ax, nn in zip(axes, [1, 5, 30]):
    means = rng.exponential(1.0, size=(20000, nn)).mean(axis=1)
    z = (means - 1.0) / (1.0 / np.sqrt(nn))
    ax.hist(z, bins=60, range=(-4, 6), density=True, color="#1F4E79", alpha=0.75)
    g = np.linspace(-4, 6, 200)
    ax.plot(g, np.exp(-g ** 2 / 2) / np.sqrt(2 * np.pi), color="#B3541E", lw=1.2)
    ax.set_title(f"$n = {nn}$", fontsize=9)
    ax.set_yticks([]); ax.spines[["top", "right", "left"]].set_visible(False)
axes[1].set_xlabel("Standardised sample mean")
fig.tight_layout(); fig.savefig("../../figures/ch02_clt.pdf")
print("\nFigures written to figures/ch02_lln.pdf and figures/ch02_clt.pdf")
