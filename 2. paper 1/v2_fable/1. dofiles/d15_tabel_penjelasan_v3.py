"""
d15_tabel_penjelasan_v3.py  (v2_fable, D3-D5 explanatory note)
--------------------------
Writes the LaTeX tables of quality_reports/penjelasan_paparan_did/ from the CSV outputs of d10, d12, d13, d14, so that
no number in the note is typed by hand. Output: quality_reports/penjelasan_paparan_did/tab_*.tex
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402

OUT = K.QR / "penjelasan_paparan_did"
OUT.mkdir(exist_ok=True)


def f(x, d=2):
    if x is None or (isinstance(x, float) and not np.isfinite(x)):
        return "--"
    s = f"{x:.{d}f}".replace("-", "$-$")
    return s.replace(".", ",")


def sel(lo, hi):
    return f"[{f(lo)}; {f(hi)}]"


def tulis(name: str, body: str) -> None:
    (OUT / f"{name}.tex").write_text(body)


# ── timing table ──────────────────────────────────────────────────────────────────────────────────────────
T = pd.read_csv(K.TAB / "d10_waktu_guncangan_v3.csv")
T = T[T.n_VII > 0].copy()
nama = {94: "Sulawesi Tenggara 2011", 117: "Kalimantan Utara 2015", 150: "Mentawai 2023 (desa di Sumut)"}
T["nm"] = [nama.get(e, l) for e, l in zip(T.ep, T.label)]
rows = []
for r in T.sort_values("main").itertuples():
    st = "dibuang: ambigu" if r.ambig else ("dibuang: memotong jendela" if r.straddle else "dipakai")
    rows.append(f"{r.nm} & {pd.Timestamp(r.main).strftime('%d-%m-%Y')} & {r.wave_seen} & {f(r.h_bulan, 1)} & "
                f"{int(r.n_VII)} & {st} \\\\")
tulis("tab_waktu", "\\begin{tabular}{lrrrrl}\n\\toprule\nGempa & Tanggal & Gelombang & Jendela dibuka & Desa & Status \\\\\n"
      " & gempa utama & yang melihat & (bulan sesudah) & $\\geq$ VII & \\\\\n\\midrule\n" + "\n".join(rows) +
      "\n\\bottomrule\n\\end{tabular}\n")

# ── D3 table (d12) ────────────────────────────────────────────────────────────────────────────────────────
S = pd.read_csv(K.TAB / "d12_ringkasan_paparan_v3.csv")


def ambil(desain, spek, hz):
    x = S[(S.desain == desain) & (S.spek == spek) & (S.horizon == hz)]
    return x.iloc[0] if len(x) else None


baris = []
ep = ambil("ep", "bobot sama per episode", "l=0")
pl = ambil("ep", "bobot sama per episode", "EP lead 1 (= plasebo dCdH mundur)")
baris.append(f"Episodik & tumpukan beda pertama, provinsi sama & {f(ep.b_pp)} & {sel(ep.ci_lo_cv3, ep.ci_hi_cv3)} & "
             f"{f(pl.b_pp)} \\\\")
for d, nm in (("fe", "Paparan pertama"), ("ab", "Menyerap")):
    r = ambil(d, "dCdH prov", "l=0"); p = ambil(d, "dCdH prov", "plasebo dCdH mundur 1")
    baris.append(f"{nm} & dCdH, provinsi sama & {f(r.b_pp)} & {sel(r.ci_lo_cv3, r.ci_hi_cv3)} & {f(p.b_pp)} \\\\")
r = ambil("na", "dCdH prov", "l=0"); p = ambil("na", "dCdH prov", "plasebo dCdH mundur 1")
baris.append(f"Tidak menyerap & dCdH, provinsi sama & {f(r.b_pp)} & sama dengan menyerap & {f(p.b_pp)} \\\\")
for d, nm in (("fe", "Paparan pertama"), ("ab", "Menyerap"), ("na", "Tidak menyerap")):
    r = ambil(d, "dCdH nasional", "l=0"); p = ambil(d, "dCdH nasional", "plasebo dCdH mundur 1")
    baris.append(f"{nm} & dCdH, nasional & {f(r.b_pp)} & klaster kab. {sel(r.ci_lo_klaster, r.ci_hi_klaster)} & "
                 f"{f(p.b_pp)} (SE {f(p.se_klaster_pp)}) \\\\")
for d, nm in (("fe", "Paparan pertama"), ("ab", "Menyerap")):
    r = ambil(d, "CS notyet nasional", "l=0")
    baris.append(f"{nm} & Callaway--Sant'Anna, nasional & {f(r.b_pp)} & klaster kab. {sel(r.ci_lo_klaster, r.ci_hi_klaster)}"
                 f" & -- \\\\")
    for sp, lab in (("BJS unit+wave", "BJS, satuan + gelombang"), ("BJS unit+prov x wave", "BJS, satuan + prov.$\\times$gel.")):
        r = ambil(d, sp, "l=0")
        baris.append(f"{nm} & {lab} & {f(r.b_pp)} & klaster kab. {sel(r.ci_lo_klaster, r.ci_hi_klaster)} & -- \\\\")
tulis("tab_d3", "\\begin{tabular}{llrll}\n\\toprule\nDefinisi & Penaksir, pembanding & Efek $\\ell=0$ & Selang 95\\% & "
      "Plasebo 1 \\\\\n\\midrule\n" + "\n".join(baris) + "\n\\bottomrule\n\\end{tabular}\n")
dasar = {d: S[S.desain == d].dasar_T_pp.dropna().iloc[0] for d in ("fe", "ab", "na")}
(OUT / "angka_d3.tex").write_text("".join(f"\\newcommand{{\\dasar{d.upper()}}}{{{f(v)}}}\n" for d, v in dasar.items()))

# ── grid tables (d14 gabungan) ────────────────────────────────────────────────────────────────────────────
G = pd.read_csv(K.TAB / "d14_gabungan_v3.csv", keep_default_na=False, na_values=[""])   # "NA" is a label
m = int(G.p_efek.notna().sum())
ringk = {"sel": len(G), "sel_estimasi": m, "pnollima": int((G.p_efek < 0.05).sum()),
         "pnolsepuluh": int((G.p_efek < 0.10).sum()),
         "harap": int(round(0.05 * m)), "bh": int((G.p_bh < 0.10).sum()), "pre": int(G.lolos_i_pratren.sum()),
         "daya": int(G.lolos_ii_daya.sum()), "semua": int(G.bukti_kausal.sum())}
(OUT / "angka_kisi.tex").write_text(
    "".join(f"\\newcommand{{\\kisi{k.replace('_', '')}}}{{{v if isinstance(v, int) else f(v, 1)}}}\n"
            for k, v in ringk.items()))
lab_comp = {"provinsi": "C1 provinsi sama", "nasional": "C2 nasional"}
A = G[(G.definisi == "AB") & (G.ambang == "VII") & (G.horizon == 0)].copy()
A["pb"] = A.pembanding.map(lambda x: lab_comp.get(x, x))
rows = []
for r in A.itertuples():
    rows.append(f"{r.pb} & {f(r.efek_pp)} & {sel(r.ci_lo, r.ci_hi)} & {f(r.p_efek)} & {f(r.plasebo1_pp)} & "
                f"{f(r.p_pratren)} & {f(r.mde_pratren_pp, 1)} & {r.n_switcher} \\\\")
tulis("tab_pembanding_ab7", "\\begin{tabular}{lrlrrrrr}\n\\toprule\nPembanding & Efek & Selang 95\\% & $p$ & Plasebo 1 & "
      "$p$ pra-tren & MDE pra-tren & $N$ \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
top = G[G.p_efek < 0.10].sort_values("p_efek")
rows = []
for r in top.itertuples():
    pb = lab_comp.get(r.pembanding, r.pembanding)
    rows.append(f"{r.definisi} & {r.ambang} & {pb} & {r.horizon} & {f(r.efek_pp)} & {sel(r.ci_lo, r.ci_hi)} & "
                f"{f(r.p_efek, 3)} & {f(r.p_bh)} & {f(r.p_pratren, 3)} & {f(r.mde_pratren_pp, 1)} & {r.E_star} \\\\")
tulis("tab_kisi_teratas", "\\begin{tabular}{llp{4.2cm}rrlrrrrr}\n\\toprule\nDef. & Ambang & Pembanding & $\\ell$ & Efek & "
      "Selang 95\\% & $p$ & $p$ BH & $p$ pra & MDE pra & $E^*$ \\\\\n\\midrule\n" + "\n".join(rows) +
      "\n\\bottomrule\n\\end{tabular}\n")
# by threshold and definition, base comparisons (province), l = 0
B = G[(G.pembanding == "provinsi") & (G.horizon == 0)]
rows = []
for r in B.sort_values(["definisi", "ambang"]).itertuples():
    rows.append(f"{r.definisi} & {r.ambang} & {r.bobot} & {f(r.efek_pp)} & {sel(r.ci_lo, r.ci_hi)} & {f(r.plasebo1_pp)} & "
                f"{f(r.mde_pratren_pp, 1)} & {r.E_star} & {r.n_switcher} \\\\")
tulis("tab_ambang", "\\begin{tabular}{lllrlrrrr}\n\\toprule\nDefinisi & Ambang & Bobot & Efek & Selang 95\\% & Plasebo 1 & "
      "MDE pra & $E^*$ & $N$ \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
# EP per episode
E = pd.read_csv(K.TAB / "d10_episodik_per_episode_v3.csv")
rows = []
for (e, lab), d in E.groupby(["ep", "label"], sort=False):
    v = {k: d[d.k == k].iloc[0] if (d.k == k).any() else None for k in (-2, 0, 1)}
    def c(k):
        return f(100 * v[k].beta) if v[k] is not None else "--"
    def h(k):
        return f(v[k].h_buka_jendela_bulan, 0) if v[k] is not None else "--"
    rows.append(f"{lab} & {c(-2)} & {c(0)} & {h(0)} & {c(1)} & {h(1)} & {v[0].nT} & {v[0].nC} \\\\")
tulis("tab_ep", "\\begin{tabular}{lrrrrrrr}\n\\toprule\nEpisode & Lead & $\\ell=0$ & jendela & $\\ell=+1$ & jendela & "
      "$n_T$ & $n_C$ \\\\\n & ($-2$) & & (bln) & & (bln) & & \\\\\n\\midrule\n" + "\n".join(rows) +
      "\n\\bottomrule\n\\end{tabular}\n")
print("tables written to", OUT)

# ── Roth pretrends (d17) ──────────────────────────────────────────────────────────────────────────────────
R = pd.read_csv(K.TAB / "d17_pretrends_v3.csv")
R = R[R.t == 0]
nm = {"L1": "Desain utama, L1 (6 episode)", "L3": "Desain utama, L3 (5 episode)",
      "AB7_C1": "Menyerap VII, provinsi", "AB7_C5": "Menyerap VII, provinsi $\\times$ luaran $F-1$"}
hp = {"turun, daya 50%": "terdeteksi 50\\%", "turun, daya 80%": "terdeteksi 80\\%",
      "tren teramati (lewat koef. t=-2)": "lewat plasebo teramati"}
rows = []
for r in R.itertuples():
    rows.append(f"{nm[r.set]} & {hp[r.hipotesis]} & {f(r.slope_pp_per_gelombang)} & {f(r.betahat_pp)} & "
                f"{f(r.tren_pada_t_pp)} & {f(r.rata_sesudah_lolos_pp)} & {f(r.daya)} & {f(r.likelihood_ratio)} \\\\")
tulis("tab_pretrends", "\\begin{tabular}{llrrrrrr}\n\\toprule\nEstimasi & Tren hipotetis & Kemiringan & $\\hat\\beta_0$ & "
      "Tren di $t=0$ & $E[\\hat\\beta_0\\mid$lolos$]$ & Daya & LR \\\\\n & & (pp/gel.) & & & & & \\\\\n\\midrule\n" +
      "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")
print("pretrends table written")
