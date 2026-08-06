################################################################################
# zz_verify_tierA_rebuild.R
# Independent R verification of the 2026-08-06 Tier-A rebuild.
#
# The point is independence: this script never reads Stata's diff output. It goes
# back to the .dta files with haven and recomputes panel structure from scratch,
# so agreement with zz_diff_tierA_rebuild.do is evidence, not tautology. It also
# checks things Stata's diff does not: key uniqueness, duplicate rows, and whether
# the panel is genuinely balanced rather than merely rectangular.
#
# Output: 5. output/tables/tierA_rebuild_R_verify_20260806.csv
# Run:    Rscript "1. dofiles/diagnostics/zz_verify_tierA_rebuild.R"
################################################################################

suppressPackageStartupMessages({
  library(haven)
  library(data.table)
})

root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)
base_cd <- "4. cleandata/_baseline_20260806"
out_csv <- "5. output/tables/tierA_rebuild_R_verify_20260806.csv"

targets <- list(
  list(label = "podes_mmi_native_b2005",
       new = "4. cleandata/podes_mmi_native_b2005.dta",
       old = file.path(base_cd, "podes_mmi_native_b2005.dta")),
  list(label = "podes_mmi_p2005_b2005",
       new = "4. cleandata/podes_mmi_p2005_b2005.dta",
       old = file.path(base_cd, "podes_mmi_p2005_b2005.dta")),
  list(label = "podes_panel_b2005_harmonized",
       new = "4. cleandata/podes_panel_b2005_harmonized.dta",
       old = file.path(base_cd, "podes_panel_b2005_harmonized.dta"))
)

res <- list()
add <- function(label, side, metric, value) {
  res[[length(res) + 1L]] <<- data.table(file = label, side = side,
                                         metric = metric, value = as.numeric(value))
}

profile_one <- function(path, label, side) {
  if (!file.exists(path)) {
    cat(sprintf("  [%s/%s] FILE MISSING: %s\n", label, side, path))
    add(label, side, "STATUS_missing", 1)
    return(invisible(NULL))
  }
  cat(sprintf("  [%s/%s] reading %s ...\n", label, side, basename(path)))
  d <- as.data.table(haven::read_dta(path))
  nm <- names(d)

  add(label, side, "n_rows", nrow(d))
  add(label, side, "n_cols", ncol(d))

  # panel identifiers: the native panel keys on village_code, the p2005 anchor may
  # instead carry id_parent_2005. Probe rather than assume.
  idvar <- intersect(c("village_code", "id_parent_2005", "id_parent_2003"), nm)[1]
  if (!is.na(idvar)) {
    add(label, side, "n_units", uniqueN(d[[idvar]]))
    cat(sprintf("      id variable used: %s\n", idvar))
  }
  if ("year_podes" %in% nm) {
    add(label, side, "n_waves", uniqueN(d$year_podes))
    add(label, side, "wave_min", min(d$year_podes, na.rm = TRUE))
    add(label, side, "wave_max", max(d$year_podes, na.rm = TRUE))
  }

  # key uniqueness and balance — Stata's diff does not test either
  if (!is.na(idvar) && "year_podes" %in% nm) {
    dup <- nrow(d) - uniqueN(d, by = c(idvar, "year_podes"))
    add(label, side, "dup_key_rows", dup)
    if (dup > 0) cat(sprintf("      WARNING: %d duplicate %s x year_podes rows\n", dup, idvar))
    cells <- uniqueN(d[[idvar]]) * uniqueN(d$year_podes)
    add(label, side, "balanced_cells_expected", cells)
    add(label, side, "balanced", as.integer(cells == nrow(d)))
  }

  for (v in c("in_sample", "has_geometry", "L1_has_mmi_record", "L1_D_mmi6")) {
    if (v %in% nm) add(label, side, paste0("n_", v, "_eq1"), sum(d[[v]] == 1, na.rm = TRUE))
  }
  for (v in c("conflict_intergroup", "conflict_warga", "conflict_any", "L1_mmi_mean")) {
    if (v %in% nm) {
      add(label, side, paste0("mean_", v), mean(d[[v]], na.rm = TRUE))
      add(label, side, paste0("nmiss_", v), sum(is.na(d[[v]])))
    }
  }

  # outcome means by wave, restricted to the estimation sample
  if (all(c("year_podes", "conflict_intergroup") %in% nm)) {
    dd <- if ("in_sample" %in% nm) d[in_sample == 1] else d
    byw <- dd[, .(m = mean(conflict_intergroup, na.rm = TRUE), n = .N), by = year_podes][order(year_podes)]
    for (i in seq_len(nrow(byw))) {
      add(label, side, sprintf("mean_conflict_intergroup_w%s", byw$year_podes[i]), byw$m[i])
      add(label, side, sprintf("n_insample_w%s", byw$year_podes[i]), byw$n[i])
    }
    cat("      conflict_intergroup by wave (in_sample==1):\n")
    print(byw)
  }
  rm(d); invisible(gc(verbose = FALSE))
}

