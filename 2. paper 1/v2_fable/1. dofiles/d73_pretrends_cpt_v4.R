# d73_pretrends_cpt_v4.R  (v2_fable, deviation D42/D42a, logged before the run)
# Power of the pre-test (Roth 2022; package pretrends) for the PRIMARY conditional estimator (dCdH-X, cohorts
# 2014-2021, event time -3, -2, 0, 1; jackknife covariance scaled to t16, in pp). Linear violations
# delta(t) = slope * (t - ref), ref = -1: slopes detected with 50% and 80% power and the implied bias at l = 0, 1.
# Output: 5. output/tables/d73_pretrends_cpt_v4.csv; log 2. log/d73_pretrends_cpt_v4.log
suppressPackageStartupMessages(library(pretrends))
V2 <- "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
sink(file.path(V2, "2. log/d73_pretrends_cpt_v4.log"), split = TRUE)
cat("# d73_pretrends_cpt_v4", format(Sys.time()), R.version.string, "pretrends",
    as.character(packageVersion("pretrends")), "\n")
set.seed(20261116)
x <- read.csv(file.path(V2, "5. output/tables/d73_bV_pretrends_cpt_v4.csv"))
x <- x[order(x$t), ]
sigma <- as.matrix(x[, paste0("V", 1:4)]); sigma <- (sigma + t(sigma)) / 2
beta <- x$b; tVec <- x$t; ref <- -1
pre <- which(tVec < ref); post <- which(tVec > ref)
out <- list()
for (pw in c(0.5, 0.8)) {
  s <- slope_for_power(sigma = sigma, targetPower = pw, tVec = tVec, referencePeriod = ref, prePeriodIndices = pre)
  for (j in post) out[[length(out) + 1]] <- data.frame(daya = pw, slope_pp_per_gelombang = s, t = tVec[j],
    bias_pada_t_pp = s * (tVec[j] - ref), betahat_pp = beta[j], se_pp = sqrt(sigma[j, j]),
    t_pra = paste(round(beta[pre] / sqrt(diag(sigma)[pre]), 2), collapse = ", "))
}
O <- do.call(rbind, out)
write.csv(O, file.path(V2, "5. output/tables/d73_pretrends_cpt_v4.csv"), row.names = FALSE)
print(format(O, digits = 3), row.names = FALSE)
cat("# done\n")
sink()
