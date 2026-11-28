"""
r02_catatan_bh.py  (v2_fable; deviation D126; report tables only, no estimation)
-----------------
Builds the LaTeX tables and number macros of the note "Cek asumsi Borusyak-Hull" from the q10 CSVs and the Stata
cross-check log (q10b_stata_cek.log). Every number in the note comes from here.
Input : 5. output/tables/q10_*.csv; 2. log/q10b_stata_cek.log
Output: quality_reports/laporan_promotor_2026-11-24/{tab_bh_*.tex, angka_bh.tex}
"""
import re
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path(__file__).resolve().parent.parent
TAB = V2 / "5. output/tables"
OUT = V2 / "quality_reports/laporan_promotor_2026-11-24"
LOGS = V2 / "2. log/q10b_stata_cek.log"
PROV = {"11": "Aceh", "12": "Sumatera Utara", "13": "Sumatera Barat", "14": "Riau", "15": "Jambi", "16": "Sumatera Selatan", "17": "Bengkulu",
        "18": "Lampung", "19": "Kep. Bangka Belitung", "21": "Kep. Riau", "31": "DKI Jakarta", "32": "Jawa Barat", "33": "Jawa Tengah",
        "34": "DI Yogyakarta", "35": "Jawa Timur", "36": "Banten", "51": "Bali", "52": "Nusa Tenggara Barat", "53": "Nusa Tenggara Timur",
        "61": "Kalimantan Barat", "62": "Kalimantan Tengah", "63": "Kalimantan Selatan", "64": "Kalimantan Timur", "65": "Kalimantan Utara",
        "71": "Sulawesi Utara", "72": "Sulawesi Tengah", "73": "Sulawesi Selatan", "74": "Sulawesi Tenggara", "75": "Gorontalo",
        "76": "Sulawesi Barat", "81": "Maluku", "82": "Maluku Utara", "91": "Papua Barat", "94": "Papua"}
ZONA = {"sum": "Sumatra--Jawa (Sunda)", "hal": "Halmahera", "phi": "Filipina", "png": "Papua Nugini--New Britain", "sol": "Solomon",
        "sul": "Sulawesi", "cot": "Cotabato", "luar_slab": "di luar zona Slab2", "man": "Manila", "semua": "semua zona"}
IDX = {"PGA_R": "3", "PGA_RT": "5"}
MAC = {}


