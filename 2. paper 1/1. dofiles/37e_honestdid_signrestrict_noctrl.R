# ==============================================================================
# 37b_honestdid_signrestrict.R   (baru, 2026-09-23)
#
# MENGAPA R DAN BUKAN STATA. Paket Stata `honestdid` hanya menyediakan
# delta(rm) dan delta(sd) (lihat honestdid.ado baris 53: "Only delta(rm) and
# delta(sd) available"). Restriksi TANDA (biasDirection) dan MONOTONISITAS
# (monotonicityDirection) dari Rambachan-Roth (2023) hanya ada di paket R.
#
# Masukan : 3. temp/hd37_{b,V}_<outcome>.csv dari 37_honestdid_signrestrict.do
# Keluaran: 5. output/tables/tab_honest_signrestrict_nb2005.tex
#           3. temp/hd37n_results.csv
#
# Konvensi tanda. beta = tau + delta. biasDirection="positive" memaksa delta>=0,
# jadi tau <= beta; karena beta<0 itu MENGENCANGKAN batas atas. Restriksi ini
# TIDAK gratis dan tidak dibenarkan oleh pra-periode spesifikasi preferensi
# sendiri (tandanya campur). Karena itu KEDUA arah dijalankan dan dilaporkan.
# ==============================================================================
suppressMessages({library(HonestDiD)})

root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

NPRE <- 4L; NPOST <- 5L
GRID <- c(0, 0.25, 0.5, 0.75, 1, 1.5, 2)   # grid pelaporan; breakdown dicari bisection
TOL  <- 0.02                                # presisi breakdown
OUTF <- "3. temp/hd37n_results.csv"

read_bV <- function(y) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hd37n_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hd37n_V_%s.csv", y)))
  dimnames(V) <- NULL
  stopifnot(length(b) == NPRE + NPOST, all(dim(V) == c(NPRE + NPOST, NPRE + NPOST)))
  list(b = b, V = V)
}

# Himpunan pada SATU Mbar. Dipakai bisection supaya tidak menyolve 61 titik.
excl0 <- function(b, V, lvec, m, bias, mono) {
  args <- list(betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
               l_vec = lvec, Mbarvec = m, alpha = 0.05)
  if (!is.null(bias)) args$biasDirection <- bias
  if (!is.null(mono)) args$monotonicityDirection <- mono
  r <- try(do.call(createSensitivityResults_relativeMagnitudes, args), silent = TRUE)
  if (inherits(r, "try-error")) return(NA)
  (r$ub[1] < 0) || (r$lb[1] > 0)
}
# Mbar terbesar yang masih mengecualikan nol. Monoton dalam Mbar, jadi bisection sah.
breakdown_bisect <- function(b, V, lvec, bias, mono, hi = 2) {
  if (!isTRUE(excl0(b, V, lvec, 0, bias, mono))) return(0)
  if (isTRUE(excl0(b, V, lvec, hi, bias, mono))) return(hi)
  lo <- 0
  while (hi - lo > TOL) {
    mid <- (lo + hi) / 2
    if (isTRUE(excl0(b, V, lvec, mid, bias, mono))) lo <- mid else hi <- mid
  }
  lo
}

run_rm <- function(b, V, lvec, bias = NULL, mono = NULL) {
  args <- list(betahat = b, sigma = V,
               numPrePeriods = NPRE, numPostPeriods = NPOST,
               l_vec = lvec, Mbarvec = GRID, alpha = 0.05)
  if (!is.null(bias)) args$biasDirection <- bias
  if (!is.null(mono)) args$monotonicityDirection <- mono
  r <- try(do.call(createSensitivityResults_relativeMagnitudes, args), silent = TRUE)
  if (inherits(r, "try-error")) return(NULL)
  data.frame(Mbar = r$Mbar, lb = r$lb, ub = r$ub)
}

OUT <- list()
for (y in c("conflict_any", "conflict_gate", "conflict_warga")) {
  d <- read_bV(y)
  # dua target: (1) periode pasca pertama, (2) rata-rata lag0 dan lag1, yaitu
  # estimand yang dipertahankan Bagian 6 paper.
  for (tgt in c("first")) {
    lvec <- if (tgt == "first") basisVector(1, NPOST) else matrix(c(.5,.5,0,0,0), ncol = 1)
    specs <- list(
      list(nm = "RM (unrestricted)",           bias = NULL,       mono = NULL),
      list(nm = "RM + bias >= 0",              bias = "positive", mono = NULL),
      list(nm = "RM + bias <= 0",              bias = "negative", mono = NULL),
      list(nm = "RM + delta increasing",       bias = NULL,       mono = "increasing"),
      list(nm = "RM + delta decreasing",       bias = NULL,       mono = "decreasing")
    )
    for (s in specs) {
      df <- run_rm(d$b, d$V, lvec, s$bias, s$mono)
      if (is.null(df)) {
        cat(sprintf("  FAILED  %-14s %-6s %-22s\n", y, tgt, s$nm)); next
      }
      bd <- breakdown_bisect(d$b, d$V, lvec, s$bias, s$mono)
      g <- function(m) { i <- which.min(abs(df$Mbar - m)); sprintf("[%.3f, %.3f]", df$lb[i], df$ub[i]) }
      OUT[[length(OUT)+1]] <- data.frame(outcome = y, target = tgt, spec = s$nm,
                                         breakdown = bd, M025 = g(0.25), M050 = g(0.50), M100 = g(1.00))
      cat(sprintf("  RESULT %-14s %-6s %-22s breakdown=%-5s  M=0.25 %s  M=0.50 %s\n",
                  y, tgt, s$nm, ifelse(is.na(bd), "none", sprintf("%.2f", bd)), g(0.25), g(0.50)))
      flush.console()
      write.csv(do.call(rbind, OUT), OUTF, row.names = FALSE)
    }
  }
}

res <- do.call(rbind, OUT)
write.csv(res, "3. temp/hd37n_results.csv", row.names = FALSE)
cat("\nTersimpan: 3. temp/hd37n_results.csv  (", nrow(res), "baris )\n")