cat("R verification of Tier-A rebuild —", R.version.string, "\n\n")
for (t in targets) {
  cat(sprintf("== %s ==\n", t$label))
  profile_one(t$new, t$label, "new")
  profile_one(t$old, t$label, "old")
  cat("\n")
}

R <- rbindlist(res)
W <- dcast(R, file + metric ~ side, value.var = "value")
if (all(c("new", "old") %in% names(W))) {
  W[, delta := new - old]
  W[, pct := fifelse(!is.na(old) & old != 0, 100 * (new - old) / old, NA_real_)]
}
dir.create(dirname(out_csv), showWarnings = FALSE, recursive = TRUE)
fwrite(W, out_csv)

cat("\n================ DIFFERENCES (new vs old) ================\n")
# A missing rebuild file yields delta = NA for every one of its metrics. Filtering
# on !is.na(delta) would then drop the whole file and print "identical", which is
# the exact opposite of the truth. Account for the NA rows explicitly first.
if ("delta" %in% names(W)) {
  # Distinguish "the whole file is missing" from "this file gained or lost a column,
  # so a few metrics exist on one side only". The first version conflated them and
  # printed "REBUILD FILE ABSENT" for a file that was present and fully compared,
  # purely because its column count changed.
  gone_new <- W[, .(all_na = all(is.na(new))), by = file][all_na == TRUE, file]
  gone_old <- W[, .(all_na = all(is.na(old))), by = file][all_na == TRUE, file]
  if (length(gone_new)) cat("REBUILD FILE ABSENT (nothing to compare):", paste(gone_new, collapse = ", "), "\n")
  if (length(gone_old)) cat("BASELINE FILE ABSENT (nothing to compare):", paste(gone_old, collapse = ", "), "\n")
  lop <- W[xor(is.na(new), is.na(old)) & !(file %in% c(gone_new, gone_old))]
  if (nrow(lop)) {
    cat(sprintf("metrics present on one side only (column set changed): %d\n", nrow(lop)))
    print(lop[, .(file, metric, new, old)])
  }

  cmp <- W[!is.na(new) & !is.na(old)]
  chg <- cmp[abs(delta) > 1e-9]
  cat(sprintf("metrics compared on both sides: %d\n", nrow(cmp)))
  if (nrow(cmp) == 0) {
    cat("NO METRIC COULD BE COMPARED — this is NOT a clean result.\n")
  } else if (nrow(chg) == 0) {
    cat("All", nrow(cmp), "comparable metrics identical between rebuild and baseline.\n")
  } else {
    cat(sprintf("%d of %d comparable metrics DIFFER:\n", nrow(chg), nrow(cmp)))
    print(chg[order(-abs(pct))])
  }
} else {
  cat("Only one side present; no diff computed.\n")
}
cat("\nWritten to:", out_csv, "\n")
