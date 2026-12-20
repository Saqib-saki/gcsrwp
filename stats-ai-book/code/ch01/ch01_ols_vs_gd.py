"""
Chapter 1 -- Statistics for the Age of AI
One line, two cultures: fitting a straight line by
  (a) the closed-form least-squares formulas (classical statistics), and
  (b) gradient descent on the mean squared error (machine learning).
Also produces Figures 1.2 and 1.3 of the book.

Run:  python ch01_ols_vs_gd.py
"""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ---- The five-point data set of Example 1.1 ----
x = np.array([1, 2, 3, 4, 5], dtype=float)
y = np.array([2, 4, 5, 4, 5], dtype=float)
n = len(x)

# ---- (a) Classical: closed-form OLS ----
Sxy = np.sum((x - x.mean()) * (y - y.mean()))
Sxx = np.sum((x - x.mean()) ** 2)
b1 = Sxy / Sxx
b0 = y.mean() - b1 * x.mean()
yhat = b0 + b1 * x
SSE = np.sum((y - yhat) ** 2)
SST = np.sum((y - y.mean()) ** 2)
print(f"OLS:  b0 = {b0:.4f}, b1 = {b1:.4f}, SSE = {SSE:.4f}, R^2 = {1 - SSE/SST:.4f}")

# ---- (b) Machine learning: gradient descent on MSE ----
def mse(b0, b1):
    return np.mean((y - b0 - b1 * x) ** 2)

def gradient(b0, b1):
    r = y - b0 - b1 * x                    # residuals
    return -2 * np.mean(r), -2 * np.mean(x * r)

eta = 0.05                                 # learning rate
w0, w1 = 0.0, 0.0                          # starting values
path = [(w0, w1, mse(w0, w1))]
for t in range(1, 2001):
    g0, g1 = gradient(w0, w1)
    w0, w1 = w0 - eta * g0, w1 - eta * g1
    path.append((w0, w1, mse(w0, w1)))

print("\n iter      b0       b1      MSE")
for t in [0, 1, 2, 3, 10, 50, 100, 500, 1000, 2000]:
    p = path[t]
    print(f"{t:5d}  {p[0]:7.4f}  {p[1]:7.4f}  {p[2]:7.4f}")

# ---- Figure 1.2: data and fitted line ----
plt.rcParams.update({"font.size": 10, "font.family": "serif"})
fig, ax = plt.subplots(figsize=(4.6, 3.2))
ax.scatter(x, y, color="#1F4E79", zorder=3, label="Observed data")
xx = np.linspace(0.5, 5.5, 50)
ax.plot(xx, b0 + b1 * xx, color="#B3541E", label=rf"$\hat y = {b0:.1f} + {b1:.1f}x$")
for xi, yi, fi in zip(x, y, yhat):
    ax.plot([xi, xi], [yi, fi], color="gray", lw=0.8, ls="--")
ax.set_xlabel("$x$"); ax.set_ylabel("$y$")
ax.legend(frameon=False, loc="lower right")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("../../figures/ch01_fit.pdf")

# ---- Figure 1.3: the gradient-descent path on the loss surface ----
P = np.array(path)
B0, B1 = np.meshgrid(np.linspace(-0.5, 3.5, 200), np.linspace(-0.2, 1.6, 200))
L = np.mean((y[None, None, :] - B0[..., None] - B1[..., None] * x) ** 2, axis=-1)
fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.4, 2.9))
cs = a1.contour(B0, B1, L, levels=[0.5, 0.6, 1, 2, 4, 8, 16], colors="gray", linewidths=0.7)
a1.clabel(cs, fontsize=7)
a1.plot(P[:400, 0], P[:400, 1], color="#1F4E79", lw=1.2)
a1.plot(P[0, 0], P[0, 1], "o", color="#1F4E79", ms=4)
a1.plot(b0, b1, "*", color="#B3541E", ms=10)
a1.annotate("OLS solution", (b0, b1), xytext=(b0 + 0.15, b1 + 0.45), fontsize=8,
            color="#B3541E", arrowprops=dict(arrowstyle="-", color="#B3541E", lw=0.6))
a1.set_xlabel(r"$\beta_0$"); a1.set_ylabel(r"$\beta_1$")
a1.set_title("(a) Path on the loss surface", fontsize=9)
a2.plot(np.arange(len(P[:300])), P[:300, 2], color="#1F4E79")
a2.axhline(SSE / n, color="#B3541E", ls="--", lw=0.9, label=f"Minimum MSE = {SSE/n:.2f}")
a2.set_yscale("log"); a2.set_xlabel("Iteration $t$"); a2.set_ylabel("MSE (log scale)")
a2.legend(frameon=False, fontsize=8)
a2.set_title("(b) Loss falls with training", fontsize=9)
for a in (a1, a2):
    a.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig("../../figures/ch01_gd.pdf")
print("\nFigures written to figures/ch01_fit.pdf and figures/ch01_gd.pdf")
