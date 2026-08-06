#!/usr/bin/env Rscript
# zzv_r_verify_main.R
# Independent R verification of Paper 1 headline numbers (2026-08-06 audit).
# Items: panel dims (1,2), TWFE m0/m0c (3,4), SNPK (12,13).
# Method: manual demeaning (FWL) + hand-computed cluster-robust SEs.
# NO fixest/lfe/plm used. Read-only on production data; writes nothing.

suppressMessages({
  library(haven)
  library(data.table)
})

root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

cat("==== zzv_r_verify_main.R ", format(Sys.time()), "====\n\n")

## ---------- helper: cluster-robust SE via FWL residualized design ----------
# X: matrix of regressors AFTER demeaning (full design incl. controls/dummies)
# y: demeaned outcome; cl: cluster id; K_adj: params counted in dof (reghdfe style:
# absorbed FE nested in cluster excluded, non-nested absorbed FE included)
cluster_ols <- function(y, X, cl, K_adj) {
  XtX <- crossprod(X)
  XtXinv <- solve(XtX)
  beta <- XtXinv %*% crossprod(X, y)
  e <- as.vector(y - X %*% beta)
  N <- length(y)
  # cluster sums of X_i * e_i
  Xe <- X * e
  cs <- rowsum(Xe, group = cl)
  meat <- crossprod(as.matrix(cs))
  G <- nrow(cs)
  q <- (G / (G - 1)) * ((N - 1) / (N - K_adj))
  V <- q * XtXinv %*% meat %*% XtXinv
  list(beta = as.vector(beta), se = sqrt(diag(V)), N = N, G = G)
}

## ================= ITEM 1: podes_mmi_p2005_b2005.dta =================
cat("---- ITEM 1: podes_mmi_p2005_b2005.dta ----\n")
meta1 <- read_dta("4. cleandata/podes_mmi_p2005_b2005.dta", n_max = 0)
cat("  columns:", ncol(meta1), "\n")
keycols <- intersect(c("id_parent_2005", "village_code", "year_podes", "in_sample"),
                     names(meta1))
d1 <- as.data.table(read_dta("4. cleandata/podes_mmi_p2005_b2005.dta",
                             col_select = all_of(keycols)))
cat("  rows           :", nrow(d1), "\n")
if ("id_parent_2005" %in% names(d1)) {
  cat("  unique id_parent_2005:", uniqueN(d1$id_parent_2005), "\n")
}
if ("village_code" %in% names(d1)) {
  cat("  unique village_code  :", uniqueN(d1$village_code), "\n")
}
cat("  unique year_podes    :", uniqueN(d1$year_podes), " -> ",
    paste(sort(unique(d1$year_podes)), collapse = " "), "\n")
cat("  in_sample==1   :", sum(d1$in_sample == 1, na.rm = TRUE), "\n")
kv <- if ("id_parent_2005" %in% names(d1)) "id_parent_2005" else "village_code"
dup <- nrow(d1) - uniqueN(d1, by = c(kv, "year_podes"))
cat("  duplicate (", kv, ", year_podes) rows:", dup, "\n")
bal <- d1[, .N, by = kv][, table(N)]
cat("  balance: rows-per-unit distribution:\n")
print(bal)
rm(d1); invisible(gc())

## ================= ITEM 2 + 3 + 4: analysis_panel_nb2005.dta =================
cat("\n---- ITEM 2: analysis_panel_nb2005.dta ----\n")
meta2 <- read_dta("4. cleandata/analysis_panel_nb2005.dta", n_max = 0)
cat("  columns:", ncol(meta2), "\n")
bxw <- grep("^bxw_", names(meta2), value = TRUE)
cat("  n bxw_* controls in file:", length(bxw), "\n")
sel <- c("village_code", "year_podes", "id_parent_2003", "in_sample",
         "conflict_any", "conflict_warga", "conflict_suku", bxw)
d2 <- as.data.table(read_dta("4. cleandata/analysis_panel_nb2005.dta",
                             col_select = all_of(sel)))
cat("  rows                :", nrow(d2), "\n")
cat("  unique village_code :", uniqueN(d2$village_code), "\n")
cat("  mean conflict_any   :", sprintf("%.7f", mean(d2$conflict_any, na.rm = TRUE)),
    " (missing:", sum(is.na(d2$conflict_any)), ")\n")
cat("  all in_sample==1?   :", all(d2$in_sample == 1, na.rm = TRUE), "\n")

## ---- build D_treat exactly as 06_analysis_main_windowed_nb2005.do ----
d2 <- d2[in_sample == 1]
wave_map <- c("2005" = 2, "2008" = 3, "2011" = 4, "2014" = 5,
              "2018" = 6, "2021" = 7, "2024" = 8)
d2[, wave_num := wave_map[as.character(year_podes)]]
fe <- as.data.table(read_dta("3. temp/firstexp_windowed_nb2005.dta"))
cat("\n  firstexp file rows:", nrow(fe), " cols:", paste(names(fe), collapse = ","), "\n")
fe <- fe[, .(id_parent_2003, g_wave)]
d2 <- merge(d2, fe, by = "id_parent_2003", all.x = TRUE)
d2[is.na(g_wave), g_wave := 0]
d2[, D_treat := as.integer(wave_num >= g_wave & g_wave > 0)]
cat("  D_treat==1 rows:", sum(d2$D_treat), "\n")

