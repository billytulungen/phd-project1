# p11_contdid.R  (v2_fable; deviations D50, D50a)
# DiD with a continuous dose (Callaway, Goodman-Bacon & Sant'Anna 2025; contdid 0.1.2, ptetools 1.0.1).
# Dose D = market-access amplitude (ide 3 v3) of the quakes in the first interval reaching the unit; G = that wave.
# Main: ATT event study ("level"), not-yet-treated controls, B-spline degree 1, no knots.
#   contdid ignores clustervars and base_period (D50a): inference = kabupaten cluster bootstrap (199 draws, own code);
#   pre-period coefficients are consecutive-period differences, converted to levels relative to e = -1.
# Also: never-treated controls (event study, point + cluster bootstrap); dose aggregation ATT(d)/ACRT where the
#   package computes it (package SEs, unit-level, reported as such).
# Input : 4. cleandata/p11_contdid_B{05,08,11}.csv   Output: 5. output/tables/p11/*.csv, 5. output/figures/p11_*.pdf/png
# Log   : 2. log/p11_contdid.log
suppressPackageStartupMessages({library(contdid); library(parallel)})
V2 <- "/Users/billytulungen/PhD Project/2. paper 1/v2_fable"
dir.create(file.path(V2, "5. output/tables/p11"), showWarnings = FALSE)
zz <- file(file.path(V2, "2. log/p11_contdid.log"), open = "wt"); sink(zz, split = TRUE)
cat("p11_contdid.R", format(Sys.time()), R.version.string, "contdid", as.character(packageVersion("contdid")), "\n")
NB <- 199; NCORE <- 6; SEED <- 20261116

es_levels <- function(df, cg) {
  r <- suppressWarnings(cont_did(yname = "y", tname = "t", idname = "uid", dname = "D", gname = "G", data = df,
         target_parameter = "level", aggregation = "eventstudy", treatment_type = "continuous", control_group = cg,
         degree = 1, num_knots = 0, bstrap = FALSE))
  e <- r$event_study$egt; d <- r$event_study$att.egt
  lv <- setNames(rep(NA_real_, length(e)), e)
  post <- e >= 0; lv[post] <- d[post]
  lv[as.character(-1)] <- 0
  pre <- sort(e[e < -1], decreasing = TRUE)                     # -2, -3, ...
  for (k in pre) lv[as.character(k)] <- lv[as.character(k + 1)] - d[e == k + 1]
  c(lv, overall = r$overall_att$overall.att)
}

boot_cluster <- function(df, cg, b) {
  set.seed(SEED + b)
  ks <- unique(df$kabn); pick <- sample(ks, length(ks), replace = TRUE)
  parts <- lapply(seq_along(pick), function(j) { x <- df[df$kabn == pick[j], ]; x$uid <- x$uid * 1000 + j; x })
  d <- do.call(rbind, parts)
  out <- tryCatch(es_levels(d, cg), error = function(e) NULL)
  out
}

ES <- list(); DOSE <- list()
for (s in c("B05", "B08", "B11")) {
  df <- read.csv(file.path(V2, sprintf("4. cleandata/p11_contdid_%s.csv", s)))
  cat("\n==========", s, ": units", length(unique(df$uid)), "kabupaten", length(unique(df$kabn)), "\n")
  print(table(G = df$G[df$t == 1]))
  for (cg in c("notyettreated", "nevertreated")) {
    est <- es_levels(df, cg)
    t0 <- Sys.time()
    bs <- mclapply(1:NB, function(b) boot_cluster(df, cg, b), mc.cores = NCORE)
    ok <- !vapply(bs, is.null, TRUE)
    nm <- names(est)
    B <- do.call(rbind, lapply(bs[ok], function(x) x[nm]))
    se <- apply(B, 2, sd, na.rm = TRUE)
    cat(sprintf("%s %s: bootstrap draws ok %d/%d (%.1f min)\n", s, cg, sum(ok), NB,
                as.numeric(difftime(Sys.time(), t0, units = "mins"))))
    tab <- data.frame(set = s, control = cg, e = nm, b = est, se = se, lo = est - 1.96 * se, hi = est + 1.96 * se,
                      n_boot = sum(ok))
    print(tab, digits = 3, row.names = FALSE)
    ES[[length(ES) + 1]] <- tab
    # joint pre-trend Wald test on the leads (levels at e <= -2) with the bootstrap covariance
    pe <- nm[suppressWarnings(as.numeric(nm)) <= -2 & !is.na(suppressWarnings(as.numeric(nm)))]
    if (length(pe) > 0) {
      V <- cov(B[, pe, drop = FALSE], use = "complete.obs"); bb <- est[pe]
      W <- as.numeric(t(bb) %*% solve(V) %*% bb)
      cat(sprintf("joint lead test (%s): chi2(%d) = %.2f, p = %.3f\n", paste(pe, collapse = ","), length(pe), W,
                  pchisq(W, length(pe), lower.tail = FALSE)))
    }
  }
  for (dg in c(1, 3)) {
    r <- tryCatch(suppressWarnings(cont_did(yname = "y", tname = "t", idname = "uid", dname = "D", gname = "G",
           data = df, target_parameter = "level", aggregation = "dose", treatment_type = "continuous",
           control_group = "notyettreated", degree = dg, num_knots = 0, biters = 1000, cband = TRUE)),
           error = function(e) { cat("dose aggregation", s, "degree", dg, "FAILED:", conditionMessage(e), "\n"); NULL })
    if (!is.null(r)) {
      cat("\n-- dose aggregation", s, "degree", dg, "(package SEs, unit-level)\n"); print(summary(r))
      DOSE[[length(DOSE) + 1]] <- data.frame(set = s, degree = dg, dose = r$dose, att_d = r$att.d, se_att_d = r$att.d_se,
                                             acrt_d = r$acrt.d, se_acrt_d = r$acrt.d_se,
                                             att_overall = r$overall_att, acrt_overall = r$overall_acrt)
    }
  }
}
E <- do.call(rbind, ES)
write.csv(E, file.path(V2, "5. output/tables/p11/p11_eventstudy.csv"), row.names = FALSE)
if (length(DOSE)) write.csv(do.call(rbind, DOSE), file.path(V2, "5. output/tables/p11/p11_dose.csv"), row.names = FALSE)
sink(); close(zz)
