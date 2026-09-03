# 58_contdid_intensity_nb2005.R
# Uji kelayakan: Callaway-Goodman-Bacon-Sant'Anna (contdid) untuk dose-response
# intensitas guncangan. TIDAK mengubah paper; ini eksplorasi.
#   dosis  = first_mmi (MMI pada paparan merusak pertama, tetap sepanjang waktu)
#   kohort = onset_wave (bergilir)
suppressPackageStartupMessages({library(haven); library(dplyr); library(contdid)})
R <- "/Users/billytulungen/PhD Project/2. paper 1"
set.seed(42)

cat("==== contdid intensity — ", format(Sys.time()), " ====\n")

p <- read_dta(file.path(R, "4. cleandata/analysis_panel_nb2005.dta")) |>
  filter(in_sample == 1) |>
  select(id_parent_2005, year_podes, conflict_any, conflict_warga)

wmap <- c(`2005`=2, `2008`=3, `2011`=4, `2014`=5, `2018`=6, `2021`=7, `2024`=8)
p$wave_num <- unname(wmap[as.character(p$year_podes)])
p <- filter(p, !is.na(wave_num))
cat("baris in_sample dengan wave terpetakan :", nrow(p), "\n")

e <- read.csv(file.path(R, "3. temp/event_assignment_nb2005.csv"),
              colClasses = c(id_parent_2005="character")) |>
  filter(onset_wave >= 2, onset_wave <= 8) |>
  select(id_parent_2005, onset_wave, first_mmi)
cat("desa terpapar di event_assignment      :", nrow(e), "\n")

d <- left_join(p, e, by = "id_parent_2005") |>
  mutate(G = ifelse(is.na(onset_wave), 0, onset_wave),
         D = ifelse(is.na(first_mmi),  0, first_mmi - 6))  # kelebihan intensitas di atas ambang kerusakan

# kohort 2 selalu-terpapar: tidak punya pra-periode, dibuang seperti di paper
d <- filter(d, G != 2)
d$id <- as.integer(factor(d$id_parent_2005))

cat("\n-- komposisi setelah membuang kohort 2 --\n")
print(d |> distinct(id, G) |> count(G) |> rename(desa = n))
cat("\ndosis di antara terpapar (G>0):\n")
print(summary(d |> distinct(id, G, D) |> filter(G > 0) |> pull(D)))

# panel seimbang: desa yang terobservasi di ketujuh gelombang
bal <- d |> count(id) |> filter(n == max(n)) |> pull(id)
db  <- filter(d, id %in% bal)
cat("\ndesa panel seimbang :", length(bal), " baris:", nrow(db), "\n")
cat("terpapar di panel seimbang :", db |> distinct(id,G) |> filter(G>0) |> nrow(), "\n\n")

run <- function(y, dat, target, agg, lab) {
  cat("\n========== ", lab, " | ", y, " | ", target, "/", agg, "\n")
  out <- try(cont_did(yname = y, dname = "D", gname = "G", tname = "wave_num",
                      idname = "id", data = as.data.frame(dat),
                      target_parameter = target, aggregation = agg,
                      treatment_type = "continuous", dose_est_method = "parametric",
                      degree = 3, num_knots = 1, control_group = "notyettreated",
                      biters = 200, cband = FALSE, allow_unbalanced_panel = FALSE),
             silent = TRUE)
  if (inherits(out, "try-error")) { cat("GAGAL: ", conditionMessage(attr(out,"condition")), "\n"); return(NULL) }
  print(summary(out)); invisible(out)
}

r1 <- run("conflict_any",   db, "level", "dose", "seimbang")
r2 <- run("conflict_any",   db, "slope", "dose", "seimbang")
r3 <- run("conflict_warga", db, "level", "dose", "seimbang")

cat("\n==== SELESAI ", format(Sys.time()), " ====\n")
