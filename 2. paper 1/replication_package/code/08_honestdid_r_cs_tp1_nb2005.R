################################################################################
# 08_honestdid_r_cs_tp1_nb2005.R
# HonestDiD (Rambachan & Roth 2023), reference R package, CS(2021) nb2005,
# targeting the SECOND post-treatment period, Tp1.
#
# Why a separate target. The companion script 08_honestdid_r_cs_nb2005.R targets
# Tp0 (immediate effect) and the equal-weighted mean of Tp0..Tp3. Both return a
# breakdown Mbar of 0 under Delta^RM, but NOT because parallel trends fail: at
# Mbar = 0 the RM restriction imposes exact post-treatment parallel trends, so the
# identified set equals the ORIGINAL CI, and both of those original CIs already
# contain zero (Tp0 [-0.034, 0.008]; avg [-0.020, 0.002]). Sensitivity analysis
# has nothing to work with when the target itself is insignificant.
#
# Tp1 is the one event-study coefficient in this design whose original CI excludes
# zero (-0.0167, SE 0.0054, p = 0.002) and the only one that survives the sup-t
# simultaneous band ([-0.0316, -0.0018], 08_uniform_bands_nb2005.do). It is
# therefore the target for which a breakdown value is actually informative.
#
# l_vec = basisVector(2, numPostPeriods) = c(0,1,0,0), i.e. the second post period,
# exactly as documented in the HonestDiD README under "Sensitivity Analysis for
# Average Effects or Other Periods".
#
# Input: 3. temp/cs_es_{beta,sigma}_{any,warga}_nb2005.csv, written by
#        35_export_cs_eventstudy_for_r_nb2005.do (csdid ... notyet long2).
# Output: 5. output/tables/tab_honestdid_r_cs_tp1_nb2005.csv
#         5. output/figures/fig_honestdid_r_cs_{rm,sd}_tp1_{any,warga}_nb2005.pdf
################################################################################

cat("=== HonestDiD R — CS(2021) nb2005, target Tp1 ===\n")
cat("Date:", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n\n")

suppressPackageStartupMessages({
  library(HonestDiD)
  library(ggplot2)
})
cat("HonestDiD version:", as.character(packageVersion("HonestDiD")), "\n\n")

root <- Sys.getenv("PROJECT_ROOT", unset = "/Users/billytulungen/PhD Project/2. paper 1")
setwd(root)

numPrePeriods  <- 3
numPostPeriods <- 4
l_vec_tp1 <- HonestDiD::basisVector(index = 2, size = numPostPeriods)  # c(0,1,0,0)
Mbarvec   <- seq(0, 2, by = 0.25)
Mvec      <- seq(0, 0.04, by = 0.005)

cat("l_vec (Tp1):", paste(as.vector(l_vec_tp1), collapse = " "), "\n\n")

rows <- list()

for (tag in c("any", "warga")) {

  cat("============================================================\n")
  cat(" outcome tag:", tag, "\n")
  cat("============================================================\n")

  beta_df <- read.csv(file.path("3. temp", sprintf("cs_es_beta_%s_nb2005.csv", tag)))
  sigma   <- as.matrix(read.csv(file.path("3. temp", sprintf("cs_es_sigma_%s_nb2005.csv", tag))))
  dimnames(sigma) <- NULL
  betahat <- beta_df$beta
  tVec    <- beta_df$t

  # Same structural guards as the companion script: fail loudly, never silently
  # mis-order the vector.
  stopifnot(length(betahat) == numPrePeriods + numPostPeriods)
  stopifnot(nrow(sigma) == length(betahat), nrow(sigma) == ncol(sigma))
  stopifnot(!(-1 %in% tVec))
  stopifnot(all(tVec == c(-4, -3, -2, 0, 1, 2, 3)))

  cat(sprintf("Tp1 point estimate = %.6f (SE %.6f)\n",
              betahat[tVec == 1], sqrt(diag(sigma))[tVec == 1]))

  orig_ci <- HonestDiD::constructOriginalCS(
    betahat = betahat, sigma = sigma,
    numPrePeriods = numPrePeriods, numPostPeriods = numPostPeriods,
    l_vec = l_vec_tp1)
  cat(sprintf("Original 95%% CI: [%.4f, %.4f]  excludes zero: %s\n\n",
              orig_ci$lb, orig_ci$ub, !(orig_ci$lb <= 0 & orig_ci$ub >= 0)))

  for (d in c("RM", "SD")) {

    cat("──── Delta^", d, " ────\n", sep = "")

    if (d == "RM") {
      res <- HonestDiD::createSensitivityResults_relativeMagnitudes(
        betahat = betahat, sigma = sigma,
        numPrePeriods = numPrePeriods, numPostPeriods = numPostPeriods,
        l_vec = l_vec_tp1, Mbarvec = Mbarvec, gridPoints = 100)
      res$Mval <- res$Mbar
      p <- HonestDiD::createSensitivityPlot_relativeMagnitudes(res, orig_ci)
    } else {
      res <- HonestDiD::createSensitivityResults(
        betahat = betahat, sigma = sigma,
        numPrePeriods = numPrePeriods, numPostPeriods = numPostPeriods,
        l_vec = l_vec_tp1, Mvec = Mvec)
      res$Mval <- res$M
      p <- HonestDiD::createSensitivityPlot(res, orig_ci)
    }

    res$excludes_zero <- !(res$lb <= 0 & res$ub >= 0)
    print(as.data.frame(res[, c("Mval", "lb", "ub", "excludes_zero")]), digits = 4)

    bd <- suppressWarnings(max(res$Mval[res$excludes_zero]))
    if (is.infinite(bd)) {
      cat("Breakdown: NONE (identified set contains zero even at the grid minimum)\n\n")
      bd_out <- NA_real_
    } else {
      cat(sprintf("Breakdown %s = %.4f (largest value whose set still excludes zero)\n\n",
                  ifelse(d == "RM", "Mbar", "M"), bd))
      bd_out <- bd
    }

    outcome_label <- if (tag == "any") "composite" else "warga"
    p <- p + labs(title = sprintf("HonestDiD %s, CS(2021) %s: effect one wave after exposure",
                                  ifelse(d == "RM", "relative magnitudes", "smoothness"),
                                  outcome_label),
                  subtitle = sprintf("Original CI [%.4f, %.4f]; breakdown %s",
                                     orig_ci$lb, orig_ci$ub,
                                     ifelse(is.na(bd_out), "none", sprintf("%.3f", bd_out))))
    ggsave(file.path("5. output/figures",
                     sprintf("fig_honestdid_r_cs_%s_tp1_%s_nb2005.pdf", tolower(d), tag)),
           p, width = 7.5, height = 4.5)

    out <- data.frame(outcome = tag, target = "tp1", delta = d,
                      m = res$Mval, lb = res$lb, ub = res$ub,
                      excludes_zero = as.integer(res$excludes_zero))
    rows[[paste(tag, d)]] <- out
  }
}

tab <- do.call(rbind, rows)
write.csv(tab, "5. output/tables/tab_honestdid_r_cs_tp1_nb2005.csv", row.names = FALSE)
cat("Wrote 5. output/tables/tab_honestdid_r_cs_tp1_nb2005.csv\n")
cat("DONE", format(Sys.time(), "%H:%M:%S"), "\n")
