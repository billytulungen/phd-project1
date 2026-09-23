# ==============================================================================
# 42_honest_contrast_nb2005.R   (baru, 2026-09-23)
#
# MENGAPA ADA. Naskah menyatakan kontras komposisi "does not inherit that bound"
# dan asumsinya "a weaker requirement" daripada asumsi level. Dua kalimat itu
# DINYATAKAN, tidak pernah DITUNJUKKAN: HonestDiD belum pernah dijalankan pada
# luaran terdiferensiasi. Berkas ini menjalankannya, pada spesifikasi preferensi,
# sehingga klaimnya bisa dipertahankan atau DIHAPUS berdasar bukti.
#
# Pembanding: batas level pada gate, RM breakdown 0,25-0,50 dan SD 0-0,005.
#
# Masukan : 3. temp/hdc_{b,V}_{d_tc,d_tw}.csv (41_honest_contrast_export)
# Keluaran: 3. temp/honest_contrast_results.csv
# ==============================================================================
suppressMessages({library(HonestDiD)})
root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

KEEP <- c("leadfar","lead4","lead3","lead2","lag0","lag1","lag2","lag3")
NPRE <- 4L; NPOST <- 4L
MBAR <- c(0, 0.25, 0.5, 0.75, 1)
MSD  <- c(0, 0.005, 0.010, 0.020)
LBL  <- c(d_tc = "Theft minus composite", d_tw = "Theft minus warga")
TGT  <- list(first = basisVector(1, NPOST),
             tplus1 = basisVector(2, NPOST),
             agg = matrix(rep(1/NPOST, NPOST), ncol = 1))

rows <- list()
for (y in names(LBL)) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hdc_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hdc_V_%s.csv", y))); dimnames(V) <- NULL
  names(b) <- KEEP; dimnames(V) <- list(KEEP, KEEP)
  for (tg in names(TGT)) {
    lv <- TGT[[tg]]
    o  <- constructOriginalCS(betahat = b, sigma = V, numPrePeriods = NPRE,
                              numPostPeriods = NPOST, l_vec = lv)
    rm_ <- createSensitivityResults_relativeMagnitudes(
             betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
             l_vec = lv, Mbarvec = MBAR)
    sd_ <- createSensitivityResults(
             betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
             l_vec = lv, Mvec = MSD)
    bd <- function(d, m) { ok <- d$ub < 0 | d$lb > 0
                           if (any(ok)) max(m[ok]) else NA_real_ }
    excl0_orig <- (o$ub < 0) || (o$lb > 0)
    cat(sprintf("  RESULT %-6s %-7s orig=[%+.4f,%+.4f] %s | RM breakdown %-5s | SD breakdown %-5s\n",
                y, tg, o$lb, o$ub,
                if (excl0_orig) "excl0" else "ADMITS0",
                format(bd(rm_, rm_$Mbar)), format(bd(sd_, sd_$M))))
    flush.console()
    rows[[length(rows)+1]] <- data.frame(
      outcome = LBL[[y]], target = tg, orig_lb = o$lb, orig_ub = o$ub,
      orig_excludes_zero = excl0_orig,
      rm_breakdown = bd(rm_, rm_$Mbar), sd_breakdown = bd(sd_, sd_$M))
  }
}
res <- do.call(rbind, rows)
write.csv(res, "3. temp/honest_contrast_results.csv", row.names = FALSE)
cat("\nTersimpan: 3. temp/honest_contrast_results.csv\n"); print(res)
