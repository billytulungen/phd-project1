# ==============================================================================
# 38_pretrends_power_nb2005.R   (baru, 2026-09-23)
#
# MENGAPA ADA. Naskah menyatakan spesifikasi preferensi LOLOS uji pra-tren
# (p=0,68 komposit, p=0,66 warga). Roth (2022) menunjukkan pernyataan itu hampir
# tidak bernilai tanpa DAYA ujinya: uji yang lemah selalu lolos. Analisis daya
# yang ada di naskah dijalankan pada estimasi Callaway-Sant'Anna, yaitu
# spesifikasi FE-gelombang yang justru DITOLAK dan BUKAN yang dipakai. Berkas
# ini menjalankannya pada spesifikasi preferensi itu sendiri.
#
# Masukan : 3. temp/hd37n_{b,V}_<outcome>.csv (tanpa kontrol, sama dengan
#           spesifikasi tabel level 17_gate_primary sesudah perbaikan 23 Sep)
# Keluaran: 5. output/tables/tab_pretrends_power_nb2005.tex
#           3. temp/pretrends_power.csv
#
# Suku `leadfar` (rel <= -5) DIBUANG dari vektor: ia sel ter-bin, bukan satu
# periode event-time, jadi tidak punya posisi pada tren linear. Yang dipakai
# adalah tiga lead interior, persis yang diuji bersama di naskah.
# ==============================================================================
suppressMessages({library(pretrends)})
root <- Sys.getenv("PROJECT_ROOT")
if (root == "") root <- "/Users/billytulungen/PhD Project/2. paper 1"
setwd(root)

KEEP <- c("leadfar","lead4","lead3","lead2","lag0","lag1","lag2","lag3","lag4")
USE  <- c("lead4","lead3","lead2","lag0","lag1","lag2","lag3","lag4")
TVEC <- c(-4,-3,-2, 0,1,2,3,4)
REF  <- -1

rows <- list()
LBL <- c(conflict_any = "Subtype composite", conflict_gate = "Mass-brawl gate",
         conflict_warga = "\\emph{Warga} subtype")
for (y in c("conflict_any","conflict_gate","conflict_warga")) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hd37n_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hd37n_V_%s.csv", y))); dimnames(V) <- NULL
  names(b) <- KEEP; dimnames(V) <- list(KEEP, KEEP)
  idx <- match(USE, KEEP)
  bb <- b[idx]; VV <- V[idx, idx]

  slope50 <- slope_for_power(sigma = VV, targetPower = 0.5, tVec = TVEC, referencePeriod = REF)
  slope80 <- slope_for_power(sigma = VV, targetPower = 0.8, tVec = TVEC, referencePeriod = REF)
  att     <- bb[["lag0"]]
  pr      <- pretrends(betahat = bb, sigma = VV, deltatrue = slope50 * (TVEC - REF),
                       tVec = TVEC, referencePeriod = REF)
  df <- pr$df_power
  cat(sprintf("\n=== %s ===\n", y)); print(df)
  cat(sprintf("  RESULT %s slope50 = %.5f per wave | lag0 = %.5f | waves-to-match = %.2f\n",
              y, slope50, att, abs(att)/slope50))
  powq <- function(c) pretrends(betahat = bb, sigma = VV, deltatrue = c*(TVEC-REF)^2,
                                tVec = TVEC, referencePeriod = REF)$df_power$Power[1]
  lo <- 0; hi <- 1
  while (powq(hi) < 0.5 && hi < 1e4) hi <- hi*2
  for (k in 1:40) { mid <- (lo+hi)/2; if (powq(mid) < 0.5) lo <- mid else hi <- mid }
  cq <- (lo+hi)/2
  prq <- pretrends(betahat = bb, sigma = VV, deltatrue = cq*(TVEC-REF)^2,
                   tVec = TVEC, referencePeriod = REF)
  dq <- prq$df_power
  cat(sprintf("  RESULT %s kuadratik c=%.6f power=%.3f LR=%.3f\n", y, cq, dq$Power[1], dq$`Likelihood.Ratio`[1]))
  rows[[length(rows)+1]] <- data.frame(
    outcome = y, slope50 = slope50, slope80 = slope80, lag0 = att,
    waves_to_match = abs(att)/slope50,
    power_at_slope50 = df$Power[1], BF = df$`Bayes.Factor`[1], LR = df$`Likelihood.Ratio`[1],
    quad_c = cq, quad_power = dq$Power[1], quad_LR = dq$`Likelihood.Ratio`[1])
  flush.console()
}
res <- do.call(rbind, rows)
write.csv(res, "3. temp/pretrends_power.csv", row.names = FALSE)
cat("\nTersimpan: 3. temp/pretrends_power.csv\n"); print(res)

