# zz_honestdid_provwave.R
# HonestDiD sensitivity on the province x wave event study, WITH sign restriction.
#
# The Stata honestdid port supports only delta(rm)/delta(sd). The sign
# restriction (biasDirection) exists only in the R package, and it is the one
# defence this project has never used.
#
# WHICH SIGN IS DEFENSIBLE. The estimated leads are POSITIVE (conflict rising
# before first exposure). If that pre-existing upward path continued absent the
# earthquake, the counterfactual is rising, the observed decline UNDERSTATES the
# true effect, and the bias on the post-treatment coefficient is positive. So
# biasDirection = "positive" is the restriction the data themselves motivate.
# The opposite restriction is reported too, so the result is not cherry-picked.
#
# Estimand: average post-treatment effect over rel = 0..+4 (l_vec = 1/5 each).
#
# Input:  3. temp/honest_provwave_{b,V}_<outcome>.csv  (from the Stata exporter)
# Output: 5. output/tables/tab_honestdid_provwave.csv

suppressMessages(library(HonestDiD))

setwd("/Users/billytulungen/PhD Project/2. paper 1")

outcomes  <- c("conflict_any", "conflict_gate", "conflict_desa")
numPre    <- 3
numPost   <- 5
l_vec     <- rep(1 / numPost, numPost)
Mbarvec   <- c(0, 0.25, 0.5, 0.75, 1, 1.25, 1.5, 2)
res       <- list()

# breakdown = largest Mbar at which the robust CI still excludes zero
breakdown <- function(df) {
  ok <- df$lb > 0 | df$ub < 0
  if (!any(ok)) return(NA_real_)
  max(df$Mbar[ok])
}

for (y in outcomes) {
  b <- as.numeric(read.csv(sprintf("3. temp/honest_provwave_b_%s.csv", y),
                           header = FALSE)[1, ])
  V <- as.matrix(read.csv(sprintf("3. temp/honest_provwave_V_%s.csv", y),
                          header = FALSE))
  dimnames(V) <- NULL
  V <- (V + t(V)) / 2                       # enforce exact symmetry

  cat("\n", strrep("=", 68), "\n", sep = "")
  cat("OUTCOME = ", y, "\n", sep = "")
  cat("  leads (rel -4,-3,-2): ", paste(sprintf("%+.5f", b[1:numPre]), collapse = "  "), "\n")
  cat("  lags  (rel  0..+4)  : ", paste(sprintf("%+.5f", b[(numPre+1):(numPre+numPost)]), collapse = "  "), "\n")
  cat("  avg post effect     : ", sprintf("%+.6f", sum(b[(numPre+1):(numPre+numPost)] * l_vec)), "\n")

  for (bd in list(NULL, "positive", "negative")) {
    tag <- if (is.null(bd)) "none" else bd
    out <- tryCatch(
      createSensitivityResults_relativeMagnitudes(
        betahat = b, sigma = V,
        numPrePeriods = numPre, numPostPeriods = numPost,
        l_vec = l_vec, Mbarvec = Mbarvec,
        biasDirection = bd
      ),
      error = function(e) { cat("    [rm/", tag, "] FAILED: ", conditionMessage(e), "\n", sep=""); NULL }
    )
    if (is.null(out)) next
    d <- data.frame(outcome = y, delta = "rm", sign = tag,
                    Mbar = out$Mbar, lb = out$lb, ub = out$ub,
                    stringsAsFactors = FALSE)
    res[[length(res) + 1]] <- d
    cat("  ---- delta = rm, sign restriction = ", tag, " ----\n", sep = "")
    for (i in seq_len(nrow(d))) {
      excl <- if (d$lb[i] > 0 || d$ub[i] < 0) "  EXCLUDES 0" else ""
      cat(sprintf("    Mbar=%4.2f   [%+.5f, %+.5f]%s\n", d$Mbar[i], d$lb[i], d$ub[i], excl))
    }
    cat("    -> breakdown Mbar = ", sprintf("%.2f", breakdown(d)), "\n", sep = "")
  }
}

all <- do.call(rbind, res)
write.csv(all, "5. output/tables/tab_honestdid_provwave.csv", row.names = FALSE)

cat("\n", strrep("=", 68), "\n", sep = "")
cat("BREAKDOWN SUMMARY (largest Mbar where the robust CI excludes zero)\n")
cat(strrep("=", 68), "\n", sep = "")
cat(sprintf("%-18s %-12s %s\n", "outcome", "sign", "breakdown Mbar"))
for (y in outcomes) {
  for (s in c("none", "positive", "negative")) {
    d <- all[all$outcome == y & all$sign == s, ]
    if (nrow(d) == 0) next
    cat(sprintf("%-18s %-12s %s\n", y, s,
                ifelse(is.na(breakdown(d)), "dies at Mbar=0", sprintf("%.2f", breakdown(d)))))
  }
}
cat("\nwritten: 5. output/tables/tab_honestdid_provwave.csv\n")
