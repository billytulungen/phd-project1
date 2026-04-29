# ==============================================================================
# 01r_csdid.R
# CS2021 Staggered DiD — Effect of MMI >= VI on Communal Conflict
# Treatment: first PODES wave when village was first hit by MMI >= 6
# Method: Callaway & Sant'Anna (2021) via R `did` package
#
# Baselines:
#   b2003   podes_mmi_b2003.dta        (PRIMARY)
#   nb2005  podes_mmi_native_b2005.dta
#   nb2008  podes_mmi_native_b2008.dta
#   nb2011  podes_mmi_native_b2011.dta
#
# Outputs (per baseline):
#   5. output/figures/fig_csdid_es_{tag}.pdf     event-study (dynamic)
#   5. output/figures/fig_csdid_group_{tag}.pdf  group-level ATTs
#   5. output/tables/tab_csdid_{tag}.csv         ATT(g,t) estimates
#   5. output/tables/tab_csdid_agg_{tag}.csv     aggregated ATTs
# ==============================================================================

suppressPackageStartupMessages({
  library(haven)
  library(dplyr)
  library(tidyr)
  library(did)
  library(ggplot2)
})

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(ROOT)

DIR_CLEAN  <- file.path(ROOT, "4. cleandata")
DIR_TEMP   <- file.path(ROOT, "3. temp")
DIR_FIG    <- file.path(ROOT, "5. output/figures")
DIR_TAB    <- file.path(ROOT, "5. output/tables")

dir.create(DIR_FIG, showWarnings = FALSE, recursive = TRUE)
dir.create(DIR_TAB, showWarnings = FALSE, recursive = TRUE)

# ── PODES wave years ────────────────────────────────────────────────────────────
PODES_WAVES <- c(2002L, 2005L, 2008L, 2011L, 2014L, 2018L, 2021L, 2024L)

# ── Controls ────────────────────────────────────────────────────────────────────
CONTROLS <- c("L_pop", "L_rd_asph", "L_any_hh_elec", "L_n_schl_prm", "L_dist_district_cap")
ctrl_formula <- as.formula(paste("~", paste(CONTROLS, collapse = " + ")))

# ── Baseline definitions ────────────────────────────────────────────────────────
baselines <- list(
  b2003  = list(file = "podes_mmi_b2003.dta",        label = "b2003 (PRIMARY)"),
  nb2005 = list(file = "podes_mmi_native_b2005.dta", label = "Native 2005"),
  nb2008 = list(file = "podes_mmi_native_b2008.dta", label = "Native 2008"),
  nb2011 = list(file = "podes_mmi_native_b2011.dta", label = "Native 2011")
)

# ── Compute gvar_year from _mmi_annual_temp.dta (id_parent_2003 level) ─────────
# First calendar year with MMI >= 6 per village (2003 boundary)
cat("=== Loading annual MMI panel ===\n")
mmi_annual <- read_dta(file.path(DIR_TEMP, "_mmi_annual_temp.dta"))
cat("  Rows:", nrow(mmi_annual), "  Villages:", n_distinct(mmi_annual$id_parent_2003), "\n")

gvar_year_tbl <- mmi_annual %>%
  filter(D_mmi6 == 1) %>%
  group_by(id_parent_2003) %>%
  summarise(gvar_year = min(year, na.rm = TRUE), .groups = "drop")

cat("  Villages ever treated (MMI>=6):", nrow(gvar_year_tbl), "\n")

# Map gvar_year → gvar_podes: first PODES wave year >= gvar_year
# Never-treated if gvar_year > 2024 or no treatment: gvar_podes = 0
map_to_podes_wave <- function(yr) {
  candidates <- PODES_WAVES[PODES_WAVES >= yr]
  if (length(candidates) == 0L) return(0L)   # first hit after last PODES wave
  as.integer(min(candidates))
}

gvar_podes_tbl <- gvar_year_tbl %>%
  mutate(gvar_podes = vapply(gvar_year, map_to_podes_wave, integer(1L)))

cat("  Distribution of gvar_podes (0 = never treated within panel):\n")
print(table(gvar_podes_tbl$gvar_podes))

# ── Run CS2021 for each baseline ───────────────────────────────────────────────
results <- list()

