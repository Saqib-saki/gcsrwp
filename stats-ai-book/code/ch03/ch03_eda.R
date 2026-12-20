# Chapter 3 -- Exploratory Data Analysis and Data Quality (R version)

# Anscombe's quartet is built into R
sapply(1:4, function(k) {
  x <- anscombe[[paste0("x", k)]]; y <- anscombe[[paste0("y", k)]]
  c(mean_y = mean(y), var_y = var(y), r = cor(x, y), coef(lm(y ~ x)))
})

# Robust summaries
inc <- c(25, 30, 32, 35, 38, 40, 42, 45, 50, 900)
c(mean = mean(inc), sd = sd(inc), median = median(inc),
  trimmed = mean(inc, trim = 0.1), mad = mad(inc))   # mad() is already scaled by 1.4826
(900 - mean(inc)) / sd(inc)                           # z = 2.85: masking
(900 - median(inc)) / mad(inc)                        # robust z = 89

# Simpson's paradox: Berkeley admissions (built-in data set)
apply(UCBAdmissions, c(2, 1), sum)                    # aggregated over departments
round(prop.table(UCBAdmissions, c(2, 3))["Admitted", , ], 2)   # by department

# PCA (the digits data are in scikit-learn; here we use R's USArrests)
pc <- prcomp(USArrests, scale. = TRUE)
summary(pc)

# Multiple imputation with mice (install.packages("mice"))
# library(mice)
# imp  <- mice(df, m = 20, method = "norm", seed = 2026)
# fits <- with(imp, lm(log_inc ~ 1))
# summary(pool(fits))

# Survey weights
w <- rep(c(740, 1260), each = 500); y <- rep(c(60, 35), each = 500)
weighted.mean(y, w)                                    # 44.25
sum(w)^2 / sum(w^2)                                    # effective n = 936.7
