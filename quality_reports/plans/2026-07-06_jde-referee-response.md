# Revision Plan: JDE Referee Assessment Response (Paper 1)

## Context

User memberikan penilaian referee-level dengan 6 kelemahan. Poin absorbing-treatment sudah selesai (sesi sebelumnya). Sisanya:
1. "Effectively eliminate conflict risk" = overselling (desk-reject risk)
2. ACLED "corroborates" terlalu kuat, tidak konsisten dengan hasilnya sendiri (ACLED naik)
3. Mekanisme belum langsung: butuh bukti contact disruption / monitoring / community activity, bukan hanya theft-discrimination
4. b2003 failure + G6 positive cohort butuh diagnostic lebih meyakinkan (apakah hasil bergantung nb2005 + kohort Padang 2009?)
5. Figur event study tidak menampilkan pre-treatment; estimator comparison harus tabel + gambar
6. Positioning JDE: "so what for development?" belum tajam

**Temuan kritis saat eksplorasi:**
- **Figur event study SALAH GAMBAR**: `fig_eventstudy_csdid_nb2005.pdf` ternyata plot group-ATT (G4, G5, G7, G8, GAverage) untuk outcome *warga*, BUKAN event study — padahal caption main.tex mengklaim "Dynamic ATT event-time, composite outcome, Pre-trend p=0.64, N=223,026". Mismatch caption-vs-gambar = critical.
- **Bukti mekanisme langsung SUDAH ADA** di log terverifikasi `2. log/09_mech_fresh_firststage_nb2005.log` tapi belum pernah masuk paper: gotong_any +0.0221*** (t=6.09, csdid pre-trend clean p=0.66), ihs_linmas +0.1113*** (t=6.78, penjaga desa naik), ln_worship −0.0183*** (tempat ibadah turun = contact venues), siskam_build & ihs_tki (csdid pre-trend FAIL → disclose/downgrade), crime_theft +0.057*** (sudah di paper).

## Steps (urutan eksekusi)

### Step 1 — Regenerate event-study figure (CRITICAL fix)
File baru: `1. dofiles/10_eventstudy_estcomp_figs_nb2005.do` (brace-free untuk stata-mcp)
- Load panel absorbing windowed (pola dari `08_robust_extra_absorbing_nb2005.do`), run `csdid conflict_any $ctrl_base, ivar time(wave_num) gvar(g_wave) method(dripw) notyet`
- `estat event` → `csdid_plot` dengan sumbu event-time (Tm4..Tp4) sehingga pre-treatment TERLIHAT; title/subtitle benar (composite outcome)
- Export → `5. output/figures/fig_eventstudy_csdid_nb2005.pdf` (nama sama, caption main.tex sudah benar untuk versi baru; verifikasi visual via Read)
- Cek `graphicspath` main.tex agar figur terbaca dari lokasi benar

### Step 2 — Estimator-comparison forest plot (permintaan eksplisit user)
Dalam do-file yang sama: `coefplot` manual dari 7 estimasi terverifikasi di `tab_estimator_comparison.tex` (TWFE ctrl −0.0266/0.0034; TWFE bal −0.0203/0.0025; CS −0.0288/0.0087; SA −0.0242/0.0044; dCdH-abs −0.0241/0.0044; TWFE D_int −0.0200/0.0028; dCdH-switch −0.0214/0.0042) → `fig_estimator_comparison_nb2005.pdf`; insert di Results setelah tabel estimator comparison.