# --- tabel LaTeX, dibangkitkan dari hasil di atas, tidak ada angka ter-hardcode
f <- function(x, d = 2) formatC(100*x, format = "f", digits = d)
L <- c("% tab_pretrends_power_nb2005.tex",
       "% DIBANGKITKAN OTOMATIS oleh 1. dofiles/38_pretrends_power_nb2005.R",
       "% JANGAN DIEDIT TANGAN.",
       "\\begin{tabular}{lcccccc}", "\\toprule",
       " & \\multicolumn{2}{c}{Trend detected} & & & \\multicolumn{2}{c}{Likelihood ratio} \\\\",
       "\\cmidrule(lr){2-3}\\cmidrule(lr){6-7}",
       "Outcome & half & 80\\% & Effect & Waves to & linear & quadratic \\\\",
       " & \\multicolumn{2}{c}{(points per wave)} & (points) & match it & & \\\\",
       "\\midrule")
for (i in seq_len(nrow(res))) {
  L <- c(L, sprintf("%s & %s & %s & %s & %.1f & %.2f & %.2f \\\\", LBL[[res$outcome[i]]],
                    f(res$slope50[i]), f(res$slope80[i]), f(abs(res$lag0[i])),
                    res$waves_to_match[i], res$LR[i], res$quad_LR[i]))
}
L <- c(L, "\\bottomrule",
  paste0("\\multicolumn{7}{p{0.95\\textwidth}}{\\footnotesize \\textit{Notes:} Power of the ",
    "pre-trend test under the preferred specification, computed with the \\texttt{pretrends} ",
    "package of \\citet{roth2022} on the three interior pre-exposure leads. Columns two and three ",
    "give the linear differential trend, in percentage points per wave, that the test would ",
    "reject with probability $0.5$ and $0.8$. The last column divides the exposure-wave effect by ",
    "the trend detected half the time: it is the number of waves such a trend would need in order ",
    "to accumulate to the estimated effect, so a small number means passing the pre-test carries ",
    "little information. The binned endpoint is excluded because it occupies no single position in ",
    "event time. The likelihood ratio is the likelihood of the observed coefficients under the ",
    "hypothesised trend relative to under parallel trends, so a value below one favours parallel ",
    "trends and a value above one favours the trend. The quadratic column repeats the exercise for a ",
    "convex violation calibrated to the same power, because mean reversion, the competing account the ",
    "appendix names, is not linear. The Bayes factor the package also returns is omitted: at a fixed ",
    "target power it is constant across outcomes by construction and carries no information here.}\\\\"),
  "\\end{tabular}")
writeLines(L, "5. output/tables/tab_pretrends_power_nb2005.tex")
file.copy("5. output/tables/tab_pretrends_power_nb2005.tex",
          "6. paper/tables/tab_pretrends_power_nb2005.tex", overwrite = TRUE)
cat("Tabel ditulis: 5. output/tables/tab_pretrends_power_nb2005.tex\n")

# ==============================================================================
# FIGUR. Paket pretrends mengembalikan ggplot siap pakai (event_plot dan
# event_plot_pretest), tetapi keduanya satu-outcome dan bergaya default. Yang
# informatif di sini justru KONTRASNYA: pada gate tren yang luput separuh waktu
# kecil relatif terhadap efeknya, pada warga tidak. Jadi kita pakai
# df_eventplot yang sama lalu gambar dua panel sendiri, tanpa dependensi baru.
# ==============================================================================
suppressMessages({library(ggplot2)})

