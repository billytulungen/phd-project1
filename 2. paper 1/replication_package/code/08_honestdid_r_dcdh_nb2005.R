# 08_honestdid_r_dcdh_nb2005.R
# HonestDiD sensitivity analysis via R — dCdH estimator, nb2005
#
# Uses Rambachan & Roth (2023) R package.
# Input: exported from 08_export_dcdh_for_r_nb2005.do
#   3. temp/dcdh_betahat_nb2005.csv  [P2, P1, E1, E2, E3]
#   3. temp/dcdh_sigma_nb2005.csv    [5×5 VCV, same order]
#
# numPrePeriods  = 2 (Placebo_2, Placebo_1)
# numPostPeriods = 3 (Effect_1, Effect_2, Effect_3)
# l_vec for E1   = c(1, 0, 0)
#
# Output:
#   5. output/figures/fig_honestdid_rm_dcdh_nb2005.pdf
#   5. output/figures/fig_honestdid_sd_dcdh_nb2005.pdf
#   3. temp/honestdid_rm_results_nb2005.csv
#   3. temp/honestdid_sd_results_nb2005.csv

cat("=== HonestDiD R — dCdH nb2005 ===\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n\n")

# ── Install/load HonestDiD ────────────────────────────────────────────────────
if (!requireNamespace("HonestDiD", quietly = TRUE)) {
  cat("Installing HonestDiD from GitHub...\n")
  if (!requireNamespace("remotes", quietly = TRUE)) install.packages("remotes")
  Sys.setenv("R_REMOTES_NO_ERRORS_FROM_WARNINGS" = "true")
  remotes::install_github("asheshrambachan/HonestDiD")
}
library(HonestDiD)

if (!requireNamespace("ggplot2", quietly = TRUE)) install.packages("ggplot2")
library(ggplot2)

cat("HonestDiD version:", as.character(packageVersion("HonestDiD")), "\n\n")

# ── Set working directory ─────────────────────────────────────────────────────
setwd(Sys.getenv("PROJECT_ROOT", unset="/Users/billytulungen/PhD Project/2. paper 1"))

# ── Load betahat ──────────────────────────────────────────────────────────────
beta_df <- read.csv("3. temp/dcdh_betahat_nb2005.csv", stringsAsFactors = FALSE)
cat("betahat (reordered: P2, P1, E1, E2, E3):\n")
print(beta_df)

betahat <- beta_df$beta
names(betahat) <- beta_df$name

# ── Load sigma ────────────────────────────────────────────────────────────────
sigma_df <- read.csv("3. temp/dcdh_sigma_nb2005.csv", stringsAsFactors = FALSE)
row.names(sigma_df) <- sigma_df$row_name
sigma_df$row_name <- NULL
sigma <- as.matrix(sigma_df)
cat("\nSigma diagonal (SE^2):\n")
cat("  P2:", sprintf("%.6f", sigma[1,1]), "→ SE =", sprintf("%.4f", sqrt(sigma[1,1])), "\n")
cat("  P1:", sprintf("%.6f", sigma[2,2]), "→ SE =", sprintf("%.4f", sqrt(sigma[2,2])), "\n")
cat("  E1:", sprintf("%.6f", sigma[3,3]), "→ SE =", sprintf("%.4f", sqrt(sigma[3,3])), "\n")
cat("  E2:", sprintf("%.6f", sigma[4,4]), "→ SE =", sprintf("%.4f", sqrt(sigma[4,4])), "\n")
cat("  E3:", sprintf("%.6f", sigma[5,5]), "→ SE =", sprintf("%.4f", sqrt(sigma[5,5])), "\n")

# Verify match with Stata output
cat("\nVerification vs Stata log:\n")
cat("  Expected: E1=-0.0218 (SE=0.0069), E2=-0.0251 (SE=0.0070), E3=-0.0209 (SE=0.0071)\n")
cat("  Expected: P1=+0.0146 (SE=0.0094), P2=-0.0057 (SE=0.0141)\n")
cat("  Got:      E1=", sprintf("%.4f", betahat["Effect_1"]),
    "(SE=", sprintf("%.4f", sqrt(sigma[3,3])), ")\n")

numPrePeriods  <- 2   # Placebo_2, Placebo_1
numPostPeriods <- 3   # Effect_1, Effect_2, Effect_3
l_vec_e1       <- c(1, 0, 0)   # focus on Effect_1

# ── RM: Relative Magnitudes ───────────────────────────────────────────────────
cat("\n\n--- RM: Relative Magnitudes (Delta_RM) ---\n")
cat("Mbar range: 0 to 2 (step 0.5)\n")
cat("l_vec: c(1,0,0) = Effect_1\n\n")