## ---- ITEM 3: m0 (no controls) ----
cat("\n---- ITEM 3: TWFE m0 conflict_any ~ D_treat | village + wave ----\n")
m0 <- d2[!is.na(conflict_any)]
# two-way demeaning: balanced check
stopifnot(nrow(m0) == uniqueN(m0$village_code) * 7)
m0[, `:=`(ybar_i = mean(conflict_any), xbar_i = mean(D_treat)), by = village_code]
m0[, `:=`(ybar_t = mean(conflict_any), xbar_t = mean(D_treat)), by = wave_num]
ybb <- mean(m0$conflict_any); xbb <- mean(m0$D_treat)
yt <- m0$conflict_any - m0$ybar_i - m0$ybar_t + ybb
xt <- m0$D_treat - m0$xbar_i - m0$xbar_t + xbb
r0 <- cluster_ols(yt, matrix(xt, ncol = 1), m0$village_code, K_adj = 8)
cat(sprintf("  R : D_treat = %.7f  (SE %.7f)  N=%d  clusters=%d\n",
            r0$beta[1], r0$se[1], r0$N, r0$G))
cat("  Stata: D_treat = -0.0186348 (0.0031610) N=303457\n")

## ---- ITEM 4: m0c (42 bxw controls) ----
cat("\n---- ITEM 4: TWFE m0c with 42 bxw_* controls ----\n")
cc <- complete.cases(d2[, c("conflict_any", bxw), with = FALSE])
mc <- d2[cc]
cat("  complete-case N:", nrow(mc), " (Stata: 292712)\n")
# FWL: demean everything by village (exact), add wave dummies (also demeaned)
wv <- sort(unique(mc$wave_num))[-1]           # drop first wave as base
for (w in wv) mc[, paste0("wd_", w) := as.integer(wave_num == w)]
vars <- c("conflict_any", "D_treat", bxw, paste0("wd_", wv))
M <- as.matrix(mc[, ..vars])
M <- M - rowsum(M, mc$village_code)[as.character(mc$village_code), ] /
        as.vector(table(mc$village_code)[as.character(mc$village_code)])
y <- M[, 1]; X <- M[, -1, drop = FALSE]
Kadj <- 1 + length(bxw) + length(wv) + 1      # D_treat + controls + wave dummies + cons
rc <- cluster_ols(y, X, mc$village_code, K_adj = Kadj)
cat(sprintf("  R : D_treat = %.7f  (SE %.7f)  N=%d  clusters=%d\n",
            rc$beta[1], rc$se[1], rc$N, rc$G))
cat("  Stata: D_treat = -0.0202359 (0.0032841) N=292712\n")

## conflict_ws base-rate check (waves 3-8) used by item 9
d2[, conflict_ws := ifelse(is.na(conflict_warga), NA_integer_,
                     as.integer(conflict_warga == 1 | conflict_suku == 1))]
cat("\n  base rate conflict_ws (waves 3-8):",
    sprintf("%.5f", mean(d2[wave_num >= 3]$conflict_ws, na.rm = TRUE)),
    " (Stata: 0.01624)\n")
rm(m0, mc, M, d2); invisible(gc())

## ================= ITEMS 12-13: SNPK =================
cat("\n---- ITEMS 12-13: SNPK kabupaten x year ----\n")
s <- fread("3. temp/snpk_panel_kab_2005_2014.csv")
cat("  raw rows:", nrow(s), "\n")
# replicate 08_snpk_analysis.do construction
s <- s[!(!is.na(g_year) & g_year < 2005)]                 # drop always-treated
s[, g_valid := !is.na(g_year) & g_year >= 2005 & g_year <= 2014]
s[, g_use := ifelse(g_valid, g_year, 0)]
s[, D_treat := as.integer(year >= g_use & g_use > 0)]
cat("  rows after drop:", nrow(s), " kabupaten:", uniqueN(s$kab2003), "\n")

snpk_reg <- function(dv) {
  dd <- s[!is.na(get(dv))]
  yrs <- sort(unique(dd$year))[-1]
  for (yy in yrs) dd[, paste0("yd_", yy) := as.integer(year == yy)]
  vars <- c(dv, "D_treat", paste0("yd_", yrs))
  M <- as.matrix(dd[, ..vars])
  # demean by kabupaten (exact projection of kab FE)
  M <- M - rowsum(M, dd$kab2003)[as.character(dd$kab2003), ] /
          as.vector(table(dd$kab2003)[as.character(dd$kab2003)])
  y <- M[, 1]; X <- M[, -1, drop = FALSE]
  Kadj <- 1 + length(yrs) + 1
  r <- cluster_ols(y, X, dd$kab2003, K_adj = Kadj)
  cat(sprintf("  R : %s D_treat = %.7f (SE %.7f) t=%.2f N=%d clusters=%d\n",
              dv, r$beta[1], r$se[1], r$beta[1] / r$se[1], r$N, r$G))
}
snpk_reg("d_identitas")
cat("  Stata: d_identitas D_treat = -0.0817954 (0.0239015) t=-3.42 N=2530\n")
snpk_reg("d_mainhakim")
cat("  Stata: d_mainhakim D_treat = -0.0049871 (0.0344981) t=-0.14 N=2530\n")

cat("\n==== DONE ", format(Sys.time()), "====\n")
