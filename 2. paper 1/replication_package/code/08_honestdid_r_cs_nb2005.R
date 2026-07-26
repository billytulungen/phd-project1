# 08_honestdid_r_cs_nb2005.R
# HonestDiD (Rambachan & Roth 2023) sensitivity analysis on the PRIMARY estimator,
# CS(2021), using the REFERENCE R implementation (asheshrambachan/HonestDiD).
#
# Why this file exists. The project's only prior HonestDiD-on-CS evidence
# (08_honestdid_cs_nb2005.do) runs entirely inside Stata via the `honestdid`
# ado, reading identified sets out of a mata object's .CI field. That is a
# faithful port, but it has never been cross-checked against the package's own
# R implementation, the one the Rambachan-Roth README documents directly with
# a Callaway-Sant'Anna example. This script closes that gap: same betahat and
# sigma, same two targets, same M/Mbar grids, run through
# createSensitivityResults() and createSensitivityResults_relativeMagnitudes()
# and plotted with the package's native createSensitivityPlot[_relativeMagnitudes].
#
# Input: exported by 35_export_cs_eventstudy_for_r_nb2005.do (long2, REQUIRED --
# see that file's header for why: csdid's default reports short period-to-period
# gaps with a non-zero Tm1, which is not the single-omitted-reference-period
# object HonestDiD assumes).
#   3. temp/cs_es_beta_{any,warga}_nb2005.csv   (t, beta) for t = -4,-3,-2,0,1,2,3
#   3. temp/cs_es_sigma_{any,warga}_nb2005.csv  (7x7 VCV, same order)
# Reference period -1 is OMITTED (dropped by long2), so:
#   numPrePeriods  = 3   (t = -4, -3, -2)
#   numPostPeriods = 4   (t =  0,  1,  2, 3)
# This matches the vector 08_honestdid_cs_nb2005.do (Stata) feeds to `honestdid`
# with numpre(3): both scripts consume the identical betahat/sigma pair, so any
# numerical difference below is attributable to the R vs Stata implementation,
# not to a different event-study object.
#
# Targets (matched to the Stata script for an apples-to-apples comparison):
#   t0  = l_vec (1,0,0,0)          -> Tp0, the immediate post-treatment effect
#   avg = l_vec (.25,.25,.25,.25)  -> equal-weighted mean of Tp0..Tp3, the
#                                      aggregate post-treatment ATT (headline)
# Restrictions: Delta^SD (createSensitivityResults) and Delta^RM
# (createSensitivityResults_relativeMagnitudes), both outcomes.
#
# Output:
#   5. output/figures/fig_honestdid_r_cs_{sd,rm}_{t0,avg}_{any,warga}_nb2005.pdf
#   5. output/tables/tab_honestdid_r_cs_nb2005.csv   (all M/Mbar identified sets, long)
#   2. log/08_honestdid_r_cs_nb2005.log (captured by shell redirection)

cat("=== HonestDiD R (reference implementation) — CS(2021) nb2005 ===\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n\n")

suppressPackageStartupMessages({
  library(HonestDiD)
  library(ggplot2)
})
cat("HonestDiD version:", as.character(packageVersion("HonestDiD")), "\n\n")

root <- Sys.getenv("PROJECT_ROOT", unset = "/Users/billytulungen/PhD Project/2. paper 1")
setwd(root)
cat("Working directory:", getwd(), "\n\n")

numPrePeriods  <- 3
numPostPeriods <- 4
l_vec_t0  <- c(1, 0, 0, 0)
l_vec_avg <- c(0.25, 0.25, 0.25, 0.25)
Mbarvec   <- seq(0, 2, by = 0.25)     # RM grid -- matches 08_honestdid_cs_nb2005.do
Mvec      <- seq(0, 0.04, by = 0.005) # SD grid -- matches 08_honestdid_cs_nb2005.do

all_results <- list()

