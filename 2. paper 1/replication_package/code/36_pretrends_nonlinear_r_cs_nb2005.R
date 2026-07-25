################################################################################
# 36_pretrends_nonlinear_r_cs_nb2005.R
# Roth (2022) pre-trends power against NON-LINEAR hypothesised violations, on the
# CS(2021) primary estimator.
#
# Motivation. 35_pretrends_r_cs_nb2005.R used the linear violation that the
# pre-test detects half the time, following the README. But our pre-period
# anomaly is NOT a trend: the composite shows +0.0384 at t-2 (se 0.0209) against
# +0.0045 and +0.0015 at t-4 and t-3. The linear benchmark puts only -0.0057 at
# t-2, wrong-signed and about seven times too small, so it is not the violation a
# referee would worry about here. The pretrends package accepts an arbitrary
# deltatrue, which is what this file exercises.
#
# Four shapes, each answering a distinct question:
#   (1) linear at 50% power        - the README benchmark, for comparison
#   (2) observed pre, post = 0     - a purely TRANSITORY spike that has reverted
#                                    by treatment time. This is the paper's own
#                                    mean-reversion story. Bias is zero by
#                                    construction, so the informative output is
#                                    POWER: would we even detect it?
#   (3) observed pre, post persists at the t-2 level - the spike reflects a level
#                                    shift that does not revert. Displaces the
#                                    estimate AWAY from zero, i.e. conservative.
#   (4) quadratic calibrated to 50% power - the like-for-like non-linear analogue
#                                    of (1). Because a quadratic accelerates after
#                                    the reference period, an equally UNDETECTABLE
#                                    quadratic implies a much larger
#                                    post-treatment displacement than the linear
#                                    one. This is the honest stress test.
#
# Shape (4) needs a scale c such that power = 0.50. slope_for_power only solves
# the linear case, so c is found by bisection on pretrends()'s own Power output.
#
# Output: 5. output/figures/fig_pretrends_nl_{shape}_{any,warga}_nb2005.pdf
#         5. output/tables/tab_pretrends_nonlinear_cs_nb2005.csv
################################################################################

suppressPackageStartupMessages({
  library(pretrends)
  library(ggplot2)
})

root <- Sys.getenv("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")
setwd(root)
cat("Working directory:", getwd(), "\n\n")

REF <- -1

## Scale a shape until the pre-test has the target power. Power is monotone in
## the scale, so plain bisection is enough.
scale_for_power <- function(shape, betahat, sigma, tVec, target = 0.50,
                            lo = 1e-6, hi = 50, tol = 1e-4, maxit = 60) {
  pw <- function(c) {
    pretrends(betahat = betahat, sigma = sigma, tVec = tVec,
              referencePeriod = REF, deltatrue = c * shape)$df_power$Power
  }
  p_hi <- pw(hi)
  if (p_hi < target) {
    warning("upper bracket does not reach target power; returning hi")
    return(hi)
  }
  for (i in seq_len(maxit)) {
    mid <- (lo + hi) / 2
    if (pw(mid) < target) lo <- mid else hi <- mid
    if ((hi - lo) < tol * max(1, hi)) break
  }
  (lo + hi) / 2
}

rows <- list()

