#!/usr/bin/env Rscript
# zzv_r_verify_csdid_ws.R
# Independent R replication of item 9: CS(2021) on conflict_ws, waves 3-8,
# csdid method(dripw) notyet long2 with 7 b0_* level controls.
# Implements Sant'Anna-Zhao (2020) improved DR from scratch:
#   pscore by inverse probability tilting (IPT, Graham-Pinto-Egel),
#   outcome regression by odds-weighted WLS among controls.
# SE via village cluster bootstrap (independent of csdid's IF machinery).
# NO fixest/lfe/plm/did/drdid packages used. Writes nothing.

suppressMessages({ library(haven); library(data.table) })
root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)
cat("==== zzv_r_verify_csdid_ws.R ", format(Sys.time()), "====\n\n")

b0 <- c("b0_any_hh_elec", "b0_rd_asph", "b0_internet", "b0_police",
        "b0_pusk_avail", "b0_n_schl_prm", "b0_dist_district_cap")
sel <- c("village_code", "year_podes", "id_parent_2003", "in_sample",
         "conflict_warga", "conflict_suku", b0)
d <- as.data.table(read_dta("4. cleandata/analysis_panel_nb2005.dta",
                            col_select = all_of(sel)))
d <- d[in_sample == 1]
wave_map <- c("2005"=2,"2008"=3,"2011"=4,"2014"=5,"2018"=6,"2021"=7,"2024"=8)
d[, wave_num := wave_map[as.character(year_podes)]]
fe <- as.data.table(read_dta("3. temp/firstexp_windowed_nb2005.dta"))[, .(id_parent_2003, g_wave)]
d <- merge(d, fe, by = "id_parent_2003", all.x = TRUE)
d[, conflict_ws := ifelse(is.na(conflict_warga), NA_integer_,
                    as.integer(conflict_warga == 1 | conflict_suku == 1))]
d <- d[wave_num != 2]
d[, g := fifelse(is.na(g_wave) | g_wave == 2, 0, as.numeric(g_wave))]

## csdid estimation sample: balanced in waves 3-8 with complete outcome+controls;
## "always treated" (g==3) ignored
ok <- d[, .(nw = sum(!is.na(conflict_ws)),
            ccx = all(!is.na(.SD))), by = village_code, .SDcols = b0]
keep_v <- ok[nw == 6 & ccx == TRUE, village_code]
d <- d[village_code %in% keep_v]
gv <- d[, .(g = first(g)), by = village_code]
cat("  balanced complete-case villages (before dropping g=3):", nrow(gv), "\n")
cat("  cohort counts:\n"); print(gv[, .N, keyby = g])
d <- d[g != 3]
cat("  after dropping always-treated g=3: villages =", uniqueN(d$village_code),
    "  obs =", nrow(d), " (csdid e(N) = 246258)\n\n")

## wide matrices
W <- dcast(d, village_code + g ~ wave_num, value.var = "conflict_ws")
setnames(W, as.character(3:8), paste0("y", 3:8))
Xdt <- unique(d[, c("village_code", b0), with = FALSE], by = "village_code")
W <- merge(W, Xdt, by = "village_code")
setkey(W, village_code)
Y <- as.matrix(W[, paste0("y", 3:8), with = FALSE])   # cols 1..6 = waves 3..8
X <- cbind(1, as.matrix(W[, ..b0]))
gvec <- W$g
NV <- nrow(W)

## ---- Sant'Anna-Zhao improved DR for one 2x2 cell ----
# tre: logical treated; con: logical control; dy: long difference
dripw_cell <- function(dy, tre, con, Xm) {
  idx <- tre | con
  Xc <- Xm[idx, , drop = FALSE]; Gc <- as.numeric(tre[idx]); dyc <- dy[idx]
  # start from logit MLE
  b <- tryCatch(
    suppressWarnings(glm.fit(Xc, Gc, family = binomial())$coefficients),
    error = function(e) rep(0, ncol(Xc)))
  b[is.na(b)] <- 0
  ctrl <- Gc == 0
  Xctrl <- Xc[ctrl, , drop = FALSE]
  tgt <- colSums(Xc[Gc == 1, , drop = FALSE])
  # IPT Newton: solve sum_ctrl exp(Xb) X = sum_treated X
  for (it in 1:100) {
    eta <- pmin(as.vector(Xctrl %*% b), 30)
    w <- exp(eta)
    Fv <- colSums(Xctrl * w) - tgt
    if (max(abs(Fv)) < 1e-8 * max(1, max(abs(tgt)))) break
    J <- crossprod(Xctrl * sqrt(w))          # sum w x x'
    step <- tryCatch(solve(J, Fv), error = function(e) NULL)
    if (is.null(step)) break
    b <- b - step
  }
  eta <- pmin(as.vector(Xctrl %*% b), 30)
  odds <- exp(eta)
  # OR: WLS among controls with weights odds
  sw <- sqrt(odds)
  gam <- tryCatch(
    solve(crossprod(Xctrl * sw), crossprod(Xctrl * sw, dyc[ctrl] * sw)),
    error = function(e) matrix(0, ncol(Xc), 1))
  mu <- as.vector(Xc %*% gam)
  att <- mean(dyc[Gc == 1] - mu[Gc == 1]) -
         sum(odds * (dyc[ctrl] - mu[ctrl])) / sum(odds)
  att
}

