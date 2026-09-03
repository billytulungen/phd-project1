# =============================================================================
# 61_contdid_logpga_nb2005.R
# contdid (Callaway-Goodman-Bacon-Sant'Anna) dengan DOSIS KARDINAL = log10(PGA).
# Alasan: MMI ordinal dan log-linear terhadap guncangan fisik; di data ini
#   first_mmi = 2.813*log10(PGA) + 3.043, r = 0.939.
#   Turunan ACRT terhadap MMI karenanya tidak berskala fisik; terhadap log PGA
#   ia bermakna: "efek per satuan log percepatan tanah".
# EKSPLORASI: tidak dimasukkan ke paper.
# =============================================================================
suppressPackageStartupMessages({library(haven); library(dplyr); library(ptetools); library(contdid)})
set.seed(42)
R <- "/Users/billytulungen/PhD Project/2. paper 1"

# tambalan dua bug ptetools (lihat 58_contdid_intensity_nb2005.R)
patch_lines <- function(fname, find, nlines, repl) {
  f <- getFromNamespace(fname, "ptetools"); s <- deparse(body(f))
  i <- grep(find, s, fixed = TRUE); if (length(i) != 1) stop("pola tidak unik: ", fname)
  s <- append(s[-(i:(i + nlines - 1))], repl, after = i - 1)
  body(f) <- parse(text = paste(s, collapse = "\n"))[[1]]
  assignInNamespace(fname, f, ns = "ptetools")
}
patch_lines("overall_weights", "if (sum(out_weight) != 1)", 2,
  'if (abs(sum(out_weight) - 1) > 1e-8) stop("weights")')
patch_lines("process_dose_gt", "if (!all.equal(overall_att, weighted.mean(att.overall_gt, ", 4,
  c('{ .wm <- weighted.mean(att.overall_gt, w = o_weights$overall_weight)',
    '  if (!isTRUE(all.equal(overall_att, .wm)))',
    '    cat("  [cek internal] biner =", round(overall_att,5), " dosis =", round(.wm,5), "\\n") }'))
cat("tambalan ptetools terpasang\n")

# ---- panel ----
p <- read_dta(file.path(R,"4. cleandata/analysis_panel_nb2005.dta")) |>
     filter(in_sample == 1) |> select(id_parent_2005, year_podes, conflict_any, conflict_warga)
wmap <- c(`2005`=2,`2008`=3,`2011`=4,`2014`=5,`2018`=6,`2021`=7,`2024`=8)
p$wave_num <- unname(wmap[as.character(p$year_podes)]); p <- filter(p, !is.na(wave_num))

# ---- dosis kardinal: log10 PGA pada gempa paparan pertama ----
e   <- read.csv(file.path(R,"3. temp/event_assignment_nb2005.csv"), colClasses=c(id_parent_2005="character"))
pga <- read.csv(file.path(R,"4. cleandata/pga_event_raw.csv"), colClasses=c(id_parent_2003="character")) |>
       rename(id_parent_2005 = id_parent_2003, first_event_id = event_id)
e_all <- e |> filter(onset_wave >= 2, onset_wave <= 8)      # SEMUA desa terpapar
e <- e_all |>
     left_join(pga |> select(id_parent_2005, first_event_id, pga_mean_event),
               by = c("id_parent_2005","first_event_id")) |>
     filter(!is.na(pga_mean_event), pga_mean_event > 0)
# desa terpapar TANPA PGA harus DIBUANG, bukan dianggap never-treated
drop_ids <- setdiff(e_all$id_parent_2005, e$id_parent_2005)
cat("desa terpapar tanpa PGA (dibuang):", length(drop_ids), "\n")
lo <- min(log10(e$pga_mean_event))
e$dose_pga <- log10(e$pga_mean_event) - lo          # 0 = desa terpapar paling ringan
cat("desa terpapar dengan PGA:", nrow(e),
    " | dosis 0 ..", round(max(e$dose_pga),3), "(satu satuan = PGA x 10)\n")

d <- p |> filter(!id_parent_2005 %in% drop_ids) |>
     left_join(e |> select(id_parent_2005, onset_wave, dose_pga), by="id_parent_2005") |>
     mutate(G = ifelse(is.na(onset_wave), 0, onset_wave),
            D = ifelse(is.na(dose_pga), 0, dose_pga)) |>
     filter(G != 2) |>
     filter(!is.na(conflict_any), !is.na(conflict_warga))
d$id <- as.integer(factor(d$id_parent_2005))
bal <- d |> count(id) |> filter(n == max(n)) |> pull(id)
db  <- as.data.frame(filter(d, id %in% bal))
cat("desa:", length(bal), " terpapar:", nrow(distinct(filter(db,G>0), id)), "\n")
print(db |> distinct(id,G) |> count(G))

# ---- coba beberapa konfigurasi struktural ----
go <- function(lab, keep_g, keep_t, tp="level", deg=1, kn=0) {
  dat <- as.data.frame(filter(db, G %in% keep_g, wave_num %in% keep_t))
  nT  <- nrow(distinct(filter(dat, G>0), id))
  cat("\n=====", lab, "| kohort", paste(setdiff(keep_g,0),collapse=","),
      "| gelombang", paste(range(keep_t),collapse="-"), "| terpapar", nT, "\n")
  o <- try(cont_did(yname="conflict_any", dname="D", gname="G", tname="wave_num", idname="id",
      data=dat, target_parameter=tp, aggregation="dose", treatment_type="continuous",
      dose_est_method="parametric", degree=deg, num_knots=kn,
      control_group="notyettreated", biters=200, cband=FALSE), silent=TRUE)
  if (inherits(o,"try-error")) cat("  GAGAL:", conditionMessage(attr(o,"condition")), "\n")
  else { cat("  BERHASIL\n"); print(summary(o)); saveRDS(o, paste0("/tmp/cdp_",lab,".rds")) }
  invisible(o)
}
go("penuh",     3:8,     2:8)
go("G34_w25",   c(3,4),  2:5)
go("G34_w24",   c(3,4),  2:4)
go("G3_w23",    3,       2:3)
go("G78_w68",   c(7,8),  6:8)
cat("\n==== SELESAI ", format(Sys.time()), " ====\n")
