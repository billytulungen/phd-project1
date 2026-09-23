# ==============================================================================
# 40_honestdid_figure_nb2005.R   (baru, 2026-09-23)
#
# MENGAPA ADA. README HonestDiD menempatkan
# createSensitivityPlot_relativeMagnitudes() sebagai cara kanonik menyajikan
# analisis sensitivitas, dan naskah menyebut batas HonestDiD sebagai "the
# constraint that actually binds". Tetapi naskah hanya punya TABEL. Tiga figur
# fig_honestdid_* yang ada di disk bertanggal 29 Jun / 3 Jul, yaitu SEBELUM
# panel dibangun ulang 11 Sep, dan tidak satu pun dicetak; keduanya untuk dCdH
# atau SD, bukan untuk spesifikasi preferensi.
#
# Berkas ini membuat figur itu untuk spesifikasi preferensi, dua kelas
# restriksi berdampingan (relative magnitudes dan smoothness), memakai
# constructOriginalCS() untuk interval aslinya persis seperti README.
#
# Masukan : 3. temp/hd37n_{b,V}_<outcome>.csv (tanpa kontrol, = spesifikasi
#           tabel level 17_gate_primary sesudah perbaikan 23 Sep)
# Keluaran: 5. output/figures/fig_honestdid_preferred_nb2005.pdf
#           3. temp/honestdid_preferred_grid.csv
# ==============================================================================
suppressMessages({library(HonestDiD); library(ggplot2)})
root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

KEEP <- c("leadfar","lead4","lead3","lead2","lag0","lag1","lag2","lag3","lag4")
NPRE <- 4L; NPOST <- 5L
MBAR <- c(0, 0.25, 0.5, 0.75, 1)
MSD  <- c(0, 0.005, 0.010, 0.015, 0.020)
PANEL <- c(conflict_gate = "Mass-brawl gate", conflict_any = "Subtype composite")

# DUA TARGET. [2026-09-23] Versi pertama figur ini hanya menggambar target
# periode-pasca-pertama, padahal naskah (:1160) mengakui bahwa target AGREGAT
# memuat nol sudah di Mbar=0,25, yaitu lebih lemah. Figur yang hanya memuat
# target yang lebih menguntungkan sementara prosa mengakui yang lebih lemah
# adalah asimetri yang wajar dibaca wasit sebagai selektif. Keduanya digambar.
TARGET <- c(first = "First post-exposure effect", agg = "Aggregated ATT")

out <- list()
for (y in names(PANEL)) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hd37n_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hd37n_V_%s.csv", y))); dimnames(V) <- NULL
  names(b) <- KEEP; dimnames(V) <- list(KEEP, KEEP)
  for (tg in names(TARGET)) {
    lv <- if (tg == "first") basisVector(1, NPOST) else matrix(rep(1/NPOST, NPOST), ncol = 1)

    orig <- constructOriginalCS(betahat = b, sigma = V,
                                numPrePeriods = NPRE, numPostPeriods = NPOST, l_vec = lv)
    rm_ <- createSensitivityResults_relativeMagnitudes(
              betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
              l_vec = lv, Mbarvec = MBAR)
    sd_ <- createSensitivityResults(
              betahat = b, sigma = V, numPrePeriods = NPRE, numPostPeriods = NPOST,
              l_vec = lv, Mvec = MSD)
    brk <- function(d, m) { ok <- d$ub < 0 | d$lb > 0; if (any(ok)) max(m[ok]) else NA }
    cat(sprintf("  RESULT %-14s %-5s orig=[%.4f,%.4f]  RM breakdown<=%s  SD breakdown<=%s\n",
                y, tg, orig$lb, orig$ub,
                format(brk(rm_, rm_$Mbar)), format(brk(sd_, sd_$M)))); flush.console()

    mk <- function(d, m, cls) data.frame(m = m, lb = d$lb, ub = d$ub, panel = PANEL[[y]],
                                         cls = cls, target = TARGET[[tg]], kind = "robust")
    o  <- function(m, cls) data.frame(m = m, lb = orig$lb, ub = orig$ub, panel = PANEL[[y]],
                                      cls = cls, target = TARGET[[tg]], kind = "original")
    out[[length(out)+1]] <- rbind(
      o(-0.25, "Relative magnitudes"), mk(rm_, rm_$Mbar, "Relative magnitudes"),
      o(-0.005, "Smoothness"),         mk(sd_, sd_$M,   "Smoothness"))
  }
}
D <- do.call(rbind, out)
D$panel <- factor(D$panel, levels = unname(PANEL))
D$target <- factor(D$target, levels = unname(TARGET))
write.csv(D, "3. temp/honestdid_preferred_grid.csv", row.names = FALSE)

# TATA LETAK. Dua target TIDAK boleh ditumpuk di posisi x yang sama: interval
# target agregat jauh lebih lebar dan akan mendominasi skala sehingga target
# periode-pertama tampak rata. Target jadi dimensi FACET tersendiri. Hanya gate
# yang digambar, karena ia outcome primer dan komposit berperilaku sama persis
# (breakdown RM 0,25 dan SD 0 untuk keduanya, di kedua target); catatan figur
# menyatakan itu supaya pembaca tidak mengira komposit disembunyikan.
Dg <- subset(D, panel == PANEL[["conflict_gate"]])

p <- ggplot(Dg, aes(x = m, ymin = lb, ymax = ub, colour = kind)) +
  geom_hline(yintercept = 0, colour = "grey55", linewidth = 0.3) +
  geom_errorbar(width = 0, linewidth = 1.1) +
  # scales="free": sumbu Y juga bebas per BARIS. Dengan skala y bersama,
  # interval target agregat yang jauh lebih lebar memaksa sumbu ke +-0,2 dan
  # membuat baris target periode-pertama tergencet rata sehingga breakdown-nya
  # tak terlihat. Keduanya estimand BERBEDA dan tidak seharusnya dibandingkan
  # dengan mata secara vertikal; catatan figur menyatakan itu.
  facet_grid(target ~ cls, scales = "free", switch = "x") +
  scale_colour_manual(values = c(original = "#1f5c99", robust = "grey15"),
                      labels = c(original = "Original CI", robust = "Robust CI"),
                      breaks = c("original","robust"), name = NULL) +
  labs(x = expression(paste("Restriction: ", bar(M), " (relative magnitudes) or ", M, " (smoothness)")),
       y = "Effect on reported conflict") +
  theme_bw(base_size = 10) +
  theme(panel.grid.minor = element_blank(),
        strip.background = element_rect(fill = "grey93", colour = NA),
        strip.text = element_text(face = "bold"),
        strip.placement = "outside",
        legend.position = "bottom", legend.margin = margin(t = -4))

dir.create("6. paper/figures", showWarnings = FALSE, recursive = TRUE)
ggsave("5. output/figures/fig_honestdid_preferred_nb2005.pdf", p, width = 7.2, height = 4.4)
file.copy("5. output/figures/fig_honestdid_preferred_nb2005.pdf",
          "6. paper/figures/fig_honestdid_preferred_nb2005.pdf", overwrite = TRUE)
cat("Figur ditulis: 5. output/figures/fig_honestdid_preferred_nb2005.pdf\n")