## ---- all ATT(g,t) for one (possibly resampled) index set ----
compute_all <- function(ii) {
  Yb <- Y[ii, , drop = FALSE]; Xb <- X[ii, , drop = FALSE]; gb <- gvec[ii]
  post <- list(); pre <- list()
  ng <- sapply(4:8, function(g) sum(gb == g)); names(ng) <- 4:8
  for (g in 4:8) {
    base <- g - 1 - 2            # column index of wave g-1 (wave w -> col w-2)
    tre_g <- gb == g
    for (t in g:8) {
      dy <- Yb[, t - 2] - Yb[, base]
      con <- gb == 0 | gb > t
      post[[paste0("g", g, "_t", t)]] <- dripw_cell(dy, tre_g, con, Xb)
    }
    if (g >= 5) for (t in 3:(g - 2)) {
      # long2 pre cell: compare period t with base g-1, control = not yet at g-1
      dy <- Yb[, base] - Yb[, t - 2]
      con <- gb == 0 | gb > (g - 1)
      pre[[paste0("g", g, "_t", t)]] <- dripw_cell(dy, tre_g, con, Xb)
    }
  }
  postv <- unlist(post); prev <- unlist(pre)
  # simple aggregation: each post cell weighted by cohort size
  wts <- ng[as.character(sub("g(\\d)_t\\d", "\\1", names(postv)))]
  att_simple <- sum(wts * postv) / sum(wts)
  list(att = att_simple, post = postv, pre = prev)
}

cat("---- point estimates (full sample) ----\n")
t0 <- Sys.time()
full <- compute_all(seq_len(NV))
cat("  ATT(g,t) post cells:\n")
print(round(full$post, 7))
cat("  ATT(g,t) pre cells (long2, sign = y_{g-1} - y_t):\n")
print(round(full$pre, 7))
cat(sprintf("\n  R simple ATT = %.6f   (Stata csdid: -0.008910)\n", full$att))
cat("  elapsed:", round(difftime(Sys.time(), t0, units = "secs"), 1), "s\n\n")

## ---- village cluster bootstrap ----
B <- 150
set.seed(42)
cat("---- cluster bootstrap, B =", B, "----\n")
t0 <- Sys.time()
atts <- numeric(B)
prem <- matrix(NA_real_, B, length(full$pre))
for (bb in 1:B) {
  ii <- sample.int(NV, NV, replace = TRUE)
  r <- compute_all(ii)
  atts[bb] <- r$att
  prem[bb, ] <- r$pre
}
cat("  elapsed:", round(difftime(Sys.time(), t0, units = "mins"), 1), "min\n")
cat(sprintf("  bootstrap SE of simple ATT = %.6f   (Stata IF-based: 0.004411)\n",
            sd(atts)))
cat(sprintf("  bootstrap p (normal approx) = %.4f   (Stata: 0.0434)\n",
            2 * pnorm(-abs(full$att / sd(atts)))))
## approximate joint pre-trend Wald from bootstrap covariance (10 cells)
Vp <- cov(prem)
wald <- tryCatch(as.numeric(t(full$pre) %*% solve(Vp, full$pre)),
                 error = function(e) NA)
cat(sprintf("  approx joint Wald on 10 pre cells = %.2f  (chi2(10) crit .05 = 18.31; Stata: 14.55 p=0.149)\n",
            wald))
cat("  NOTE: bootstrap-based Wald with B=150 is indicative only.\n")
cat("\n==== DONE ", format(Sys.time()), "====\n")
