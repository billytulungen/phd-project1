# ==============================================================================
# 01r_csdid.R
# CS2021 Staggered DiD — SUPPLEMENTARY DIAGNOSTIC (not canonical)
#
# ROLE: This R script is a supplementary diagnostic. The canonical CS(2021)
#   estimate is produced by Stata's csdid (07_analysis_staggered.do),
#   which uses method(dripw) with year_podes as the time variable.
#
#   Differences from canonical (07_analysis_staggered.do):
#   1. Estimator: R `did` package uses est_method="reg" (OLS-based DR);
#      Stata csdid uses method(dripw) (doubly-robust IPW). Not equivalent.
#   2. Time unit: this script uses wave_num (1–8 ordinal); Stata uses
#      year_podes (calendar year). Produces different event-study x-axis.
#   3. Use this for: wave-ordinal plots, cross-check of sign/direction.
#      Do NOT cite the ATT from this script as the primary CS(2021) result.
#
# PRE-TREND WARNING (from 2026-06-26 audit):
#   Dynamic ATT at egt=-3 passes the simultaneous CB lower bound (lb>0).
#   This pre-trend finding should be disclosed and discussed in the paper.
#   The Stata csdid run in 07_analysis_staggered.do is the reference for
#   the formal pre-test (csdid + estat event + Wald parallel-trends test).
#
# Treatment (Definisi 1 — CLEAN): first PODES wave >= first calendar year
#   with MMI >= 6, derived from _mmi_annual_temp.dta (annual raster data).
#   Never-treated = villages with NO calendar year of MMI>=6 ever.
#   This gives the cleanest never-treated comparison group.
#
# Time variable for att_gt: wave_num (1–8, ordinal)
#   Rationale: PODES waves are unequally spaced (most 3 yr, 2014→2018 = 4 yr);
#   treating waves as equal-interval units avoids distorting period weights.
#   Point estimates robust to year_podes vs wave_num (verified: identical to 4dp).
#
# Event study plot: x-axis in calendar year (mapped from wave ordinal via
#   modal treatment cohort — shows actual year spacing including 4-yr gap).
#
# Baselines:
#   b2003   podes_mmi_b2003.dta        (PRIMARY)
#   nb2005  podes_mmi_native_b2005.dta
#   nb2008  podes_mmi_native_b2008.dta
#   nb2011  podes_mmi_native_b2011.dta
#
# Outputs (per baseline):
#   5. output/figures/fig_csdid_es_{tag}.pdf     event-study, x = calendar year
#   5. output/figures/fig_csdid_group_{tag}.pdf  group-level ATTs
#   5. output/tables/tab_csdid_attgt_{tag}.csv   ATT(g,t) — g and t in wave_num
#   5. output/tables/tab_csdid_agg_{tag}.csv     simple/dynamic/group ATTs
# ==============================================================================

suppressPackageStartupMessages({
  library(haven)
  library(dplyr)
  library(tidyr)
  library(did)
  library(ggplot2)
})

# ── Paths ──────────────────────────────────────────────────────────────────────
ROOT     <- "/Users/billytulungen/PhD Project/2. paper 1"
DIR_CLEAN <- file.path(ROOT, "4. cleandata")
DIR_FIG   <- file.path(ROOT, "5. output/figures")
DIR_TAB   <- file.path(ROOT, "5. output/tables")
DIR_LOG   <- file.path(ROOT, "2. log")

dir.create(DIR_FIG, showWarnings = FALSE, recursive = TRUE)
dir.create(DIR_TAB, showWarnings = FALSE, recursive = TRUE)
dir.create(DIR_LOG, showWarnings = FALSE, recursive = TRUE)

