# d26_pretrends_utama_v3.R  (v2_fable, deviation D9(b), logged before the run)
# Power of the pre-trend test (Roth 2022; package pretrends) for the A1 main specification: dCdH, province x wave
# comparison, KRB class 3-4, MMI >= VI. b and jackknife V of (placebo 2, placebo 1, effect 1, effect 2) = event time
# (-3, -2, 0, 1) from d24_spesifikasi_utama_v3.py; design fe and ab; overlap rule 0 and 30.
# Linear violations delta(t) = slope * (t - ref), ref = -1: slopes giving 50% and 80% power of the pre-test
# (|t| > 1.96 on any pre coefficient), and the size of the implied bias at l = 0 and l = 1.
# Output: 5. output/tables/d26_pretrends_utama_v3.csv; log 2. log/d26_pretrends_utama_v3.log
suppressPackageStartupMessages(library(pretrends))
V2 <- "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
sink(file.path(V2, "2. log/d26_pretrends_utama_v3.log"), split = TRUE)
cat("# d26_pretrends_utama_v3", format(Sys.time()), R.version.string, "pretrends",
    as.character(packageVersion("pretrends")), "\n")
SEED <- 20261114
ref <- -1
X <- read.csv(file.path(V2, "5. output/tables/d24_bV_dcdh_P_v3.csv"))
out <- list()
for (d in c("fe", "ab")) for (o in c(0, 30)) {
  x <- X[X$desain == d & X$aturan_overlap == o, ]
  x <- x[order(x$t), ]
  sigma <- as.matrix(x[, paste0("V", 1:4)]); sigma <- (sigma + t(sigma)) / 2
  beta <- x$b; tVec <- x$t
  pre <- which(tVec < ref); post <- which(tVec > ref)
  for (pw in c(0.5, 0.8)) {
    set.seed(SEED)
    s <- slope_for_power(sigma = sigma, targetPower = pw, tVec = tVec, referencePeriod = ref,
                         prePeriodIndices = pre)
    for (j in post) {
      out[[length(out) + 1]] <- data.frame(desain = d, aturan_overlap = o, daya = pw,
        slope_pp_per_gelombang = 100 * s, t = tVec[j], bias_pada_t_pp = 100 * s * (tVec[j] - ref),
        betahat_pp = 100 * beta[j], se_pp = 100 * sqrt(sigma[j, j]),
        t_pra = paste(round(beta[pre] / sqrt(diag(sigma)[pre]), 2), collapse = ", "))
    }
  }
}
O <- do.call(rbind, out)
write.csv(O, file.path(V2, "5. output/tables/d26_pretrends_utama_v3.csv"), row.names = FALSE)
print(format(O, digits = 3), row.names = FALSE)
cat("# done\n")
sink()
