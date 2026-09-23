# ==============================================================================
# 42b_honest_contrast_refine.R   (baru, 2026-09-23)
#
# MENGAPA ADA. 42 memakai grid Mbar kasar (0, 0.25, ...), sehingga "breakdown 0"
# sebenarnya berarti "di suatu tempat di (0, 0.25)". Itu tidak cukup untuk
# membandingkan kontras dengan level secara jujur, karena Mbar DISKALAKAN oleh
# deviasi pra-perlakuan outcome-nya sendiri: yardstick kontras 0.0358 lawan
# yardstick gate 0.0137, jadi Mbar yang sama berarti pelanggaran absolut yang
# JAUH berbeda. Naskah sendiri membuat poin ini di Lampiran E untuk perbandingan
# SA-vs-CS; poin yang sama berlaku di sini.
#
# Berkas ini mencari breakdown lewat bisection lalu mengubahnya ke DEVIASI
# ABSOLUT yang diizinkan, satu-satunya skala yang bisa dibandingkan.
# ==============================================================================
suppressMessages({library(HonestDiD)})
root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)
KEEP <- c("leadfar","lead4","lead3","lead2","lag0","lag1","lag2","lag3")
NPRE <- 4L; NPOST <- 4L; TOL <- 0.01

yard <- function(b) max(abs(diff(c(b[1:NPRE], 0))))
excl <- function(b, V, lv, m) {
  r <- try(createSensitivityResults_relativeMagnitudes(
        betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
        l_vec = lv, Mbarvec = m), silent = TRUE)
  if (inherits(r, "try-error")) return(NA)
  (r$ub[1] < 0) || (r$lb[1] > 0)
}
bisect <- function(b, V, lv, hi = 1) {
  if (!isTRUE(excl(b, V, lv, 0))) return(NA_real_)
  if (isTRUE(excl(b, V, lv, hi))) return(hi)
  lo <- 0
  while (hi - lo > TOL) { mid <- (lo + hi)/2
    if (isTRUE(excl(b, V, lv, mid))) lo <- mid else hi <- mid }
  lo
}
TGT <- list(tplus1 = basisVector(2, NPOST), agg = matrix(rep(1/NPOST, NPOST), ncol = 1))
for (y in c("d_tc","d_tw")) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hdc_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hdc_V_%s.csv", y))); dimnames(V) <- NULL
  Y <- yard(b)
  for (tg in names(TGT)) {
    m <- bisect(b, V, TGT[[tg]])
    cat(sprintf("  RESULT %-5s %-7s yardstick=%.5f  breakdown Mbar=%-6s  absolut=%-8s\n",
                y, tg, Y, ifelse(is.na(m),"none",sprintf("%.2f",m)),
                ifelse(is.na(m),"none",sprintf("%.5f", m*Y))))
    flush.console()
  }
}
cat("\nPembanding gate: yardstick 0.01365, breakdown Mbar 0.25-0.50, absolut 0.00341-0.00683\n")