### Step 3 — Direct mechanism table + subsection (jawaban "mekanisme belum langsung")
File baru: `1. dofiles/09_mech_direct_nb2005.do`
- Re-run TWFE untuk gotong_any, ihs_linmas, ln_worship, siskam_build, ihs_tki (+ csdid untuk ihs_linmas & ln_worship yang belum/perlu konfirmasi; ekstraksi bersih Pre_avg/Post_avg per outcome — log lama ambigu blok-ke-outcome)
- Generate `tab_mechanism_direct_nb2005.tex` (via file write dari Stata): Panel A "channel-consistent, clean pre-trends": gotong_any ↑, ihs_linmas ↑, ln_worship ↓; Panel B "not interpretable (pre-trend fails)": siskam_build, ihs_tki — disclosed jujur
- Subsection baru di Mechanisms sebelum heterogeneity: "Direct Evidence on Contact and Coordination Inputs" — narasi: venue kontak (worship) turun = contact disruption; penjaga desa (linmas) naik & aktivitas kolektif (gotong royong) naik = monitoring/coordination surge; heterogeneity police/road diturunkan jadi corroborating, bukan andalan
- Semua angka dari log run baru (verify-after)

### Step 4 — Soften "effectively eliminate" (4 lokasi)
- Abstract, intro (temuan utama), Results magnitude paragraph, Conclusion: ganti dengan "an effect comparable in magnitude to the entire baseline hazard" + relative-risk caveat tetap; hapus frasa "effectively eliminate"

### Step 5 — ACLED consistency + turunkan penekanan
- Intro kontribusi: "ACLED corroborate the pattern" → "and independent newspaper event data (ACLED), read at the event level, do not overturn this pattern"
- Scan semua "corroborat*" terkait ACLED; pastikan konsisten "does not overturn / consistent with composition"

### Step 6 — b2003/G6 diagnostics + not-only-Padang
- Hitung share-weighted cohort average EXCLUDING G4 dari Panel B appendix (ambil cohort share dari log `diag_g6_nocontrols_nb2005` / `estat group`; jika tak ada, re-run singkat) → tambah 2-3 kalimat di "Group-level heterogeneity": efek tidak hanya Padang (G7 −5.1*** tanpa kontrol, dsb.)
- Perjelas 1 paragraf: pilihan nb2005 vs b2003 didisiplinkan diagnostik pre-trend (bukan hasil); PODES 2003 tetap dipakai di b2003 appendix — bukan dibuang diam-diam

### Step 7 — JDE positioning ("so what for development")
- Intro: pertajam 1 paragraf framing development: shock fisik mengubah teknologi collective action/violence + peran state presence & disaster governance di negara berkembang (bukan sekadar disaster-conflict correlation); Conclusion: 1-2 kalimat implikasi disaster governance
- Ikuti style guide (we, no em-dash, question-led)

### Step 8 — Compile + verifikasi
- pdflatex ×2 + bibtex; zero undefined refs/citations
- Verifikasi visual figur baru (Read PDF): pre-treatment terlihat di event study
- Simpan plan ke `quality_reports/plans/2026-07-06_jde-referee-response.md` + session log; update memory

## Files
- Edit: `6. paper/main.tex`
- Baru: `1. dofiles/10_eventstudy_estcomp_figs_nb2005.do`, `1. dofiles/09_mech_direct_nb2005.do`
- Generated: `fig_eventstudy_csdid_nb2005.pdf` (regen), `fig_estimator_comparison_nb2005.pdf`, `tables/tab_mechanism_direct_nb2005.tex`
- Reuse: pola build panel dari `08_robust_extra_absorbing_nb2005.do`; mechanism panel dari `09_build_mech_fresh.py` output (sudah ada)

## Risks
- csdid pada 274k obs lambat (pernah jalan, ~ok); csdid_plot event-time perlu dicek hasilnya visual
- ihs_linmas/ln_worship csdid pre-trend bisa fail → turunkan ke Panel B, disclose jujur (tidak fatal; TWFE+gotong_any+worship cukup)
- Log lama blok csdid ambigu → itulah alasan re-run dengan ekstraksi eksplisit per outcome

## Verification
- Setiap angka baru: dari log Stata MCP run ini, bukan dari log lama
- Figur: Read PDF untuk konfirmasi pre-treatment terlihat + label benar
- LaTeX: compile bersih, caption cocok dengan isi gambar
