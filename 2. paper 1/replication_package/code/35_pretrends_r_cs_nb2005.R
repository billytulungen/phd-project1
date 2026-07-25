################################################################################
# 35_pretrends_r_cs_nb2005.R
# Roth (2022, AER:Insights) pre-trends power analysis on the CS(2021) primary
# estimator, using Jonathan Roth's own R package (jonathandroth/pretrends).
#
# Why the R version in addition to the Stata port. The R package is the reference
# implementation and exposes two plots the Stata port folds into one:
#   event_plot         : estimates + hypothesised violation (deltatrue)
#   event_plot_pretest : the same, plus meanAfterPretesting, i.e. what the
#                        coefficients would look like ON AVERAGE conditional on
#                        the pre-test NOT rejecting, if the hypothesised
#                        violation were the truth.
# It also returns df_power with Power, Bayes Factor and Likelihood Ratio.
#
# Input comes from 35_export_cs_eventstudy_for_r_nb2005.do, which runs csdid with
# long2. That option is REQUIRED: csdid's default reports SHORT pre-treatment
# gaps and a non-zero t-1 coefficient, whereas pretrends models deviations from a
# single OMITTED reference period. Under long2 the vector is event times
# -4,-3,-2,0,1,2,3 with -1 omitted, matching the He and Wang example structure.
#
# Output: 5. output/figures/fig_pretrends_r_cs_{any,warga}_nb2005.pdf
#         5. output/figures/fig_pretrends_r_cs_{any,warga}_pretest_nb2005.pdf
#         5. output/tables/tab_pretrends_r_cs_nb2005.csv        (df_power)
#         5. output/tables/tab_pretrends_r_cs_eventplot_nb2005.csv (df_eventplot)
################################################################################

suppressPackageStartupMessages({
  library(pretrends)
  library(ggplot2)
})

root <- Sys.getenv("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")
setwd(root)
cat("Working directory:", getwd(), "\n\n")

REFERENCE_PERIOD <- -1   # omitted by csdid long2

power_rows <- list()
eventplot_rows <- list()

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

  beta <- beta_df$beta
  tVec <- beta_df$t

  # Structural checks. If csdid's labelling ever changes these fail loudly
  # instead of producing a plausible-looking but wrong figure.
  stopifnot(length(beta) == nrow(sigma), nrow(sigma) == ncol(sigma))
  stopifnot(!(REFERENCE_PERIOD %in% tVec))   # reference must be OMITTED
  stopifnot(isTRUE(all.equal(sigma, t(sigma), tolerance = 1e-10)))

  cat("Event-study vector fed to pretrends:\n")
  print(data.frame(t = tVec, beta = beta, se = sqrt(diag(sigma))))
  cat("Reference period (omitted):", REFERENCE_PERIOD, "\n\n")

  # ---- slope_for_power: the MDE-style linear violation ----------------------
  slope50 <- slope_for_power(sigma = sigma, targetPower = 0.50,
                             tVec = tVec, referencePeriod = REFERENCE_PERIOD)
  slope80 <- slope_for_power(sigma = sigma, targetPower = 0.80,
                             tVec = tVec, referencePeriod = REFERENCE_PERIOD)
  cat("slope for 50% power:", slope50, "\n")
  cat("slope for 80% power:", slope80, "\n\n")

  # ---- pretrends() at the 50%-power slope ----------------------------------
  res <- pretrends(betahat = beta, sigma = sigma, tVec = tVec,
                   referencePeriod = REFERENCE_PERIOD,
                   deltatrue = slope50 * (tVec - REFERENCE_PERIOD))

  cat("df_power:\n"); print(res$df_power); cat("\n")
  cat("df_eventplot:\n"); print(res$df_eventplot); cat("\n")

  outcome_label <- if (tag == "any") "composite" else "warga (definition-consistent)"

  p1 <- res$event_plot +
    labs(title = paste0("CS(2021) event study with hypothesised pre-trend: ", outcome_label),
         subtitle = sprintf("Linear violation with slope %.5f, detected only 50%% of the time",
                            slope50),
         x = "Waves relative to first exposure", y = "Coefficient")
  ggsave(file.path("5. output/figures",
                   sprintf("fig_pretrends_r_cs_%s_nb2005.pdf", tag)),
         p1, width = 7.5, height = 4.5)

  p2 <- res$event_plot_pretest +
    labs(title = paste0("Same, adding the expectation conditional on passing the pre-test: ",
                        outcome_label),
         subtitle = "Blue: what the coefficients would look like on average if we condition on not rejecting",
         x = "Waves relative to first exposure", y = "Coefficient")
  ggsave(file.path("5. output/figures",
                   sprintf("fig_pretrends_r_cs_%s_pretest_nb2005.pdf", tag)),
         p2, width = 7.5, height = 4.5)

  cat("Saved figures for", tag, "\n\n")

  dfp <- res$df_power
  power_rows[[tag]] <- data.frame(
    outcome  = tag,
    slope50  = slope50,
    slope80  = slope80,
    Power    = dfp$Power,
    BayesFactor      = dfp$Bayes.Factor,
    LikelihoodRatio  = dfp$Likelihood.Ratio
  )

  ep <- res$df_eventplot
  ep$outcome <- tag
  eventplot_rows[[tag]] <- ep
}

power_tab <- do.call(rbind, power_rows)
event_tab <- do.call(rbind, eventplot_rows)

write.csv(power_tab, "5. output/tables/tab_pretrends_r_cs_nb2005.csv", row.names = FALSE)
write.csv(event_tab, "5. output/tables/tab_pretrends_r_cs_eventplot_nb2005.csv", row.names = FALSE)

cat("============================================================\n")
cat(" FINAL df_power across outcomes\n")
cat("============================================================\n")
print(power_tab)
cat("\nWrote 5. output/tables/tab_pretrends_r_cs_nb2005.csv\n")
cat("Wrote 5. output/tables/tab_pretrends_r_cs_eventplot_nb2005.csv\n")
