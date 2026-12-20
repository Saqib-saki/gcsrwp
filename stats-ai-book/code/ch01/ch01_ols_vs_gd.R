# Chapter 1 -- Statistics for the Age of AI
# One line, two cultures: closed-form OLS versus gradient descent (R version)

x <- c(1, 2, 3, 4, 5)
y <- c(2, 4, 5, 4, 5)

# (a) Classical statistics: lm() uses the closed-form least-squares solution
fit <- lm(y ~ x)
print(summary(fit))

# (b) Machine learning: gradient descent on the mean squared error
eta <- 0.05
b <- c(0, 0)                       # (b0, b1)
for (t in 1:2000) {
  r <- y - b[1] - b[2] * x         # residuals
  grad <- c(-2 * mean(r), -2 * mean(x * r))
  b <- b - eta * grad
}
cat("Gradient descent after 2000 iterations: b0 =", round(b[1], 4),
    " b1 =", round(b[2], 4), "\n")
