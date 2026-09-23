# ==============================================================================
# 37c_honestdid_refine_ceiling.R   (baru, 2026-09-23)
#
# MENGAPA ADA. 37b mencari breakdown dengan bisection pada selang [0, 2]. Kalau
# himpunan teridentifikasi MASIH mengecualikan nol di Mbar = 2, fungsi itu
# mengembalikan 2, yaitu PLAFON pencarian, bukan nilai breakdown. Melaporkan
# "breakdown = 2" untuk baris seperti itu akan MENGECILKAN kekuatan restriksi.
#
# Do-file ini mengambil baris yang menabrak plafon lalu mencari breakdown yang
# sebenarnya: gandakan plafon sampai himpunan memuat nol (atau sampai MAXHI),
# baru bisection. Kalau di MAXHI pun masih mengecualikan nol, hasilnya dilaporkan
# sebagai ">= MAXHI", bukan sebagai angka.
#
# Masukan : 3. temp/hd37n_results.csv
# Keluaran: 3. temp/hd37n_refined.csv
# ==============================================================================
suppressMessages({library(HonestDiD)})
root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

NPRE <- 4L; NPOST <- 5L; TOL <- 0.02; MAXHI <- 64

read_bV <- function(y) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hd37n_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hd37n_V_%s.csv", y))); dimnames(V) <- NULL
  list(b = b, V = V)
}
excl0 <- function(b, V, lvec, m, bias, mono) {
  args <- list(betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
               l_vec = lvec, Mbarvec = m, alpha = 0.05)
  if (!is.na(bias) && nzchar(bias)) args$biasDirection <- bias
  if (!is.na(mono) && nzchar(mono)) args$monotonicityDirection <- mono
  r <- try(do.call(createSensitivityResults_relativeMagnitudes, args), silent = TRUE)
  if (inherits(r, "try-error")) return(NA)
  list(ok = (r$ub[1] < 0) || (r$lb[1] > 0), lb = r$lb[1], ub = r$ub[1])
}
spec_map <- function(nm) {
  if (nm == "RM + bias >= 0")        return(c("positive", ""))
  if (nm == "RM + bias <= 0")        return(c("negative", ""))
  if (nm == "RM + delta increasing") return(c("", "increasing"))
  if (nm == "RM + delta decreasing") return(c("", "decreasing"))
  c("", "")
}

res <- read.csv("3. temp/hd37n_results.csv", stringsAsFactors = FALSE)
capped <- res[!is.na(res$breakdown) & res$breakdown >= 2 - 1e-9, ]
cat("baris menabrak plafon 2:", nrow(capped), "\n"); flush.console()
if (nrow(capped) == 0) { cat("tidak ada yang perlu dinaikkan plafonnya\n"); quit(save="no") }

OUT <- list()
for (i in seq_len(nrow(capped))) {
  y <- capped$outcome[i]; nm <- capped$spec[i]
  bm <- spec_map(nm); bias <- bm[1]; mono <- bm[2]
  d <- read_bV(y); lvec <- basisVector(1, NPOST)
  hi <- 2
  repeat {
    e <- excl0(d$b, d$V, lvec, hi, bias, mono)
    if (!isTRUE(e$ok)) break
    if (hi >= MAXHI) break
    hi <- hi * 2
    cat(sprintf("   ...%s / %s: masih mengecualikan nol, naikkan plafon ke %g\n", y, nm, hi)); flush.console()
  }
  e_hi <- excl0(d$b, d$V, lvec, hi, bias, mono)
  if (isTRUE(e_hi$ok) && hi >= MAXHI) {
    bd <- NA; lbl <- sprintf(">= %g", MAXHI)
  } else {
    lo <- hi / 2
    while (hi - lo > TOL) {
      mid <- (lo + hi) / 2
      if (isTRUE(excl0(d$b, d$V, lvec, mid, bias, mono)$ok)) lo <- mid else hi <- mid
    }
    bd <- lo; lbl <- sprintf("%.2f", lo)
  }
  OUT[[length(OUT)+1]] <- data.frame(outcome = y, spec = nm, breakdown_refined = bd, label = lbl)
  cat(sprintf("  REFINED %-15s %-22s breakdown = %s\n", y, nm, lbl)); flush.console()
  write.csv(do.call(rbind, OUT), "3. temp/hd37n_refined.csv", row.names = FALSE)
}
cat("\nTersimpan: 3. temp/hd37n_refined.csv\n")