for (tag in names(baselines)) {
  bline <- baselines[[tag]]
  dta_path <- file.path(DIR_CLEAN, bline$file)

  if (!file.exists(dta_path)) {
    cat("\n[", tag, "] File not found — skipping:", dta_path, "\n")
    next
  }

  cat("\n", strrep("=", 60), "\n")
  cat("BASELINE:", tag, " (", bline$label, ")\n")
  cat(strrep("=", 60), "\n")

  # Load panel
  panel_raw <- read_dta(dta_path)
  cat("  Raw rows:", nrow(panel_raw), "  Variables:", ncol(panel_raw), "\n")

  # Restrict to KRB sample
  panel_raw <- panel_raw %>% filter(in_sample == 1)
  cat("  in_sample==1:", nrow(panel_raw), "\n")

  # Attach gvar_podes via id_parent_2003
  panel <- panel_raw %>%
    left_join(gvar_podes_tbl %>% select(id_parent_2003, gvar_podes),
              by = "id_parent_2003") %>%
    mutate(
      gvar_podes = as.integer(if_else(is.na(gvar_podes), 0L, as.integer(gvar_podes))),
      village_code = as.integer(village_code),
      year_podes   = as.integer(year_podes)
    )

  n_treated   <- n_distinct(panel$id_parent_2003[panel$gvar_podes > 0])
  n_untreated <- n_distinct(panel$id_parent_2003[panel$gvar_podes == 0])
  cat("  Treated groups (ever hit MMI>=6 in panel):", n_treated, "\n")
  cat("  Never-treated units:", n_untreated, "\n")

  # Drop observations with missing controls
  panel_complete <- panel %>%
    filter(if_all(all_of(CONTROLS), ~ !is.na(.)))
  cat("  Obs after dropping missing controls:", nrow(panel_complete),
      "(dropped:", nrow(panel) - nrow(panel_complete), ")\n")

  # ── att_gt ─────────────────────────────────────────────────────────────────
  cat("  Running att_gt()...\n")
  out_cs <- tryCatch(
    att_gt(
      yname         = "conflict_any",
      tname         = "year_podes",
      idname        = "village_code",
      gname         = "gvar_podes",
      xformla       = ctrl_formula,
      data          = panel_complete,
      control_group = "notyettreated",
      est_method    = "reg",
      clustervars   = "village_code",
      anticipation  = 0,
      pl            = FALSE   # single-core for reproducibility
    ),
    error = function(e) { cat("  att_gt ERROR:", conditionMessage(e), "\n"); NULL }
  )

  if (is.null(out_cs)) next

  cat("  att_gt done. Groups:", length(unique(out_cs$group[out_cs$group > 0])), "\n")

  # ── Aggregations ────────────────────────────────────────────────────────────
  agg_simple  <- tryCatch(aggte(out_cs, type = "simple",   na.rm = TRUE), error = function(e) { cat("  aggte simple ERROR:", conditionMessage(e), "\n"); NULL })
  agg_dynamic <- tryCatch(aggte(out_cs, type = "dynamic",  na.rm = TRUE), error = function(e) { cat("  aggte dynamic ERROR:", conditionMessage(e), "\n"); NULL })
  agg_group   <- tryCatch(aggte(out_cs, type = "group",    na.rm = TRUE), error = function(e) { cat("  aggte group ERROR:", conditionMessage(e), "\n"); NULL })
  agg_cal     <- tryCatch(aggte(out_cs, type = "calendar", na.rm = TRUE), error = function(e) { cat("  aggte calendar ERROR:", conditionMessage(e), "\n"); NULL })

  if (!is.null(agg_simple)) {
    cat("  ATT (simple):", round(agg_simple$overall.att, 4),
        " SE:", round(agg_simple$overall.se, 4), "\n")
  }

  # ── Save ATT(g,t) to CSV ────────────────────────────────────────────────────
  attgt_df <- data.frame(
    group  = out_cs$group,
    time   = out_cs$t,
    att    = out_cs$att,
    se     = out_cs$se,
    lb_95  = out_cs$att - 1.96 * out_cs$se,
    ub_95  = out_cs$att + 1.96 * out_cs$se,
    p_val  = 2 * pnorm(-abs(out_cs$att / out_cs$se))
  )
  write.csv(attgt_df,
            file.path(DIR_TAB, paste0("tab_csdid_attgt_", tag, ".csv")),
            row.names = FALSE)
  cat("  Saved: tab_csdid_attgt_", tag, ".csv (", nrow(attgt_df), " rows)\n", sep = "")

  # ── Save aggregated results to CSV ──────────────────────────────────────────
  agg_rows <- list()

  if (!is.null(agg_simple)) {
    agg_rows[["simple"]] <- data.frame(
      type  = "simple",
      e     = NA_real_,
      att   = agg_simple$overall.att,
      se    = agg_simple$overall.se,
      lb_95 = agg_simple$overall.att - 1.96 * agg_simple$overall.se,
      ub_95 = agg_simple$overall.att + 1.96 * agg_simple$overall.se
    )
  }

  if (!is.null(agg_dynamic)) {
    agg_rows[["dynamic"]] <- data.frame(
      type  = "dynamic",
      e     = agg_dynamic$egt,
      att   = agg_dynamic$att.egt,
      se    = agg_dynamic$se.egt,
      lb_95 = agg_dynamic$att.egt - 1.96 * agg_dynamic$se.egt,
      ub_95 = agg_dynamic$att.egt + 1.96 * agg_dynamic$se.egt
    )
  }

  if (!is.null(agg_group)) {
    agg_rows[["group"]] <- data.frame(
      type  = "group",
      e     = agg_group$egt,
      att   = agg_group$att.egt,
      se    = agg_group$se.egt,
      lb_95 = agg_group$att.egt - 1.96 * agg_group$se.egt,
      ub_95 = agg_group$att.egt + 1.96 * agg_group$se.egt
    )
  }

  if (length(agg_rows) > 0) {
    agg_df <- bind_rows(agg_rows)
    write.csv(agg_df,
              file.path(DIR_TAB, paste0("tab_csdid_agg_", tag, ".csv")),
              row.names = FALSE)
    cat("  Saved: tab_csdid_agg_", tag, ".csv\n", sep = "")
  }

  # ── Event-study plot (dynamic aggregation) ──────────────────────────────────
  if (!is.null(agg_dynamic)) {
    dyn_df <- data.frame(
      e     = agg_dynamic$egt,
      att   = agg_dynamic$att.egt,
      se    = agg_dynamic$se.egt,
      lb_95 = agg_dynamic$att.egt - 1.96 * agg_dynamic$se.egt,
      ub_95 = agg_dynamic$att.egt + 1.96 * agg_dynamic$se.egt
    )

    p_es <- ggplot(dyn_df, aes(x = e, y = att)) +
      geom_hline(yintercept = 0, color = "black", linewidth = 0.4) +
      geom_vline(xintercept = -0.5, color = "grey60", linetype = "dashed",
                 linewidth = 0.4) +
      geom_ribbon(aes(ymin = lb_95, ymax = ub_95), fill = "navy", alpha = 0.15) +
      geom_line(color = "navy", linewidth = 0.8) +
      geom_point(color = "navy", size = 2) +
      labs(
        x     = "Relative Wave to Treatment (k)",
        y     = "ATT (Dynamic)",
        title = paste0("CS2021 Event Study — ", bline$label),
        caption = paste0(
          "Callaway & Sant'Anna (2021). Control: not-yet-treated.\n",
          "Treatment: first PODES wave with MMI ≥ VI. 95% CI.\n",
          "Baseline: ", tag, ". Clustered SE at village level."
        )
      ) +
      theme_bw(base_size = 11) +
      theme(plot.caption = element_text(size = 7, hjust = 0))

    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_", tag, ".pdf")),
           plot = p_es, width = 7, height = 4.5)
    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_", tag, ".png")),
           plot = p_es, width = 7, height = 4.5, dpi = 200)
    cat("  Saved: fig_csdid_es_", tag, ".pdf/png\n", sep = "")
  }

  # ── Group-level ATT plot ─────────────────────────────────────────────────────
  if (!is.null(agg_group)) {
    grp_df <- data.frame(
      group = agg_group$egt,
      att   = agg_group$att.egt,
      se    = agg_group$se.egt,
      lb_95 = agg_group$att.egt - 1.96 * agg_group$se.egt,
      ub_95 = agg_group$att.egt + 1.96 * agg_group$se.egt
    )

    p_grp <- ggplot(grp_df, aes(x = factor(group), y = att)) +
      geom_hline(yintercept = 0, color = "black", linewidth = 0.4) +
      geom_errorbar(aes(ymin = lb_95, ymax = ub_95), width = 0.2,
                    color = "maroon", linewidth = 0.7) +
      geom_point(color = "maroon", size = 2.5) +
      labs(
        x     = "First-Treated Wave (Group)",
        y     = "ATT (Group-Averaged)",
        title = paste0("CS2021 Group ATTs — ", bline$label),
        caption = "95% CI. Callaway & Sant'Anna (2021)."
      ) +
      theme_bw(base_size = 11) +
      theme(plot.caption = element_text(size = 7, hjust = 0))

    ggsave(file.path(DIR_FIG, paste0("fig_csdid_group_", tag, ".pdf")),
           plot = p_grp, width = 6, height = 4)
    ggsave(file.path(DIR_FIG, paste0("fig_csdid_group_", tag, ".png")),
           plot = p_grp, width = 6, height = 4, dpi = 200)
    cat("  Saved: fig_csdid_group_", tag, ".pdf/png\n", sep = "")
  }

  results[[tag]] <- list(out_cs = out_cs, agg_simple = agg_simple,
                         agg_dynamic = agg_dynamic, agg_group = agg_group)
}

# ── Summary comparison table across baselines ──────────────────────────────────
cat("\n", strrep("=", 60), "\n")
cat("OVERALL ATT SUMMARY (simple aggregation)\n")
cat(strrep("=", 60), "\n")
cat(sprintf("%-10s  %8s  %8s  %8s\n", "Baseline", "ATT", "SE", "95% CI"))
cat(strrep("-", 50), "\n")

for (tag in names(results)) {
  agg <- results[[tag]]$agg_simple
  if (!is.null(agg)) {
    lb <- agg$overall.att - 1.96 * agg$overall.se
    ub <- agg$overall.att + 1.96 * agg$overall.se
    cat(sprintf("%-10s  %8.4f  %8.4f  [%7.4f, %7.4f]\n",
                tag, agg$overall.att, agg$overall.se, lb, ub))
  }
}

cat("\nDone. Outputs in:\n  5. output/figures/fig_csdid_*.pdf/png\n  5. output/tables/tab_csdid_*.csv\n")