for (tag in c("any", "warga")) {

  cat("============================================================\n")
  cat(" outcome tag:", tag, "\n")
  cat("============================================================\n")

  beta_file  <- file.path("3. temp", sprintf("cs_es_beta_%s_nb2005.csv", tag))
  sigma_file <- file.path("3. temp", sprintf("cs_es_sigma_%s_nb2005.csv", tag))
  stopifnot(file.exists(beta_file), file.exists(sigma_file))

  beta_df <- read.csv(beta_file)
  sigma   <- as.matrix(read.csv(sigma_file))
  dimnames(sigma) <- NULL

  betahat <- beta_df$beta
  tVec    <- beta_df$t

  # Structural checks -- fail loudly rather than silently mis-order the vector.
  stopifnot(length(betahat) == numPrePeriods + numPostPeriods)
  stopifnot(nrow(sigma) == length(betahat), nrow(sigma) == ncol(sigma))
  stopifnot(!(-1 %in% tVec))                                    # reference omitted
  stopifnot(all(tVec == c(-4, -3, -2, 0, 1, 2, 3)))              # exact expected order
  stopifnot(isTRUE(all.equal(sigma, t(sigma), tolerance = 1e-6)))
  cat("betahat (t = -4,-3,-2 | 0,1,2,3):\n")
  print(data.frame(t = tVec, beta = betahat, se = sqrt(diag(sigma))))
  cat("\n")

  for (tgt in c("t0", "avg")) {

    l_vec <- if (tgt == "t0") l_vec_t0 else l_vec_avg
    tgt_label <- if (tgt == "t0") "Tp0 (immediate effect)" else "mean(Tp0..Tp3) (aggregate post-ATT)"

    cat("──── target =", tgt, "(", tgt_label, ") ────\n")

    orig_ci <- HonestDiD::constructOriginalCS(
      betahat        = betahat,
      sigma          = sigma,
      numPrePeriods  = numPrePeriods,
      numPostPeriods = numPostPeriods,
      l_vec          = l_vec
    )
    cat("Original 95% CI:", sprintf("[%.4f, %.4f]", orig_ci$lb, orig_ci$ub), "\n\n")

    # ── Delta^RM ──────────────────────────────────────────────────────────
    rm_results <- HonestDiD::createSensitivityResults_relativeMagnitudes(
      betahat        = betahat,
      sigma          = sigma,
      numPrePeriods  = numPrePeriods,
      numPostPeriods = numPostPeriods,
      l_vec          = l_vec,
      Mbarvec        = Mbarvec
    )
    cat("Delta^RM identified sets:\n"); print(rm_results); cat("\n")

    rm_results$excludes_zero <- !(rm_results$lb <= 0 & rm_results$ub >= 0)
    mbar_breakdown <- if (any(rm_results$excludes_zero)) {
      max(rm_results$Mbar[rm_results$excludes_zero])
    } else {
      NA_real_
    }
    cat("Breakdown Mbar (largest Mbar with identified set excluding zero):",
        ifelse(is.na(mbar_breakdown), "0 (excludes zero fails already at Mbar=0)", mbar_breakdown), "\n\n")

    p_rm <- HonestDiD::createSensitivityPlot_relativeMagnitudes(rm_results, orig_ci) +
      labs(title = sprintf("CS(2021) HonestDiD, Delta^RM: %s", tag),
           subtitle = sprintf("Target = %s", tgt_label),
           x = expression(bar(M) ~ "(relative magnitude bound)"),
           y = "Identified set") +
      geom_hline(yintercept = 0, linetype = "dashed", color = "red", linewidth = 0.4) +
      theme_bw(base_size = 11)
    fig_rm <- file.path("5. output/figures",
                         sprintf("fig_honestdid_r_cs_rm_%s_%s_nb2005.pdf", tgt, tag))
    ggsave(fig_rm, p_rm, width = 7, height = 4.5)
    cat("Saved:", fig_rm, "\n\n")

    rm_out <- rm_results
    rm_out$outcome <- tag; rm_out$target <- tgt; rm_out$delta <- "RM"
    rm_out$orig_lb <- orig_ci$lb; rm_out$orig_ub <- orig_ci$ub
    all_results[[length(all_results) + 1]] <- rm_out

    # ── Delta^SD ──────────────────────────────────────────────────────────
    sd_results <- HonestDiD::createSensitivityResults(
      betahat        = betahat,
      sigma          = sigma,
      numPrePeriods  = numPrePeriods,
      numPostPeriods = numPostPeriods,
      l_vec          = l_vec,
      Mvec           = Mvec
    )
    cat("Delta^SD identified sets:\n"); print(sd_results); cat("\n")

    sd_results$excludes_zero <- !(sd_results$lb <= 0 & sd_results$ub >= 0)
    m_breakdown <- if (any(sd_results$excludes_zero)) {
      max(sd_results$M[sd_results$excludes_zero])
    } else {
      NA_real_
    }
    cat("Breakdown M (largest M with identified set excluding zero):",
        ifelse(is.na(m_breakdown), "0 (excludes zero fails already at M=0)", m_breakdown), "\n\n")

    p_sd <- HonestDiD::createSensitivityPlot(sd_results, orig_ci) +
      labs(title = sprintf("CS(2021) HonestDiD, Delta^SD: %s", tag),
           subtitle = sprintf("Target = %s", tgt_label),
           x = expression(bar(M) ~ "(smoothness bound)"),
           y = "Identified set") +
      geom_hline(yintercept = 0, linetype = "dashed", color = "red", linewidth = 0.4) +
      theme_bw(base_size = 11)
    fig_sd <- file.path("5. output/figures",
                         sprintf("fig_honestdid_r_cs_sd_%s_%s_nb2005.pdf", tgt, tag))
    ggsave(fig_sd, p_sd, width = 7, height = 4.5)
    cat("Saved:", fig_sd, "\n\n")

    sd_out <- sd_results
    sd_out$outcome <- tag; sd_out$target <- tgt; sd_out$delta <- "SD"
    sd_out$orig_lb <- orig_ci$lb; sd_out$orig_ub <- orig_ci$ub
    all_results[[length(all_results) + 1]] <- sd_out
  }
}