rm_results <- HonestDiD::createSensitivityResults_relativeMagnitudes(
  betahat        = betahat,
  sigma          = sigma,
  numPrePeriods  = numPrePeriods,
  numPostPeriods = numPostPeriods,
  l_vec          = l_vec_e1,
  Mbarvec        = seq(0, 2, by = 0.5)
)

cat("RM results:\n")
print(rm_results)

# Original 95% CI
orig_rm <- HonestDiD::constructOriginalCS(
  betahat        = betahat,
  sigma          = sigma,
  numPrePeriods  = numPrePeriods,
  numPostPeriods = numPostPeriods,
  l_vec          = l_vec_e1
)
cat("\nOriginal 95% CI for Effect_1:\n")
cat("  [", sprintf("%.4f", orig_rm$lb), ",", sprintf("%.4f", orig_rm$ub), "]\n")

# RM plot
p_rm <- HonestDiD::createSensitivityPlot_relativeMagnitudes(
  rm_results,
  orig_rm
) +
  labs(
    title    = "Sensitivity to Parallel Trends Violations (Relative Magnitudes)",
    subtitle = "dCdH Effect₁ — nb2005 (Rambachan & Roth 2023)",
    x        = expression(bar(M) ~ "(relative magnitude bound)"),
    y        = "Identified Set for Effect₁"
  ) +
  geom_hline(yintercept = 0, linetype = "dashed", color = "red", linewidth = 0.5) +
  theme_bw(base_size = 11) +
  theme(plot.title = element_text(size = 10, face = "bold"),
        plot.subtitle = element_text(size = 9))

ggsave("5. output/figures/fig_honestdid_rm_dcdh_nb2005.pdf", p_rm,
       width = 7, height = 4.5)
cat("\nSaved: fig_honestdid_rm_dcdh_nb2005.pdf\n")

# Export RM results
write.csv(rm_results, "3. temp/honestdid_rm_results_nb2005.csv", row.names = FALSE)
cat("Saved: honestdid_rm_results_nb2005.csv\n")

# ── SD: Smoothness restriction ─────────────────────────────────────────────────
cat("\n\n--- SD: Smoothness Restriction (Delta_SD) ---\n")
cat("M range: 0 to 0.03 (step 0.005)\n")
cat("l_vec: c(1,0,0) = Effect_1\n\n")

sd_results <- HonestDiD::createSensitivityResults(
  betahat        = betahat,
  sigma          = sigma,
  numPrePeriods  = numPrePeriods,
  numPostPeriods = numPostPeriods,
  l_vec          = l_vec_e1,
  Mvec           = seq(0, 0.03, by = 0.005)
)

cat("SD results:\n")
print(sd_results)

# SD plot
p_sd <- HonestDiD::createSensitivityPlot(
  sd_results,
  orig_rm
) +
  labs(
    title    = "Sensitivity to Parallel Trends Violations (Smoothness)",
    subtitle = "dCdH Effect₁ — nb2005 (Rambachan & Roth 2023)",
    x        = expression(bar(M) ~ "(smoothness bound)"),
    y        = "Identified Set for Effect₁"
  ) +
  geom_hline(yintercept = 0, linetype = "dashed", color = "red", linewidth = 0.5) +
  theme_bw(base_size = 11) +
  theme(plot.title = element_text(size = 10, face = "bold"),
        plot.subtitle = element_text(size = 9))

ggsave("5. output/figures/fig_honestdid_sd_dcdh_nb2005.pdf", p_sd,
       width = 7, height = 4.5)
cat("\nSaved: fig_honestdid_sd_dcdh_nb2005.pdf\n")

# Export SD results
write.csv(sd_results, "3. temp/honestdid_sd_results_nb2005.csv", row.names = FALSE)
cat("Saved: honestdid_sd_results_nb2005.csv\n")

# ── Final interpretation ───────────────────────────────────────────────────────
cat("\n\n=== INTERPRETATION ===\n")
cat("RM: Identified sets by Mbar:\n")
for (i in seq_len(nrow(rm_results))) {
  lb <- rm_results$lb[i]
  ub <- rm_results$ub[i]
  mbar <- rm_results$Mbar[i]
  sign_robust <- if (ub < 0) "NEGATIVE (robust)" else if (lb > 0) "POSITIVE" else "includes 0 (not robust)"
  cat(sprintf("  Mbar=%.1f: [%.4f, %.4f] → %s\n", mbar, lb, ub, sign_robust))
}

cat("\nSD: Identified sets by M:\n")
for (i in seq_len(nrow(sd_results))) {
  lb <- sd_results$lb[i]
  ub <- sd_results$ub[i]
  m  <- sd_results$M[i]
  sign_robust <- if (ub < 0) "NEGATIVE (robust)" else if (lb > 0) "POSITIVE" else "includes 0"
  cat(sprintf("  M=%.3f: [%.4f, %.4f] → %s\n", m, lb, ub, sign_robust))
}

cat("\n=== DONE ===\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