PANEL <- c(conflict_gate = "Mass-brawl gate", conflict_warga = "Warga subtype")
dfs <- list()
for (y in names(PANEL)) {
  b <- as.numeric(unlist(read.csv(sprintf("3. temp/hd37n_b_%s.csv", y))))
  V <- as.matrix(read.csv(sprintf("3. temp/hd37n_V_%s.csv", y))); dimnames(V) <- NULL
  names(b) <- KEEP; dimnames(V) <- list(KEEP, KEEP)
  i <- match(USE, KEEP)
  s <- slope_for_power(sigma = V[i,i], targetPower = 0.5, tVec = TVEC, referencePeriod = REF)
  pr <- pretrends(betahat = b[i], sigma = V[i,i], deltatrue = s*(TVEC-REF),
                  tVec = TVEC, referencePeriod = REF)
  d <- pr$df_eventplot
  d$panel <- PANEL[[y]]
  dfs[[length(dfs)+1]] <- d
}
D <- do.call(rbind, dfs)
D$panel <- factor(D$panel, levels = unname(PANEL))
D$lo <- D$betahat - 1.96*D$se
D$hi <- D$betahat + 1.96*D$se

# Tiga seri, mengikuti pretrends::pretrends() yang mengembalikan
# event_plot (dua seri) dan event_plot_pretest (tiga). Yang ketiga,
# meanAfterPretesting, justru inti argumen Roth: itulah bentuk event study yang
# DIHARAPKAN muncul kalau tren hipotetis itu benar DAN pre-test-nya lolos. Kalau
# ia mirip koefisien yang benar-benar diamati, lolos pre-test tidak memberi tahu
# apa pun. Versi pertama figur ini hanya menggambar dua seri dan menghilangkannya.
LV <- c("est","trend","postpre")
LEG <- c(est     = "Estimated coefficients, 95% CI",
         trend   = "Hypothesized trend",
         postpre = "Expectation after pre-testing")
E <- rbind(
  data.frame(t = D$t, y = D$betahat,             panel = D$panel, series = "est"),
  data.frame(t = D$t, y = D$deltatrue,           panel = D$panel, series = "trend"),
  data.frame(t = D$t, y = D$meanAfterPretesting, panel = D$panel, series = "postpre"))
E$series <- factor(E$series, levels = LV)
CI <- subset(E, series == "est")
CI$lo <- D$lo[match(paste(CI$t, CI$panel), paste(D$t, D$panel))]
CI$hi <- D$hi[match(paste(CI$t, CI$panel), paste(D$t, D$panel))]

p <- ggplot(E, aes(x = t, y = y, colour = series, shape = series, linetype = series)) +
  geom_hline(yintercept = 0, colour = "grey55", linewidth = 0.3) +
  geom_vline(xintercept = -1, colour = "grey80", linetype = "dotted", linewidth = 0.3) +
  geom_line(data = subset(E, series != "est"), linewidth = 0.55) +
  geom_errorbar(data = CI, aes(ymin = lo, ymax = hi),
                width = 0.12, linewidth = 0.4, linetype = "solid", show.legend = FALSE) +
  geom_point(size = 1.7) +
  facet_wrap(~ panel, nrow = 1) +
  scale_x_continuous(breaks = TVEC) +
  scale_colour_manual(values = c(est = "grey10", trend = "#8c1515", postpre = "#1f5c99"),
                      breaks = LV, labels = LEG, name = NULL) +
  scale_shape_manual(values = c(est = 16, trend = 17, postpre = 1),
                     breaks = LV, labels = LEG, name = NULL) +
  scale_linetype_manual(values = c(est = "blank", trend = "dashed", postpre = "dotdash"),
                        breaks = LV, labels = LEG, name = NULL) +
  labs(x = "Waves relative to first exposure", y = "Effect on reported conflict") +
  theme_bw(base_size = 10) +
  theme(panel.grid.minor = element_blank(),
        strip.background = element_rect(fill = "grey93", colour = NA),
        strip.text = element_text(face = "bold"),
        legend.position = "bottom", legend.margin = margin(t = -4),
        legend.key.width = unit(22, "pt"))

dir.create("6. paper/figures", showWarnings = FALSE, recursive = TRUE)
ggsave("5. output/figures/fig_pretrends_power_nb2005.pdf", p, width = 7.2, height = 3.6)
file.copy("5. output/figures/fig_pretrends_power_nb2005.pdf",
          "6. paper/figures/fig_pretrends_power_nb2005.pdf", overwrite = TRUE)
cat("Figur ditulis: 5. output/figures/fig_pretrends_power_nb2005.pdf\n")