def f(x, d=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "--"
    s = f"{x:,.{d}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s.replace("-", "$-$") if s.startswith("-") else s


def fi(n):
    return f"{int(n):,}".replace(",", ".")


def fp(p):
    return "<0,001" if p < 0.001 else f(p, 3)


def bt(p):
    return "" if not np.isfinite(p) else "^{***}" if p < 0.01 else "^{**}" if p < 0.05 else "^{*}" if p < 0.10 else ""


def fb(b, p, d=2):
    """Coefficient with stars in math mode; decimal comma braced so LaTeX adds no space after it."""
    return f"${f(b, d).replace('$', '').replace(',', '{,}')}{bt(p)}$"


def mac(name, val):
    assert re.fullmatch(r"[A-Za-z]+", name), name
    MAC[name] = val


def table(path, cols, head, rows, note, size="small", sep=None):
    """Tabular plus note only; the caption and float are in the note's .tex file."""
    t = [rf"\{size}" + (rf"\setlength{{\tabcolsep}}{{{sep}}}" if sep else ""), rf"\begin{{tabular}}{{{cols}}}", r"\toprule", head + r" \\", r"\midrule"]
    t += [r + r" \\" if not r.startswith("\\") else r for r in rows]
    t += [r"\bottomrule", r"\end{tabular}", rf"\par\smallskip\parbox{{0.96\linewidth}}{{\footnotesize {note}}}"]
    (OUT / path).write_text("\n".join(t) + "\n")


# ── (A) mu ───────────────────────────────────────────────────────────────────────────────────────────────────
A = pd.read_csv(TAB / "q10_1_mu.csv").set_index("kode")
for k in IDX:
    s = "Tiga" if k == "PGA_R" else "Lima"
    mac(f"muKor{s}", f(A.loc[k, "kor_mu_eksak_simulasi"], 4))
    mac(f"muRms{s}", f(A.loc[k, "rms_selisih_per_sd"], 3))
    mac(f"muVar{s}", f(100 * A.loc[k, "pangsa_var_G_dijelaskan_mu"], 0))
    mac(f"muKorG{s}", f(A.loc[k, "kor_G_mu"], 2))

# ── (D) IV and CI ────────────────────────────────────────────────────────────────────────────────────────────
D = pd.read_csv(TAB / "q10_5_iv_ci.csv")
rows = []
for k in IDX:
    for sn in ("2011-2024", "tanpa 2021"):
        for sp in (1, 2):
            r = D[(D.kode == k) & (D.sampel == sn) & (D.spek == sp)].iloc[0]
            ci = f"[{f(r.ci_iv_bawah)}; {f(r.ci_iv_atas)}]" + ("" if r.ci_tersambung else "$^{a}$") + ("$^{b}$" if r.ci_menyentuh_batas_grid else "")
            old = f"[{f(r.pita_lama_rf_bawah)}; {f(r.pita_lama_rf_atas)}]"
            rows.append(f"{IDX[k]} & {sn.replace('tanpa', 'tanpa')} & {sp} & {fb(r.b_rf, r.p_ri_rf)} & {fp(r.p_ri_rf)} & {old} & {fb(r.b_iv, r.p_ri_rf)} & {fp(r.p_ri_iv_b0)} & {ci}")
            if sn == "2011-2024" and sp == 2:
                s = "Tiga" if k == "PGA_R" else "Lima"
                mac(f"ciLo{s}", f(r.ci_iv_bawah))
                mac(f"ciHi{s}", f(r.ci_iv_atas))
                mac(f"ivB{s}", f(r.b_iv))
                mac(f"rfB{s}", f(r.b_rf))
                mac(f"rfP{s}", fp(r.p_ri_rf))
    rows.append(r"\addlinespace")
table("tab_bh_ci.tex", "cllrrcrrc", "Indeks & Sampel & Spek & RF & $p$ RI & Pita RF lama & IV & \\makecell{$p$ RI\\\\kovarians} & Himpunan RI 95\\% untuk IV",
      rows[:-1], "RF: regresi luaran pada stok yang di-\\emph{recenter} (per SD stok); IV: stok diinstrumen oleh stok yang di-\\emph{recenter} "
      "(Borusyak dan Hull 2023). $p$ RI dari 2.000 tarikan proses S3 (hipotesis tajam efek nol). Pita RF lama: $b\\pm$ kuantil 95\\% "
      "$|b^*|$ (pendekatan di laporan). Himpunan RI 95\\%: semua $b$ yang tidak ditolak pada 5\\% oleh statistik $T(b)=\\sum \\tilde z(y-bx)$ "
      "setelah FE (BH Lemma 2), grid langkah 0,005. $^{a}$ tidak tersambung; $^{b}$ menyentuh batas grid. Spek 1: FE satuan dan gelombang; "
      "spek 2: FE satuan dan provinsi $\\times$ gelombang. Bintang RF dan IV dari $p$ RI statistik koefisien (sama dengan kolom $p$ RI, uji efek nol); kolom $p$ RI kovarians: statistik $T(0)$ anjuran BH. "
      "$^{*}$ $p<0{,}10$, $^{**}$ $p<0{,}05$, $^{***}$ $p<0{,}01$.", size="footnotesize", sep="3pt")

# ── (B) process tests ────────────────────────────────────────────────────────────────────────────────────────
B = pd.read_csv(TAB / "q10_2_proses.csv")
rows = []
for k in IDX:
    sub = B[B.kode == k]
    for _, r in sub.iterrows():
        lab = ("rata-rata $G$, " + r.bagian) if r.uji.startswith("r = 1") else ("kov.\\ $\\tilde z$ dan $\\mu$, " + r.bagian)
        rows.append(f"{IDX[k]} & {lab} & {f(r.teramati, 3)} & {f(r.rata_tarikan, 3)} & {f(r.sd_tarikan, 3)} & {f(r.z, 2)} & {fp(r.p_ri)}")
        if r.uji.startswith("r = 1") and r.bagian == "semua gelombang":
            s = "Tiga" if k == "PGA_R" else "Lima"
            mac(f"rSatuP{s}", fp(r.p_ri))
            mac(f"rSatuZ{s}", f(r.z, 2))
        if r.uji.startswith("r = 1") and r.bagian == "2011":
            s = "Tiga" if k == "PGA_R" else "Lima"
            mac(f"rDuaSatuP{s}", fp(r.p_ri))
            mac(f"rDuaSatuObs{s}", f(r.teramati, 2))
            mac(f"rDuaSatuMu{s}", f(r.rata_tarikan, 2))
        if r.uji.startswith("r = mu") and r.bagian == "FE spek 2":
            s = "Tiga" if k == "PGA_R" else "Lima"
            mac(f"rMuP{s}", fp(r.p_ri))
    rows.append(r"\addlinespace")
table("tab_bh_proses.tex", "clrrrrr", "Indeks & Statistik & Teramati & Rata-rata tarikan & SD tarikan & $z$ & $p$ RI", rows[:-1],
      "Uji spesifikasi proses penugasan (BH 2023, \\S3.5): bila proses S3 benar, nilai teramati adalah satu tarikan dari sebaran "
      "tarikannya. $r=1$: rata-rata stok $G$ (seluruh satuan-gelombang dan per gelombang). $r=\\mu$: kovarians instrumen yang di-\\emph{recenter} "
      "dengan $\\mu$, tanpa FE dan setelah FE spek 2. $p$ dua sisi dari 2.000 tarikan (seed 20261212).")
K_ = B[B.kode == "katalog"].copy()
K_["ord"] = K_.bagian.eq("semua")
rows = []
for _, r in K_.sort_values(["ord", "n_kepala"], ascending=[True, False]).iterrows():
    rows.append(f"{ZONA.get(r.bagian, r.bagian)} & {fi(r.n_kepala)} & {fi(r.teramati)} & {f(r.rata_tarikan, 0)} & {fp(r.p_ri)} & "
                f"{f(r.laju_per_tahun_1990an, 1)} & {f(r.laju_per_tahun_2000an, 1)} & {f(r.median_mw_1990an)} & {f(r.median_mw_2000an)} & {fp(r.p_mannwhitney_mw)}")
    if r.bagian == "semua":
        mac("katN", fi(r.n_kepala))
        mac("katP", fp(r.p_ri))
        mac("katObs", fi(r.teramati))
        mac("katExp", f(r.rata_tarikan, 0))
table("tab_bh_katalog.tex", "lrrrrrrrrr",
      "Zona & Kepala & 1990-an & Harapan & $p$ & \\makecell{Laju/th\\\\1990-an} & \\makecell{Laju/th\\\\2000--2024} & \\makecell{Median\\\\$M_w$ 1990-an} & "
      "\\makecell{Median\\\\$M_w$ 2000+} & $p$ $M_w$", rows,
      "Kepala rangkaian Gardner--Knopoff ($M_w\\ge5$, 1990 sampai awal pencacahan 2024). Harapan: jumlah kepala 1990-an bila laju "
      "tetap sepanjang periode; $p$ dari uji binomial eksak. $p$ $M_w$: uji Mann--Whitney magnitudo kepala 1990-an vs 2000+.", size="footnotesize", sep="2pt")

M = pd.read_csv(TAB / "q10_3_mantel.csv")
rows = []
for _, r in M.iterrows():
    gab = r.zona.startswith("gabungan")
    rows.append(f"{'gabungan' if gab else ZONA.get(r.zona, r.zona)} & {fi(r.n_kepala)} & {f(r.rho_spearman, 4) if not gab else '--'} & {fp(r.p_dua_sisi)}")
    if gab:
        mac("mantelP", fp(r.p_dua_sisi))
table("tab_bh_mantel.tex", "lrrr", "Zona & Kepala rangkaian & $\\rho$ Spearman & $p$ permutasi", rows,
      "Uji Mantel (1967): korelasi peringkat antara jarak episentrum dan selisih waktu setiap pasangan kepala rangkaian di dalam zona; "
      "$p$ dari 999 permutasi tanggal kepala di dalam zona (proses yang sama dengan S3; seed 20261226). Nilai positif berarti "
      "kepala yang berdekatan cenderung berdekatan juga waktunya. Baris gabungan: jumlah $\\rho$ berbobot jumlah pasangan.")

# ── (C) balance ──────────────────────────────────────────────────────────────────────────────────────────────
C = pd.read_csv(TAB / "q10_4_seimbang.csv")
rows = []
for k in IDX:
    u = C[(C.kode == k) & (C.bentuk == "tanpa recentering")].set_index("kovariat")
    r_ = C[(C.kode == k) & (C.bentuk == "recentered")].set_index("kovariat")
    for cv in r_.index:
        rows.append(f"{IDX[k]} & {cv} & {f(u.loc[cv, 'koef'], 3)} & {fp(u.loc[cv, 'p_t_kab'])} & {f(r_.loc[cv, 'koef'], 3)} & {fp(r_.loc[cv, 'p_t_kab'])} & {fp(r_.loc[cv, 'p_ri'])}")
    rows.append(f"{IDX[k]} & $R^2$; $p$ RI gabungan & {f(u.r2.iloc[0], 4)} & & {f(r_.r2.iloc[0], 4)} & & {fp(r_.p_ri_gabungan.iloc[0])}")
    s = "Tiga" if k == "PGA_R" else "Lima"
    mac(f"balP{s}", fp(r_.p_ri_gabungan.iloc[0]))
    mac(f"balKonP{s}", fp(r_.loc["konflik 2011", "p_ri"]))
    mac(f"balKonB{s}", f(r_.loc["konflik 2011", "koef"], 4))
    mac(f"balKonKab{s}", fp(r_.loc["konflik 2011", "p_t_kab"]))
    rows.append(r"\addlinespace")
table("tab_bh_seimbang.tex", "clrrrrr", "Indeks & Ciri 2011 & \\makecell{Tanpa\\\\recentering} & $p$ klaster & \\makecell{Di-\\\\recenter} & $p$ klaster & $p$ RI",
      rows[:-1], "Luaran uji: stok paparan dari gempa \\emph{sesudah} awal pencacahan 2011 (gelombang 2014--2024), per SD, setelah FE provinsi "
      "$\\times$ gelombang; kovariat dibakukan (SD 1). Bila waktu gempa seacak yang diasumsikan, paparan yang di-\\emph{recenter} tidak "
      "berkorelasi dengan ciri yang sudah ada sebelum gempa itu. $p$ klaster: SE klaster kabupaten (sebagai pembanding); $p$ RI: 2.000 tarikan "
      "S3; $p$ RI gabungan: statistik jumlah kuadrat nilai prediksi (BH 2023, cat.\\ 30).")

def lab_seq(lb):
    """'M9.1 2004-12 sum' -> 'M 9,1, 2004-12, Sumatra--Jawa (Sunda)'."""
    m_, d_, z_ = lb.split(" ", 2)
    return f"$M_w$ {m_[1:].replace('.', ',')}, {d_}, {ZONA.get(z_, z_)}"


# ── (E) sequences ────────────────────────────────────────────────────────────────────────────────────────────
E = pd.read_csv(TAB / "q10_6_rangkaian.csv")
rows = []
for k in IDX:
    e = E[E.kode == k].sort_values("pangsa_variansi", ascending=False)
    s = e.pangsa_variansi.to_numpy()
    a_ = np.sort(np.abs(s))[::-1]
    cum = np.cumsum(a_) / a_.sum()
    nm = "Tiga" if k == "PGA_R" else "Lima"
    mac(f"effN{nm}", f(1 / (s ** 2).sum(), 1))
    mac(f"seqN{nm}", fi(len(e)))
    mac(f"seqHalf{nm}", str(int(np.searchsorted(cum, .5)) + 1))
    mac(f"seqNeg{nm}", f(100 * (-s[s < 0]).sum(), 0))
    tr = e.sort_values("sumbangan_rf").iloc[0]                                   # largest negative contribution to the RF
    mac(f"topRfLab{nm}", lab_seq(tr.label))
    mac(f"topRfS{nm}", f(100 * tr.pangsa_variansi, 1))
    mac(f"topRfB{nm}", f(tr.sumbangan_rf, 2))
    mac(f"rfEx{nm}", f(e.rf_eksak.iloc[0], 2))
    top = e.head(8)
    for _, r in top.iterrows():
        rows.append(f"{IDX[k]} & {lab_seq(r.label)} & {int(r.n_gempa)} & {f(100 * r.pangsa_variansi, 1)} & {f(r.sumbangan_rf, 3)}")
    rows.append(f"{IDX[k]} & \\emph{{{fi(len(e))} rangkaian; efektif $1/\\sum s_k^2$ = {f(1 / (s ** 2).sum(), 1)}}} & & 100,0 & {f(e.rf_eksak.iloc[0], 3)}")
    rows.append(r"\addlinespace")
table("tab_bh_rangkaian.tex", "clrrr", "Indeks & Rangkaian (kepala: $M$, waktu, zona) & Gempa & $s_k$ (\\%) & Sumbangan ke RF", rows[:-1],
      "Instrumen yang di-\\emph{recenter} dipecah eksak per rangkaian Gardner--Knopoff: $\\tilde z=\\sum_k \\tilde z_k$, dengan $\\tilde z_k$ = "
      "sumbangan rangkaian $k$ pada tanggal aslinya dikurangi rata-ratanya atas tanggal pengganti di zonanya (spek 2, setelah FE). $s_k$: pangsa "
      "variansi pengidentifikasi ($\\sum_k s_k=1$; bisa negatif). Sumbangan ke RF: bagian koefisien RF yang berasal dari rangkaian $k$ "
      "(jumlahnya = RF dengan $\\mu$ eksak). Delapan rangkaian teratas menurut $s_k$.")

# ── (F) weights ──────────────────────────────────────────────────────────────────────────────────────────────
W = pd.read_csv(TAB / "q10_7_bobot.csv").set_index("kode")
rows = []
for k in IDX:
    r = W.loc[k]
    prov = "; ".join(f"{PROV.get(a.split(':')[0].strip(), a.split(':')[0].strip())} {f(100 * float(a.split(':')[1]), 0)}\\%" for a in r.provinsi_teratas.split(";")[:4])
    rows.append(f"{IDX[k]} & {f(100 * r.pangsa_bobot_negatif, 1)} & {f(100 * r.pangsa_bobot_negatif_ex_post, 1)} & "
                + " & ".join(f(100 * r[f'pangsa_{w}'], 0) for w in (2011, 2014, 2018, 2021, 2024)) + f" & {prov}")
    nm = "Tiga" if k == "PGA_R" else "Lima"
    mac(f"wNeg{nm}", f(100 * r.pangsa_bobot_negatif, 1))
    mac(f"wNegPost{nm}", f(100 * r.pangsa_bobot_negatif_ex_post, 1))
    mac(f"wTwentyOne{nm}", f(100 * r.pangsa_2021, 0))
    mac(f"wProv{nm}", prov)
    mac(f"wProvN{nm}", str(int(r.n_provinsi_untuk_80pct)))
table("tab_bh_bobot.tex", "crrrrrrrp{5.2cm}", "Indeks & \\makecell{Negatif\\\\ex ante (\\%)} & \\makecell{Negatif\\\\ex post (\\%)} & 2011 & 2014 & 2018 & 2021 & 2024 & "
      "Provinsi dengan bobot terbesar", rows,
      "Bobot estimand $\\omega_{it}=E[(M\\tilde z)_{it}\\,\\tilde z_{it}]$ dihitung dari 2.000 tarikan S3 (spek 2; $M$ = proyeksi FE). Dengan efek "
      "heterogen, koefisien = $\\sum\\omega_{it}\\beta_{it}/\\sum\\omega_{it}$. Kolom tahun: pangsa bobot per gelombang (\\%). Negatif: pangsa bobot "
      "mutlak yang bertanda negatif; ex post memakai instrumen teramati, bukan harapan atas tarikan.", size="footnotesize")

# ── (G) alternative processes ────────────────────────────────────────────────────────────────────────────────
G = pd.read_csv(TAB / "q10_8_alternatif.csv")
rows = []
NMP = {"P0": "P0 dasar (zona)", "P1": "P1 zona, kepala $\\ge$2000", "P2": "P2 zona $\\times$ rezim", "P3": "P3 lintas zona", "P0-P3": "kontrol keempat $\\mu$"}
for k in IDX:
    for _, r in G[(G.kode == k) & (G.spek == 2)].iterrows():
        if r.proses == "P0-P3":
            rows.append(f"{IDX[k]} & {NMP[r.proses]} & & & & {fb(r.b_kontrol_mu, r.p_ri_kontrol_mu)} & {fp(r.p_ri_kontrol_mu)}")
            continue
        rows.append(f"{IDX[k]} & {NMP[r.proses]} & {f(r.kor_mu_dengan_mu_P0, 3)} & {fb(r.b_rf_recentered, r.p_ri_rf)} & [{f(r.ci_iv_bawah)}; {f(r.ci_iv_atas)}] & "
                    f"{fb(r.b_kontrol_mu, r.p_ri_kontrol_mu)} & {fp(r.p_ri_kontrol_mu)}")
    rows.append(r"\addlinespace")
table("tab_bh_alternatif.tex", "clrrcrr", "Indeks & Proses penugasan & Kor.\\ $\\mu$ dgn P0 & RF & Himpunan RI 95\\% IV & Kontrol $\\mu$ & $p$ RI", rows[:-1],
      "Spek 2. Setiap proses memberi $\\mu$ eksak sendiri dan 2.000 tarikan sendiri untuk RI. RF: luaran pada stok dikurangi $\\mu$ proses itu; "
      "Kontrol $\\mu$: luaran pada stok asli dengan $\\mu$ sebagai kontrol (BH 2023, \\S3.2--3.3). Baris terakhir: keempat $\\mu$ sekaligus sebagai "
      "kontrol, RI di bawah P0; bila salah satu proses benar, bias variabel terabaikan hilang. P0 RF memakai $\\mu$ simulasi laporan; "
      "kontrol $\\mu$ memakai $\\mu$ eksak.", size="footnotesize")
for k in IDX:
    nm = "Tiga" if k == "PGA_R" else "Lima"
    g4 = G[(G.kode == k) & (G.proses == "P0-P3")].iloc[0]
    mac(f"ctlFour{nm}", fb(g4.b_kontrol_mu, g4.p_ri_kontrol_mu))
    g0 = G[(G.kode == k) & (G.proses == "P0") & (G.spek == 2)].iloc[0]
    mac(f"ctlZero{nm}", fb(g0.b_kontrol_mu, g0.p_ri_kontrol_mu))
    alt = G[(G.kode == k) & G.proses.isin(["P1", "P2", "P3"]) & (G.spek == 2)]
    mac(f"altMin{nm}", f(alt.b_rf_recentered.min()))
    mac(f"altMax{nm}", f(alt.b_rf_recentered.max()))
    mac(f"altPmax{nm}", fp(alt.p_ri_rf.max()))

# ── Stata cross-check ────────────────────────────────────────────────────────────────────────────────────────
txt = LOGS.read_text(errors="replace")
num = r"(-?\d*\.\d+)"
pat = re.compile(rf"^\s*(z3|x3|mu3|z5|x5|mu5)\s+\|\s+{num}\s+{num}\s+{num}\s+{num}\s+{num}\s+{num}\s*$", re.M)
hits = [(m.group(1), float(m.group(2)), float(m.group(3))) for m in pat.finditer(txt)]
hitp = [float(m.group(5)) for m in pat.finditer(txt)]
assert len(hits) == 18, len(hits)                       # per index: RF1, RF2, FS1, IV1, FS2, IV2, ctrl x, ctrl mu, plain = 9
rows = []
for j, s in enumerate(("3", "5")):
    h = hits[9 * j:9 * j + 9]
    lab = ["RF spek 1", "RF spek 2", "tahap pertama spek 1", "IV spek 1", "tahap pertama spek 2", "IV spek 2", "kontrol $\\mu$: stok", "kontrol $\\mu$: $\\mu$",
           "TWFE biasa spek 2"]
    vals = h
    for l_, (v, b, se) in zip(lab, vals):
        rows.append(f"{s} & {l_} & \\texttt{{{v}}} & {f(b, 4)} & {f(se, 4)}")
    rows.append(r"\addlinespace")
table("tab_bh_stata.tex", "cllrr", "Indeks & Model & Koefisien & $b$ & SE klaster kab.", rows[:-1],
      "Dijalankan dengan \\texttt{reghdfe} dan \\texttt{ivreghdfe} di StataNow 19.5 pada data yang sama (\\texttt{q10b\\_stata\\_cek.do}); "
      "\\texttt{z} = stok di-\\emph{recenter} per SD, \\texttt{x} = stok per SD, \\texttt{mu} = $\\mu$ per SD. Stata membuang 5 observasi \\emph{singleton} pada spek 2.")
mac("stRfTiga", f(hits[1][1], 4))
mac("stIvTiga", f(hits[5][1], 4))
kp = re.findall(r"Kleibergen-Paap rk Wald F statistic\):\s+([\d.]+)", txt)
mac("stFTiga", f(float(kp[1]), 0))
mac("stMuTiga", f(hits[7][1], 2))
mac("stMuPTiga", fp(hitp[7]))
mac("stCtlTiga", f(hits[6][1], 2))

# ── D126a and extra macros ───────────────────────────────────────────────────────────────────────────────────
Q6M = pd.read_csv(TAB / "q06_1_model.csv")
for k in IDX:
    nm = "Tiga" if k == "PGA_R" else "Lima"
    q = Q6M[(Q6M.kode == k) & (Q6M.model == "M1") & (Q6M.spek == 2) & (Q6M.bentuk == "recentered")].iloc[0]
    mac(f"rfKlasP{nm}", fp(q.p_t_kab))
    r = D[(D.kode == k) & (D.sampel == "2011-2024") & (D.spek == 2)].iloc[0]
    mac(f"ivPnol{nm}", fp(r.p_ri_iv_b0))
    r = D[(D.kode == k) & (D.sampel == "tanpa 2021") & (D.spek == 2)].iloc[0]
    mac(f"ciNoLo{nm}", f(r.ci_iv_bawah))
    mac(f"ciNoHi{nm}", f(r.ci_iv_atas))
    mac(f"rfNo{nm}", fb(r.b_rf, r.p_ri_rf))
    mac(f"rfNoP{nm}", fp(r.p_ri_rf))
    b14 = B[(B.kode == k) & B.uji.str.startswith("r = 1") & (B.bagian == "2014")].iloc[0]
    mac(f"rDuaEmpatP{nm}", fp(b14.p_ri))
T9 = pd.read_csv(TAB / "q10_9_tambahan.csv")
rows = []
for k in IDX:
    nm = "Tiga" if k == "PGA_R" else "Lima"
    for _, r in T9[T9.kode == k].iterrows():
        rows.append(f"{IDX[k]} & {r.sampel} & {r.spek} & {f(100 * r.persentil_sum_z2, 1)} & {fb(r.b_rf, r.p_ri_rf)} & {fp(r.p_ri_rf)} & "
                    f"{fb(r.b_kontrol_mu, r.p_ri_kontrol_mu)} & {fp(r.p_ri_kontrol_mu)}")
        if r.spek == 2 and r.sampel == "2011-2024":
            mac(f"zPct{nm}", f(100 * r.persentil_sum_z2, 1))
        if r.spek == 2 and r.sampel == "tanpa 2021":
            mac(f"ctlNo{nm}", fb(r.b_kontrol_mu, r.p_ri_kontrol_mu))
            mac(f"ctlNoP{nm}", fp(r.p_ri_kontrol_mu))
    rows.append(r"\addlinespace")
table("tab_bh_tambahan.tex", "cllrrrrr", "Indeks & Sampel & Spek & \\makecell{Persentil\\\\$\\sum\\tilde z^2$ (\\%)} & RF & $p$ RI & Kontrol $\\mu$ & $p$ RI", rows[:-1],
      "Persentil: letak jumlah kuadrat instrumen teramati (setelah FE) di antara 2.000 tarikan P0; nilai dekat 100 berarti skala variasi "
      "teramati lebih besar daripada hampir semua sejarah pengganti. RF: luaran pada stok yang di-\\emph{recenter} ($\\mu$ simulasi laporan). "
      "Kontrol $\\mu$: luaran pada stok asli dengan $\\mu$ eksak P0 sebagai kontrol. $p$ RI dari tarikan P0 (statistik koefisien).")

(OUT / "angka_bh.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in MAC.items()))
print(f"tables and {len(MAC)} macros written to {OUT}")