# ── Combine and export (RM rows use column Mbar, SD rows use column M -- keep
#    both, NA on the inapplicable one, rather than silently merging them) ────
for (i in seq_along(all_results)) {
  df <- all_results[[i]]
  if (!"Mbar" %in% names(df)) df$Mbar <- NA_real_
  if (!"M" %in% names(df))    df$M    <- NA_real_
  all_results[[i]] <- df
}
combined <- do.call(rbind, lapply(all_results, function(d)
  data.frame(outcome = d$outcome, target = d$target, delta = d$delta,
             M = d$M, Mbar = d$Mbar, lb = d$lb, ub = d$ub,
             method = d$method, excludes_zero = d$excludes_zero,
             orig_lb = d$orig_lb, orig_ub = d$orig_ub)))
write.csv(combined, "5. output/tables/tab_honestdid_r_cs_nb2005.csv", row.names = FALSE)
cat("Wrote 5. output/tables/tab_honestdid_r_cs_nb2005.csv (", nrow(combined), "rows )\n")

cat("\n============================================================\n")
cat(" FINAL: breakdown summary\n")
cat("============================================================\n")
for (o in c("any", "warga")) for (tg in c("t0", "avg")) for (d in c("RM", "SD")) {
  sub <- combined[combined$outcome == o & combined$target == tg & combined$delta == d, ]
  if (nrow(sub) == 0) next
  bd <- if (any(sub$excludes_zero)) {
    if (d == "RM") max(sub$Mbar[sub$excludes_zero]) else max(sub$M[sub$excludes_zero])
  } else {
    0
  }
  cat(sprintf("  outcome=%-6s target=%-4s delta=%-2s  breakdown=%s  (excludes zero at that value: %s)\n",
              o, tg, d, ifelse(bd == 0 && !any(sub$excludes_zero), "0 (fails at grid min)", as.character(bd)),
              ifelse(any(sub$excludes_zero), "yes", "no (never excludes zero on this grid)")))
}

cat("\n=== DONE ===\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
