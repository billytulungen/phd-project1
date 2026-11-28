# d17_pretrends_v3.R  (v2_fable, deviation D6, exploratory)
# Power of the pre-trend test and bias after pre-testing (Roth 2022; package pretrends 0.1.0,
# github.com/jonathandroth/pretrends, installed from source 13 Nov 2026) for the PAP v3 event study (L1, L3) and two
# dCdH cells of the D5 grid. Input: 5. output/tables/d17_input_pretrends_v3.csv (d17_input_pretrends_v3.py).
# The package's pre-test rejects when any pre-period coefficient has |t| > 1.96 (normal critical value).
# Hypothesised violations are linear in event time (waves): delta(t) = slope * (t - ref), ref = -1, with slope
#   -s50, -s80 : the falling trends that the pre-test detects with 50 / 80 percent power (sign chosen so that the
#                pre-period coefficients are positive, the direction observed: treated units falling before);
#   obs        : the linear trend through the observed coefficient at t = -2 (slope = -b(-2)).
# Output: 5. output/tables/d17_pretrends_v3.csv; log 2. log/d17_pretrends_v3.log
suppressPackageStartupMessages(library(pretrends))
V2 <- "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
sink(file.path(V2, "2. log/d17_pretrends_v3.log"), split = TRUE)
cat("# d17_pretrends_v3", format(Sys.time()), R.version.string, "pretrends", as.character(packageVersion("pretrends")),
    "tmvtnorm", as.character(packageVersion("tmvtnorm")), "mvtnorm", as.character(packageVersion("mvtnorm")), "\n")
SEED <- 20261111
ref <- -1
X <- read.csv(file.path(V2, "5. output/tables/d17_input_pretrends_v3.csv"))
out <- list()
for (s in unique(X$set)) {
  d <- X[X$set == s, ]
  d <- d[order(d$t), ]
  k <- nrow(d)
  sigma <- as.matrix(d[, paste0("V", 1:k)])
  sigma <- (sigma + t(sigma)) / 2
  beta <- d$b; tVec <- d$t
  pre <- which(tVec < ref); post <- which(tVec > ref)
  set.seed(SEED); s50 <- slope_for_power(sigma = sigma, targetPower = 0.5, tVec = tVec, referencePeriod = ref,
                                         prePeriodIndices = pre)
  set.seed(SEED); s80 <- slope_for_power(sigma = sigma, targetPower = 0.8, tVec = tVec, referencePeriod = ref,
                                         prePeriodIndices = pre)
  bm2 <- beta[tVec == -2]
  for (h in list(list(nm = "turun, daya 50%", sl = -s50), list(nm = "turun, daya 80%", sl = -s80),
                 list(nm = "tren teramati (lewat koef. t=-2)", sl = -bm2))) {
    delta <- h$sl * (tVec - ref)
    set.seed(SEED)
    r <- pretrends(betahat = beta, sigma = sigma, deltatrue = delta, tVec = tVec, referencePeriod = ref,
                   prePeriodIndices = pre, postPeriodIndices = post)
    ev <- r$df_eventplot
    for (j in post) {
      out[[length(out) + 1]] <- data.frame(
        set = s, hipotesis = h$nm, slope_pp_per_gelombang = 100 * h$sl, t = tVec[j],
        betahat_pp = 100 * beta[j], se_pp = 100 * sqrt(sigma[j, j]),
        tren_pada_t_pp = 100 * delta[j],
        rata_sesudah_lolos_pp = 100 * ev$meanAfterPretesting[ev$t == tVec[j]],
        daya = r$df_power$Power, bayes_factor = r$df_power$Bayes.Factor,
        likelihood_ratio = r$df_power$Likelihood.Ratio,
        lolos_pratren_teramati = all(abs(beta[pre] / sqrt(diag(sigma)[pre])) <= 1.96),
        n_pra = length(pre))
    }
  }
  cat(sprintf("%s: slope 50%% power = %.3f pp/wave, 80%% = %.3f pp/wave; observed pre t-stats: %s\n", s, 100 * s50,
              100 * s80, paste(round(beta[pre] / sqrt(diag(sigma)[pre]), 2), collapse = ", ")))
}
O <- do.call(rbind, out)
write.csv(O, file.path(V2, "5. output/tables/d17_pretrends_v3.csv"), row.names = FALSE)
print(format(O, digits = 3), row.names = FALSE)
cat("# done\n")
sink()