# ── Open log (sink = R equivalent of Stata's log using) ───────────────────────
log_path <- file.path(DIR_LOG, "01r_csdid.log")
log_con  <- file(log_path, open = "wt")
sink(log_con, type = "output")    # redirect stdout
sink(log_con, type = "message")   # redirect warnings/messages too
cat("01r_csdid.R  START ", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat(strrep("=", 60), "\n\n")

# ── Wave ordinal ↔ calendar year mapping ────────────────────────────────────────
# PODES waves: 2002, 2005, 2008, 2011, 2014, 2018, 2021, 2024
WAVE_YEARS <- c(2002L, 2005L, 2008L, 2011L, 2014L, 2018L, 2021L, 2024L)
wave_to_year <- setNames(WAVE_YEARS, as.character(1:8))
year_to_wave <- setNames(1:8, as.character(WAVE_YEARS))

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

# ── Def 1: gvar from annual MMI panel (computed once, shared across baselines) ──
# All baselines share id_parent_2003 as key → one gvar table covers all
cat("=== Loading annual MMI panel for gvar (Def 1) ===\n")
mmi_annual <- read_dta(file.path(ROOT, "3. temp/_mmi_annual_temp.dta"))

gvar_year_tbl <- mmi_annual %>%
  filter(D_mmi6 == 1) %>%
  group_by(id_parent_2003) %>%
  summarise(gvar_year = min(year, na.rm = TRUE), .groups = "drop")

map_to_wave <- function(yr) {
  cands <- WAVE_YEARS[WAVE_YEARS >= yr]
  if (!length(cands)) return(0L)
  as.integer(year_to_wave[as.character(min(cands))])
}

gvar_wave_tbl <- gvar_year_tbl %>%
  mutate(gvar_wave = vapply(gvar_year, map_to_wave, integer(1L)))

cat("  Ever treated (MMI>=6 any year):", nrow(gvar_wave_tbl), "\n")
cat("  gvar_wave distribution (0 = never-treated):\n")
print(table(gvar_wave_tbl$gvar_wave))

# ── Run CS2021 for each baseline ───────────────────────────────────────────────
results <- list()

for (tag in names(baselines)) {
  bline    <- baselines[[tag]]
  dta_path <- file.path(DIR_CLEAN, bline$file)

  if (!file.exists(dta_path)) {
    cat("\n[", tag, "] File not found — skipping:", dta_path, "\n")
    next
  }

  cat("\n", strrep("=", 60), "\n")
  cat("BASELINE:", tag, " (", bline$label, ")\n")
  cat(strrep("=", 60), "\n")

  # ── Load & restrict ─────────────────────────────────────────────────────────
  panel_raw <- read_dta(dta_path) %>%
    filter(in_sample == 1) %>%
    mutate(
      village_code = as.integer(village_code),
      year_podes   = as.integer(year_podes),
      wave_num     = as.integer(year_to_wave[as.character(year_podes)])
    )
  cat("  in_sample==1:", nrow(panel_raw), "\n")

  # ── Attach gvar_wave (Def 1) via id_parent_2003 ─────────────────────────────
  panel <- panel_raw %>%
    left_join(gvar_wave_tbl %>% select(id_parent_2003, gvar_wave),
              by = "id_parent_2003") %>%
    mutate(gvar_wave = as.integer(if_else(is.na(gvar_wave), 0L, as.integer(gvar_wave))))

  n_treated   <- n_distinct(panel$village_code[panel$gvar_wave > 0])
  n_untreated <- n_distinct(panel$village_code[panel$gvar_wave == 0])
  cat("  Treated (ever MMI>=6, Def 1):", n_treated,
      "  Never-treated:", n_untreated, "\n")

  # Modal treatment wave (for event study year mapping)
  treated_waves <- panel$gvar_wave[!duplicated(panel$village_code) & panel$gvar_wave > 0]
  modal_gvar_wave <- as.integer(names(which.max(table(treated_waves))))
  modal_year      <- wave_to_year[as.character(modal_gvar_wave)]
  cat("  Modal treatment wave:", modal_gvar_wave, "(year_podes =", modal_year, ")\n")

  # ── Drop obs with missing controls ──────────────────────────────────────────
  panel_complete <- panel %>%
    filter(if_all(all_of(CONTROLS), ~ !is.na(.)))
  cat("  Obs after dropping missing controls:", nrow(panel_complete),
      "(dropped:", nrow(panel) - nrow(panel_complete), ")\n")

  # ── att_gt: tname = wave_num, gname = gvar_wave ─────────────────────────────
  cat("  Running att_gt() ...\n")
  out_cs <- tryCatch(
    att_gt(
      yname         = "conflict_any",
      tname         = "wave_num",
      idname        = "village_code",
      gname         = "gvar_wave",
      xformla       = ctrl_formula,
      data          = panel_complete,
      control_group = "notyettreated",
      est_method    = "reg",
      clustervars   = "village_code",
      anticipation  = 0,
      pl            = FALSE
    ),
    error = function(e) { cat("  att_gt ERROR:", conditionMessage(e), "\n"); NULL }
  )
  if (is.null(out_cs)) next
  cat("  att_gt done. Groups:", length(unique(out_cs$group[out_cs$group > 0])), "\n")

  # ── summary(): simultaneous CIs + Wald parallel-trends pre-test ──────────────
  cat("\n--- summary(att_gt) — simultaneous CIs + Wald pre-test for parallel trends ---\n")
  print(summary(out_cs))

  # ── Detail: ATT(g,t) raw grid ────────────────────────────────────────────────
  cat("\n--- ATT(g,t) — raw grid (g = treatment wave, t = wave_num) ---\n")
  attgt_print <- data.frame(
    g_wave = out_cs$group,
    g_year = ifelse(out_cs$group > 0, wave_to_year[as.character(out_cs$group)], 0L),
    t_wave = out_cs$t,
    t_year = wave_to_year[as.character(out_cs$t)],
    att    = round(out_cs$att, 5),
    se     = round(out_cs$se,  5),
    sig    = ifelse(!is.na(out_cs$att) & abs(out_cs$att / out_cs$se) > 1.96, "*", " ")
  )
  cat(sprintf("  %-7s %-6s %-7s %-6s %9s %9s  %s\n",
              "g_wave","g_yr","t_wave","t_yr","ATT","SE","*"))
  for (i in seq_len(nrow(attgt_print))) {
    r <- attgt_print[i, ]
    cat(sprintf("  %-7s %-6s %-7s %-6s %9.5f %9.5f  %s\n",
                r$g_wave, r$g_year, r$t_wave, r$t_year, r$att, r$se, r$sig))
  }

  # ── Aggregations ─────────────────────────────────────────────────────────────
  agg_simple   <- tryCatch(aggte(out_cs, type = "simple",   na.rm = TRUE),
                           error = function(e) { cat("  aggte simple ERROR:",   conditionMessage(e), "\n"); NULL })
  agg_dynamic  <- tryCatch(aggte(out_cs, type = "dynamic",  na.rm = TRUE),
                           error = function(e) { cat("  aggte dynamic ERROR:",  conditionMessage(e), "\n"); NULL })
  agg_group    <- tryCatch(aggte(out_cs, type = "group",    na.rm = TRUE),
                           error = function(e) { cat("  aggte group ERROR:",    conditionMessage(e), "\n"); NULL })
  agg_calendar <- tryCatch(aggte(out_cs, type = "calendar", na.rm = TRUE),
                           error = function(e) { cat("  aggte calendar ERROR:", conditionMessage(e), "\n"); NULL })

  # ── Detail: dynamic (event study) ────────────────────────────────────────────
  if (!is.null(agg_dynamic)) {
    cat("\n--- Dynamic ATT (event study, egt = wave distance from treatment) ---\n")
    cv_dyn <- if (!is.null(agg_dynamic$crit.val) && !is.na(agg_dynamic$crit.val))
                agg_dynamic$crit.val else 1.96
    cat(sprintf("  Simultaneous crit.val = %.4f  (pointwise ref = 1.96)\n", cv_dyn))
    cat(sprintf("  %-8s %-6s %9s %9s %11s %11s  %s\n",
                "egt_wave","yr_approx","ATT","SE","lb_simult","ub_simult","*"))
    for (i in seq_along(agg_dynamic$egt)) {
      ew    <- agg_dynamic$egt[i]
      wa    <- modal_gvar_wave + ew
      yr    <- ifelse(wa >= 1 & wa <= 8, wave_to_year[as.character(wa)], NA)
      yr_s  <- ifelse(is.na(yr), "  NA", as.character(yr))
      att_i <- agg_dynamic$att.egt[i]
      se_i  <- agg_dynamic$se.egt[i]
      lb    <- att_i - cv_dyn * se_i
      ub    <- att_i + cv_dyn * se_i
      sig   <- ifelse(!is.na(att_i) & abs(att_i / se_i) > cv_dyn, "*", " ")
      cat(sprintf("  %-8d %-6s %9.5f %9.5f %11.5f %11.5f  %s\n",
                  ew, yr_s, att_i, se_i, lb, ub, sig))
    }
  }

  # ── Detail: group ATT ────────────────────────────────────────────────────────
  if (!is.null(agg_group)) {
    cat("\n--- Group ATT (ATT per first-treated cohort) ---\n")
    cv_grp <- if (!is.null(agg_group$crit.val) && !is.na(agg_group$crit.val))
                agg_group$crit.val else 1.96
    cat(sprintf("  Simultaneous crit.val = %.4f\n", cv_grp))
    cat(sprintf("  %-8s %-6s %9s %9s %11s %11s  %s\n",
                "g_wave","g_year","ATT","SE","lb_simult","ub_simult","*"))
    for (i in seq_along(agg_group$egt)) {
      gw  <- agg_group$egt[i]
      gy  <- wave_to_year[as.character(gw)]
      att_i <- agg_group$att.egt[i]
      se_i  <- agg_group$se.egt[i]
      lb    <- att_i - cv_grp * se_i
      ub    <- att_i + cv_grp * se_i
      sig   <- ifelse(!is.na(att_i) & abs(att_i / se_i) > cv_grp, "*", " ")
      cat(sprintf("  %-8d %-6s %9.5f %9.5f %11.5f %11.5f  %s\n",
                  gw, gy, att_i, se_i, lb, ub, sig))
    }
  }

  # ── Calendar ATT ─────────────────────────────────────────────────────────────
  if (!is.null(agg_calendar)) {
    cat("\n--- Calendar ATT (ATT per calendar time period) ---\n")
    cv_cal <- if (!is.null(agg_calendar$crit.val) && !is.na(agg_calendar$crit.val))
                agg_calendar$crit.val else 1.96
    cat(sprintf("  Simultaneous crit.val = %.4f\n", cv_cal))
    cat(sprintf("  %-8s %-6s %9s %9s %11s %11s  %s\n",
                "t_wave","t_year","ATT","SE","lb_simult","ub_simult","*"))
    for (i in seq_along(agg_calendar$egt)) {
      tw    <- agg_calendar$egt[i]
      ty    <- ifelse(tw >= 1 & tw <= 8, wave_to_year[as.character(tw)], NA)
      ty_s  <- ifelse(is.na(ty), "  NA", as.character(ty))
      att_i <- agg_calendar$att.egt[i]
      se_i  <- agg_calendar$se.egt[i]
      lb    <- att_i - cv_cal * se_i
      ub    <- att_i + cv_cal * se_i
      sig   <- ifelse(!is.na(att_i) & abs(att_i / se_i) > cv_cal, "*", " ")
      cat(sprintf("  %-8d %-6s %9.5f %9.5f %11.5f %11.5f  %s\n",
                  tw, ty_s, att_i, se_i, lb, ub, sig))
    }
  }

  # ── Simple ATT ───────────────────────────────────────────────────────────────
  cat("\n--- Simple ATT (weighted average across groups and time) ---\n")
  if (!is.null(agg_simple)) {
    cv_sim <- if (!is.null(agg_simple$crit.val) && !is.na(agg_simple$crit.val))
                agg_simple$crit.val else 1.96
    cat(sprintf("  ATT = %9.5f   SE = %9.5f   Simult CI [%9.5f, %9.5f]  (crit.val=%.4f)%s\n",
                agg_simple$overall.att, agg_simple$overall.se,
                agg_simple$overall.att - cv_sim * agg_simple$overall.se,
                agg_simple$overall.att + cv_sim * agg_simple$overall.se,
                cv_sim,
                ifelse(abs(agg_simple$overall.att / agg_simple$overall.se) > cv_sim, "  *", "")))
  } else {
    cat("  NOTE: aggte(simple) failed — insufficient pre-treatment periods.\n")
  }
  cat("\n")

  # ── Save ATT(g,t) CSV — g and t in wave_num ─────────────────────────────────
  attgt_df <- data.frame(
    group_wave  = out_cs$group,
    group_year  = ifelse(out_cs$group > 0,
                         wave_to_year[as.character(out_cs$group)], 0L),
    time_wave   = out_cs$t,
    time_year   = wave_to_year[as.character(out_cs$t)],
    att         = out_cs$att,
    se          = out_cs$se,
    lb_95       = out_cs$att - 1.96 * out_cs$se,
    ub_95       = out_cs$att + 1.96 * out_cs$se,
    p_val       = 2 * pnorm(-abs(out_cs$att / out_cs$se))
  )
  write.csv(attgt_df,
            file.path(DIR_TAB, paste0("tab_csdid_attgt_", tag, ".csv")),
            row.names = FALSE)
  cat("  Saved: tab_csdid_attgt_", tag, ".csv (", nrow(attgt_df), " rows)\n", sep = "")

  # ── Save aggregated ATTs CSV ─────────────────────────────────────────────────
  agg_rows <- list()

  cv_simple_csv   <- if (!is.null(agg_simple)   && !is.null(agg_simple$crit.val)   && !is.na(agg_simple$crit.val))   agg_simple$crit.val   else 1.96
  cv_dynamic_csv  <- if (!is.null(agg_dynamic)  && !is.null(agg_dynamic$crit.val)  && !is.na(agg_dynamic$crit.val))  agg_dynamic$crit.val  else 1.96
  cv_group_csv    <- if (!is.null(agg_group)    && !is.null(agg_group$crit.val)    && !is.na(agg_group$crit.val))    agg_group$crit.val    else 1.96
  cv_calendar_csv <- if (!is.null(agg_calendar) && !is.null(agg_calendar$crit.val) && !is.na(agg_calendar$crit.val)) agg_calendar$crit.val else 1.96

  if (!is.null(agg_simple)) {
    agg_rows[["simple"]] <- data.frame(
      type      = "simple",  egt_wave = NA_real_,  egt_year = NA_real_,
      att       = agg_simple$overall.att,   se = agg_simple$overall.se,
      crit_val  = cv_simple_csv,
      lb_simult = agg_simple$overall.att - cv_simple_csv * agg_simple$overall.se,
      ub_simult = agg_simple$overall.att + cv_simple_csv * agg_simple$overall.se
    )
  }

  if (!is.null(agg_dynamic)) {
    egt_wave   <- agg_dynamic$egt
    wave_abs   <- modal_gvar_wave + egt_wave
    egt_year   <- ifelse(wave_abs >= 1 & wave_abs <= 8,
                         wave_to_year[as.character(wave_abs)], NA_integer_)
    agg_rows[["dynamic"]] <- data.frame(
      type      = "dynamic",
      egt_wave  = egt_wave,
      egt_year  = egt_year,
      att       = agg_dynamic$att.egt,   se = agg_dynamic$se.egt,
      crit_val  = cv_dynamic_csv,
      lb_simult = agg_dynamic$att.egt - cv_dynamic_csv * agg_dynamic$se.egt,
      ub_simult = agg_dynamic$att.egt + cv_dynamic_csv * agg_dynamic$se.egt
    )
  }

  if (!is.null(agg_group)) {
    agg_rows[["group"]] <- data.frame(
      type      = "group",
      egt_wave  = agg_group$egt,
      egt_year  = wave_to_year[as.character(agg_group$egt)],
      att       = agg_group$att.egt,   se = agg_group$se.egt,
      crit_val  = cv_group_csv,
      lb_simult = agg_group$att.egt - cv_group_csv * agg_group$se.egt,
      ub_simult = agg_group$att.egt + cv_group_csv * agg_group$se.egt
    )
  }

  if (!is.null(agg_calendar)) {
    cal_wave <- agg_calendar$egt
    cal_year <- ifelse(cal_wave >= 1 & cal_wave <= 8,
                       wave_to_year[as.character(cal_wave)], NA_integer_)
    agg_rows[["calendar"]] <- data.frame(
      type      = "calendar",
      egt_wave  = cal_wave,
      egt_year  = cal_year,
      att       = agg_calendar$att.egt,   se = agg_calendar$se.egt,
      crit_val  = cv_calendar_csv,
      lb_simult = agg_calendar$att.egt - cv_calendar_csv * agg_calendar$se.egt,
      ub_simult = agg_calendar$att.egt + cv_calendar_csv * agg_calendar$se.egt
    )
  }

  if (length(agg_rows) > 0) {
    agg_df <- bind_rows(agg_rows)
    write.csv(agg_df,
              file.path(DIR_TAB, paste0("tab_csdid_agg_", tag, ".csv")),
              row.names = FALSE)
    cat("  Saved: tab_csdid_agg_", tag, ".csv\n", sep = "")
  }

  # ── Event study plot — x-axis in calendar year ──────────────────────────────
  if (!is.null(agg_dynamic)) {
    dyn_df <- agg_rows[["dynamic"]]
    dyn_df <- dyn_df %>% filter(!is.na(egt_year))

    ref_wave <- modal_gvar_wave - 1L
    ref_year <- if (ref_wave >= 1L) wave_to_year[as.character(ref_wave)] else NA_integer_

    yr_breaks <- sort(unique(dyn_df$egt_year))
    cv_plot   <- if ("crit_val" %in% names(dyn_df)) dyn_df$crit_val[1] else 1.96
    ci_label  <- sprintf("Simultaneous %.0f%% CB (crit.val=%.2f)",
                         round((1 - 2 * pnorm(-cv_plot)) * 100), cv_plot)

    p_es <- ggplot(dyn_df, aes(x = egt_year, y = att)) +
      geom_hline(yintercept = 0, color = "black", linewidth = 0.4) +
      {if (!is.na(ref_year))
        geom_vline(xintercept = ref_year + 0.5, color = "grey60",
                   linetype = "dashed", linewidth = 0.4)} +
      geom_ribbon(aes(ymin = lb_simult, ymax = ub_simult), fill = "navy", alpha = 0.15) +
      geom_line(color  = "navy", linewidth = 0.8) +
      geom_point(color = "navy", size = 2) +
      scale_x_continuous(breaks = yr_breaks, labels = yr_breaks) +
      labs(
        x     = "Calendar Year (PODES Wave)",
        y     = "ATT — Dynamic Aggregation",
        title = paste0("CS2021 Event Study — ", bline$label),
        caption = paste0(
          "Callaway & Sant'Anna (2021). Control: not-yet-treated.\n",
          "Treatment (Def. 1): first PODES wave ≥ first calendar year with MMI ≥ VI.\n",
          "Time unit: PODES wave ordinal. Year via modal cohort (wave ",
          modal_gvar_wave, " = ", modal_year, "). ", ci_label, ". Baseline: ", tag, "."
        )
      ) +
      theme_bw(base_size = 11) +
      theme(
        axis.text.x  = element_text(angle = 45, hjust = 1),
        plot.caption = element_text(size = 7, hjust = 0)
      )

    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_", tag, ".pdf")),
           plot = p_es, width = 7, height = 4.5)
    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_", tag, ".png")),
           plot = p_es, width = 7, height = 4.5, dpi = 200)
    cat("  Saved: fig_csdid_es_", tag, ".pdf/png\n", sep = "")

    # ── Event study — x-axis in wave distance (egt_wave) ──────────────────────
    dyn_wave <- agg_rows[["dynamic"]]
    p_es_wave <- ggplot(dyn_wave, aes(x = egt_wave, y = att)) +
      geom_hline(yintercept = 0, color = "black", linewidth = 0.4) +
      geom_vline(xintercept = -0.5, color = "grey60",
                 linetype = "dashed", linewidth = 0.4) +
      geom_ribbon(aes(ymin = lb_simult, ymax = ub_simult), fill = "navy", alpha = 0.15) +
      geom_line(color  = "navy", linewidth = 0.8) +
      geom_point(color = "navy", size = 2) +
      scale_x_continuous(breaks = sort(unique(dyn_wave$egt_wave)),
                         labels = sort(unique(dyn_wave$egt_wave))) +
      labs(
        x     = "Wave Distance from First Treatment (egt)",
        y     = "ATT — Dynamic Aggregation",
        title = paste0("CS2021 Event Study (wave units) — ", bline$label),
        caption = paste0(
          "Callaway & Sant'Anna (2021). Control: not-yet-treated.\n",
          "Treatment (Def. 1): first PODES wave ≥ first calendar year with MMI ≥ VI.\n",
          "egt = 0 is first treated wave. ", ci_label, ". Baseline: ", tag, "."
        )
      ) +
      theme_bw(base_size = 11) +
      theme(
        axis.text.x  = element_text(angle = 0, hjust = 0.5),
        plot.caption = element_text(size = 7, hjust = 0)
      )
    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_wave_", tag, ".pdf")),
           plot = p_es_wave, width = 7, height = 4.5)
    ggsave(file.path(DIR_FIG, paste0("fig_csdid_es_wave_", tag, ".png")),
           plot = p_es_wave, width = 7, height = 4.5, dpi = 200)
    cat("  Saved: fig_csdid_es_wave_", tag, ".pdf/png\n", sep = "")
  }

  # ── Group-level ATT plot (x = treatment wave year) ──────────────────────────
  if (!is.null(agg_group)) {
    grp_df <- agg_rows[["group"]] %>% filter(!is.na(egt_year))

    p_grp <- ggplot(grp_df, aes(x = factor(egt_year), y = att)) +
      geom_hline(yintercept = 0, color = "black", linewidth = 0.4) +
      geom_errorbar(aes(ymin = lb_simult, ymax = ub_simult),
                    width = 0.2, color = "maroon", linewidth = 0.7) +
      geom_point(color = "maroon", size = 2.5) +
      labs(
        x     = "First-Treated Wave (Year)",
        y     = "Group-Averaged ATT",
        title = paste0("CS2021 Group ATTs — ", bline$label),
        caption = "95% CI. Callaway & Sant'Anna (2021). Treatment: Def. 1 (first PODES wave ≥ first MMI≥VI year)."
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

# ── Summary across baselines ───────────────────────────────────────────────────
cat("\n", strrep("=", 60), "\n")
cat("OVERALL ATT SUMMARY — simple aggregation (wave_num units, Definisi 1)\n")
cat(strrep("=", 60), "\n")
cat(sprintf("%-10s  %8s  %8s  %16s\n", "Baseline", "ATT", "SE", "95% CI"))
cat(strrep("-", 55), "\n")

for (tag in names(results)) {
  agg <- results[[tag]]$agg_simple
  if (!is.null(agg)) {
    lb <- agg$overall.att - 1.96 * agg$overall.se
    ub <- agg$overall.att + 1.96 * agg$overall.se
    cat(sprintf("%-10s  %8.4f  %8.4f  [%7.4f, %7.4f]\n",
                tag, agg$overall.att, agg$overall.se, lb, ub))
  }
}

cat("\nDone.\n  Figures: 5. output/figures/fig_csdid_*.pdf/png\n  Tables:  5. output/tables/tab_csdid_*.csv\n")
cat("\n01r_csdid.R  END ", format(Sys.time(), "%Y-%m-%d %H:%M:%S"), "\n")
cat(strrep("=", 60), "\n")

# ── Close log ──────────────────────────────────────────────────────────────────
sink(type = "message")
sink(type = "output")
close(log_con)
message("Log saved: 2. log/01r_csdid.log")
