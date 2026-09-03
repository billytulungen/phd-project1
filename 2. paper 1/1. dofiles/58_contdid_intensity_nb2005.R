# =============================================================================
# 58_contdid_intensity_nb2005.R
# Uji kelayakan Callaway-Goodman-Bacon-Sant'Anna (paket contdid 0.1.1) untuk
# dose-response intensitas guncangan. EKSPLORASI: tidak mengubah paper.
#
# HASIL: TIDAK LAYAK PADA VERSI PAKET SAAT INI. Lihat catatan di bawah.
#
# Pemetaan desain:
#   dosis  D = first_mmi - 6  (kelebihan intensitas di atas ambang kerusakan;
#                              tetap sepanjang waktu, seperti disyaratkan paket)
#   kohort G = onset_wave     (bergilir 3..8; kohort 2 selalu-terpapar dibuang)
#
# TEMUAN
#  1. Paket bekerja benar pada data simulasinya sendiri TANPA tambalan:
#     memulihkan ACRT 1.034 ketika dose_linear_effect = 1. Jadi kegagalan di
#     bawah bukan salah pemakaian dasar.
#  2. Dua bug nyata di dependensi ptetools harus ditambal agar sampai ke tahap
#     agregasi (lihat patch_lines di bawah):
#       - overall_weights(): perbandingan floating-point eksak sum(w) != 1
#       - process_dose_gt(): !all.equal(...) yang mengembalikan teks, bukan logis
#  3. Setelah ditambal, agregasi tetap gagal "non-conformable arrays" untuk
#     SETIAP konfigurasi multi-kohort (G3-G8; G3,G4; G3,G4,G7). Hanya berjalan
#     dengan SATU kohort (G4), yang membuang struktur bergilir itu sendiri.
#  4. Bahkan pada kasus yang berjalan, cek konsistensi internal paket meleset
#     (jalur biner -0.0028 vs jalur dosis -0.0088) dan SE ACRT 4e-04 tidak masuk
#     akal untuk 1.145 desa dengan luaran biner langka.
#  5. Kendala substantif terpisah dari paket: 12.008 dari 15.693 desa terpapar
#     ada di kohort 2 yang harus dibuang, dan kohort itu memuat hampir seluruh
#     massa dosis tinggi. Di G3-G8 dosis terkompresi (median 6.55, p90 7.49).
#
# KESIMPULAN: tinjau ulang saat contdid keluar dari alpha. Kontribusi konseptual
# CGBS (justifikasi formal untuk menarik pembacaan dose-response dan untuk
# membinerkan di MMI VI) tetap bisa dipakai tanpa paket ini.
# =============================================================================
suppressPackageStartupMessages({library(haven); library(dplyr); library(ptetools); library(contdid)})
set.seed(42)
R <- "/Users/billytulungen/PhD Project/2. paper 1"

patch_lines <- function(fname, find, nlines, repl) {
  f <- getFromNamespace(fname, "ptetools"); s <- deparse(body(f))
  i <- grep(find, s, fixed = TRUE); if (length(i) != 1) stop("pola tidak unik: ", fname)
  s <- append(s[-(i:(i + nlines - 1))], repl, after = i - 1)
  body(f) <- parse(text = paste(s, collapse = "\n"))[[1]]
  assignInNamespace(fname, f, ns = "ptetools"); cat("  ditambal:", fname, "\n")
}
patch_lines("overall_weights", "if (sum(out_weight) != 1)", 2,
  'if (abs(sum(out_weight) - 1) > 1e-8) stop("weights")')
patch_lines("process_dose_gt", "if (!all.equal(overall_att, weighted.mean(att.overall_gt, ", 4,
  c('{ .wm <- weighted.mean(att.overall_gt, w = o_weights$overall_weight)',
    '  if (!isTRUE(all.equal(overall_att, .wm)))',
    '    cat("  [cek internal] jalur biner =", round(overall_att,5),',
    '        " jalur dosis =", round(.wm,5), "\\n") }'))

p <- read_dta(file.path(R, "4. cleandata/analysis_panel_nb2005.dta")) |>
     filter(in_sample == 1) |> select(id_parent_2005, year_podes, conflict_any)
wmap <- c(`2005`=2, `2008`=3, `2011`=4, `2014`=5, `2018`=6, `2021`=7, `2024`=8)
p$wave_num <- unname(wmap[as.character(p$year_podes)]); p <- filter(p, !is.na(wave_num))
e <- read.csv(file.path(R, "3. temp/event_assignment_nb2005.csv"),
              colClasses = c(id_parent_2005 = "character")) |>
     filter(onset_wave >= 2, onset_wave <= 8) |> select(id_parent_2005, onset_wave, first_mmi)
d <- left_join(p, e, by = "id_parent_2005") |>
     mutate(G = ifelse(is.na(onset_wave), 0, onset_wave),
            D = ifelse(is.na(first_mmi), 0, first_mmi - 6)) |>
     filter(G != 2)
d$id <- as.integer(factor(d$id_parent_2005))
bal <- d |> count(id) |> filter(n == max(n)) |> pull(id)
db  <- as.data.frame(filter(d, id %in% bal))
cat("\ndesa:", length(bal), " baris:", nrow(db),
    " terpapar:", nrow(distinct(filter(db, G > 0), id)), "\n")
print(db |> distinct(id, G) |> count(G))

go <- function(lab, keep, deg = 1, kn = 0) {
  dat <- as.data.frame(filter(db, G %in% keep))
  cat("\n---------", lab, "| kohort:", paste(setdiff(keep, 0), collapse = ","),
      "| terpapar:", nrow(distinct(filter(dat, G > 0), id)), "\n")
  o <- try(cont_did(yname = "conflict_any", dname = "D", gname = "G", tname = "wave_num",
      idname = "id", data = dat, target_parameter = "level", aggregation = "dose",
      treatment_type = "continuous", dose_est_method = "parametric",
      degree = deg, num_knots = kn, control_group = "notyettreated",
      biters = 200, cband = FALSE), silent = TRUE)
  if (inherits(o, "try-error")) cat("  GAGAL:", conditionMessage(attr(o, "condition")), "\n")
  else { cat("  BERHASIL\n"); print(summary(o)) }
}
go("semua G3-G8", c(0,3,4,5,6,7,8))
go("G3+G4",       c(0,3,4))
go("G4 saja",     c(0,4))
cat("\n==== SELESAI ", format(Sys.time()), " ====\n")