for (tag in c("any", "warga")) {

  cat("############################################################\n")
  cat("# outcome tag:", tag, "\n")
  cat("############################################################\n")

  beta_df <- read.csv(file.path("3. temp", sprintf("cs_es_beta_%s_nb2005.csv", tag)))
  sigma   <- as.matrix(read.csv(file.path("3. temp", sprintf("cs_es_sigma_%s_nb2005.csv", tag))))
  dimnames(sigma) <- NULL
  beta <- beta_df$beta
  tVec <- beta_df$t

  stopifnot(!(REF %in% tVec))
  pre_idx  <- which(tVec < REF)
  post_idx <- which(tVec > REF)

  beta_pre  <- beta[pre_idx]
  spike     <- beta[tVec == -2]          # the coefficient the referee asks about

  cat("observed pre-period:", paste(sprintf("t%+d=%.4f", tVec[pre_idx], beta_pre), collapse = "  "), "\n")
  cat("t-2 spike:", sprintf("%.4f", spike), "  se:", sprintf("%.4f", sqrt(diag(sigma))[tVec == -2]), "\n\n")

  ## ---- the four hypothesised violations -----------------------------------
  d_linear <- slope_for_power(sigma = sigma, targetPower = 0.50,
                              tVec = tVec, referencePeriod = REF) * (tVec - REF)

  d_revert <- numeric(length(tVec))
  d_revert[pre_idx]  <- beta_pre
  d_revert[post_idx] <- 0

  d_persist <- numeric(length(tVec))
  d_persist[pre_idx]  <- beta_pre
  d_persist[post_idx] <- spike

  quad_shape <- (tVec - REF)^2
  c_quad <- scale_for_power(quad_shape, beta, sigma, tVec, target = 0.50)
  d_quad <- c_quad * quad_shape
  cat("quadratic scale for 50% power:", signif(c_quad, 6), "\n\n")

  shapes <- list(
    linear  = list(d = d_linear,  lab = "Linear, 50% power (README benchmark)"),
    revert  = list(d = d_revert,  lab = "Observed pre-period, fully reverted after exposure"),
    persist = list(d = d_persist, lab = "Observed pre-period, level persists after exposure"),
    quad    = list(d = d_quad,    lab = "Quadratic, 50% power (non-linear analogue)")
  )

  for (nm in names(shapes)) {

    d   <- shapes[[nm]]$d
    lab <- shapes[[nm]]$lab

    res <- pretrends(betahat = beta, sigma = sigma, tVec = tVec,
                     referencePeriod = REF, deltatrue = d)

    ep <- res$df_eventplot
    dp <- res$df_power

    ## displacement at t = 0: what the coefficient would look like on average
    ## conditional on the pre-test NOT rejecting, if this violation were true
    disp0 <- ep$meanAfterPretesting[ep$t == 0]
    obs0  <- ep$betahat[ep$t == 0]

    cat("---- shape:", nm, "----\n")
    cat("  deltatrue:", paste(sprintf("%+.4f", d), collapse = " "), "\n")
    cat(sprintf("  Power = %.4f   BayesFactor = %.4f   LR = %.6f\n",
                dp$Power, dp$Bayes.Factor, dp$Likelihood.Ratio))
    cat(sprintf("  observed t0 = %+.5f   displacement at t0 = %+.5f   ratio = %.2f\n\n",
                obs0, disp0, abs(disp0 / obs0)))

    outcome_label <- if (tag == "any") "composite" else "warga"
    p <- res$event_plot_pretest +
      labs(title = paste0("CS(2021), ", outcome_label, ": ", lab),
           subtitle = sprintf("Power %.2f | Bayes factor %.2f | LR %.4f | displacement at t0 %+.4f",
                              dp$Power, dp$Bayes.Factor, dp$Likelihood.Ratio, disp0),
           x = "Waves relative to first exposure", y = "Coefficient")
    ggsave(file.path("5. output/figures",
                     sprintf("fig_pretrends_nl_%s_%s_nb2005.pdf", nm, tag)),
           p, width = 8, height = 4.8)

    rows[[paste(tag, nm)]] <- data.frame(
      outcome = tag, shape = nm,
      power = dp$Power, bayes = dp$Bayes.Factor, lr = dp$Likelihood.Ratio,
      observed_t0 = obs0, displacement_t0 = disp0,
      ratio = abs(disp0 / obs0)
    )
  }
}

tab <- do.call(rbind, rows)
write.csv(tab, "5. output/tables/tab_pretrends_nonlinear_cs_nb2005.csv", row.names = FALSE)

cat("############################################################\n")
cat("# SUMMARY\n")
cat("############################################################\n")
print(tab, row.names = FALSE, digits = 4)
cat("\nWrote 5. output/tables/tab_pretrends_nonlinear_cs_nb2005.csv\n")
