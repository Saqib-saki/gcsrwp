# Chapter 2 -- Probability as the Language of Uncertainty (R version)

# Joint distribution of employment and education
P <- matrix(c(0.30, 0.33, 0.27,
              0.02, 0.04, 0.04), nrow = 2, byrow = TRUE,
            dimnames = list(c("Employed", "Unemployed"),
                            c("Primary", "Secondary", "Tertiary")))
rowSums(P); colSums(P)
P["Unemployed", ] / colSums(P)          # P(Unemployed | education)

# Screening test and the base rate
prev <- 0.01; sens <- 0.95; spec <- 0.90
p_pos <- sens * prev + (1 - spec) * (1 - prev)
sens * prev / p_pos                     # P(D | +) = 0.0876

# Naive Bayes spam filter
odds <- (0.4 / 0.6) * (0.50 / 0.05) * (0.05 / 0.30)
odds / (1 + odds)                       # P(spam | free, meeting) = 0.526

# Binomial: 20 test items, accuracy 0.85
dbinom(20, 20, 0.85)                    # 0.0388
1 - pbinom(17, 20, 0.85)                # P(X >= 18) = 0.4049

# Confidence interval for accuracy and Hoeffding sample size
se <- sqrt(0.85 * 0.15 / 1000); 0.85 + c(-1, 1) * 1.96 * se
log(2 / 0.05) / (2 * 0.02^2)            # 4611.1

# Entropy, cross-entropy and KL divergence (bits)
p <- c(0.5, 0.25, 0.25); q <- c(0.4, 0.4, 0.2)
H  <- -sum(p * log2(p)); CE <- -sum(p * log2(q))
c(H = H, CE = CE, KL = CE - H)

# Monte Carlo
set.seed(2026)
rolls <- sample(1:6, 1e5, replace = TRUE) + sample(1:6, 1e5, replace = TRUE)
mean(rolls >= 10)
