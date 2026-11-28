"""
d23_tabel_estimator_v3.py  (v2_fable; deviation D8)
-------------------------
LaTeX tables and number macros for quality_reports/penjelasan_estimator_did/ from the d22 outputs. No estimation.
Output: quality_reports/penjelasan_estimator_did/{angka_d8, tab_kohort, tab_utama_fe, tab_utama_ab, tab_lead,
        tab_kesetaraan, tab_diagnostik, tab_aturan}.tex; log 2. log/d23_tabel_estimator_v3.log
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d00_konfig_v3 as K  # noqa: E402
from d21c_daftar_episode import episodes  # noqa: E402

log = K.get_log("d23_tabel_estimator_v3")
OUTD = K.QR / "penjelasan_estimator_did"


def f(x: float, d: int = 2) -> str:
    """Indonesian decimal comma, minus sign"""
    if not np.isfinite(x):
        return "--"
    s = f"{x:.{d}f}".replace("-", "$-$").replace(".", "{,}")
    return s


def ci(lo: float, hi: float) -> str:
    return f"[{f(lo, 1)}; {f(hi, 1)}]" if np.isfinite(lo) else ""


NAMA = {"TWFE statis": "TWFE statis", "TWFE ES": "TWFE studi peristiwa", "Sun-Abraham": "Sun--Abraham",
        "ETWFE Wooldridge": "Wooldridge ETWFE", "Gardner 2S": "Gardner dua tahap", "BJS": "BJS imputasi",
        "CS notyet": "CS belum terguncang", "CS never": "CS tidak pernah", "dCdH": "dCdH",
        "Stacked WFH": "Stacked (bobot WFH)", "LP-DiD": "LP-DiD (rw)"}
URUT = list(NAMA)


def buat(sfx: str) -> dict:
    O = pd.read_csv(K.TAB / f"d22_estimator_lengkap_v3{sfx}.csv")
    RR = pd.read_csv(K.TAB / f"d22_aturan_baca_v3{sfx}.csv")
    C = pd.read_csv(K.TAB / f"d22_kesetaraan_v3{sfx}.csv")
    DG = pd.read_csv(K.TAB / f"d22_diagnostik_v3{sfx}.csv")



    def get(des, est, spek, hz, col="b_pp"):
        s = O[(O.desain == des) & (O.est == est) & (O.spek == spek) & (O.horizon == hz)]
        return float(s[col].iloc[0]) if len(s) else np.nan


    # main tables: per design, rows = estimators, columns = l=0, l=1, l=2 under N and P (estimate, CV3 CI)
    for des in ("fe", "ab"):
        lines = []
        for est in URUT:
            for spek in ("N", "P"):
                if est.startswith("CS") and spek == "P":
                    continue
                hzs = ["statis"] if est == "TWFE statis" else ["l=0", "l=1", "l=2"]
                cells = []
                for hz in ["l=0", "l=1", "l=2"]:
                    h = "statis" if est == "TWFE statis" and hz == "l=0" else hz
                    if h not in hzs:
                        cells += ["", ""]
                        continue
                    b = get(des, est, spek, h)
                    cells += [f(b), ci(get(des, est, spek, h, "ci_lo_cv3"), get(des, est, spek, h, "ci_hi_cv3"))]
                lines.append(f"{NAMA[est]} & {spek} & " + " & ".join(cells) + " \\\\")
            if est in ("TWFE ES", "Gardner 2S", "CS never", "dCdH"):
                lines.append("\\addlinespace")
        (OUTD / f"tab_utama_{des}{sfx}.tex").write_text(
            "\\begin{tabular}{llrlrlrl}\n\\toprule\n & & \\multicolumn{2}{c}{$\\ell=0$} & \\multicolumn{2}{c}{$\\ell=1$} & "
            "\\multicolumn{2}{c}{$\\ell=2$} \\\\\n\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}\\cmidrule(lr){7-8}\n"
            "Estimator & Pemb. & pp & selang 95\\% & pp & selang 95\\% & pp & selang 95\\% \\\\\n\\midrule\n"
            + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")

    # leads table: k = -3, -2 for estimators with comparable leads; BJS pre1, pre2 separate
    lines = []
    for des in ("fe", "ab"):
        lines.append(f"\\multicolumn{{7}}{{l}}{{\\emph{{{'Paparan pertama' if des == 'fe' else 'Menyerap'}}}}} \\\\")
        for est in ["TWFE ES", "Sun-Abraham", "CS notyet", "CS never", "dCdH", "Stacked WFH", "LP-DiD", "BJS"]:
            for spek in ("N", "P"):
                if est.startswith("CS") and spek == "P":
                    continue
                ks = ["BJS pre2", "BJS pre1"] if est == "BJS" else ["k=-3", "k=-2"]
                cells = []
                for k in ks:
                    cells += [f(get(des, est, spek, k)), f(get(des, est, spek, k, "se_klaster_pp")),
                              f(get(des, est, spek, k, "se_cv3_pp"))]
                nm = NAMA[est] + (" (pre2, pre1)" if est == "BJS" else "")
                lines.append(f"{nm} & {spek} & " + " & ".join(cells) + " \\\\")
    (OUTD / f"tab_lead{sfx}.tex").write_text(
        "\\begin{tabular}{llrrrrrr}\n\\toprule\n & & \\multicolumn{3}{c}{$e=-3$} & \\multicolumn{3}{c}{$e=-2$} \\\\\n"
        "\\cmidrule(lr){3-5}\\cmidrule(lr){6-8}\nEstimator & Pemb. & pp & SE kab. & SE gempa & pp & SE kab. & SE gempa \\\\\n"
        "\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")

    # equivalence table: max absolute difference per test
    C["jenis"] = np.where(C.horizon.str.startswith("l"), "efek $\\ell=0,1,2$", C.horizon.str.replace("k=", "lead $e=") + "$")
    E = C.groupby(["uji", "jenis", "desain", "spek"]).selisih.max().reset_index()
    def sci(x: float) -> str:
        """x in pp as m x 10^e with a decimal comma"""
        if x == 0:
            return "0"
        e = int(np.floor(np.log10(abs(x))))
        return f"${x / 10 ** e:.1f}".replace(".", "{,}") + f"\\times 10^{{{e}}}$"
    E["uji"] = E.uji.str.replace("×", "$\\times$", regex=False).str.replace(" vs dCdH", " = dCdH", regex=False)
    lines = [f"{r.uji} & {r.jenis} & "
             f"{'Paparan pertama' if r.desain == 'fe' else 'Menyerap'} & {r.spek} & {sci(r.selisih * 100)} \\\\"
             for r in E.itertuples()]
    (OUTD / f"tab_kesetaraan{sfx}.tex").write_text(
        "\\begin{tabular}{llllr}\n\\toprule\nKesetaraan & Koefisien & Desain & Pemb. & Selisih maks. (pp) \\\\\n\\midrule\n"
        + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")

    # diagnostics
    lines = []
    for des in ("fe", "ab"):
        nm = "Paparan pertama" if des == "fe" else "Menyerap"
        for spek in ("N", "P"):
            w = DG[(DG.desain == des) & (DG.est == "TWFE bobot") & (DG.spek == spek)].set_index("koef").b
            if len(w):
                lines.append(f"{nm} & {spek} & {int(w['n_positif'])} & {int(w['n_negatif'])} & "
                             f"{f(w['jumlah_negatif'], 3)} & {f(100 * w['beta'])} & {f(100 * w['sigma_min_nol'])} \\\\")
    (OUTD / f"tab_bobot{sfx}.tex").write_text(
        "\\begin{tabular}{llrrrrr}\n\\toprule\nDesain & Pemb. & Sel $ATT(g,t)$ bobot $>0$ & bobot $<0$ & "
        "Jumlah bobot $<0$ & $\\hat\\beta$ TWFE (pp) & $\\underline{\\sigma}$ (pp) \\\\\n\\midrule\n"
        + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")
    lines = []
    JN = {"Never_v_timing": "Tidak pernah lawan bertahap", "Early_v_Late": "Awal lawan akhir (pembanding belum)",
          "Late_v_Early": "Akhir lawan awal (pembanding sudah terguncang)"}
    for des in ("fe", "ab"):
        nm = "Paparan pertama" if des == "fe" else "Menyerap"
        for r in DG[(DG.desain == des) & (DG.est == "Bacon")].itertuples():
            lines.append(f"{nm} & {JN.get(r.koef, r.koef)} & {f(100 * r.bobot, 1)}\\% & {f(r.b)} \\\\")
    (OUTD / f"tab_bacon{sfx}.tex").write_text(
        "\\begin{tabular}{llrr}\n\\toprule\nDesain & Jenis perbandingan $2\\times2$ & Bobot & Rata-rata (pp) \\\\\n"
        "\\midrule\n" + "\n".join(lines) + "\n\\bottomrule\n\\end{tabular}\n")

    # reading rule
    lines = []
    for r in RR.sort_values(["desain", "spek", "horizon"]).itertuples():
        yes = lambda v: "ya" if v else "tidak"  # noqa: E731
        lines.append(f"{'FE' if r.desain == 'fe' else 'AB'} & {r.spek} & {NAMA[r.est]} & {r.horizon.replace('l=', '')} & "
                     f"{f(r.efek_pp)} & {f(r.p_efek, 2)} & {f(r.p_bh, 2)} & {f(r.p_pratren, 2)} & {f(r.mde_pratren_pp, 1)} & "
                     f"{yes(r.tanda_stabil)} & {yes(r.bukti_kausal)} \\\\")
    (OUTD / f"tab_aturan{sfx}.tex").write_text(
        "\\begin{longtable}{lllrrrrrrll}\n\\toprule\nDes. & Pb. & Estimator & $\\ell$ & Efek & $p$ & $p_{BH}$ & "
        "$p$ pra & MDE pra & Tanda stabil & Lolos \\\\\n\\midrule\n\\endhead\n"
        + "\n".join(lines) + "\n\\bottomrule\n\\end{longtable}\n")

    U = int(len(KRB)) if sfx.startswith("_krb") else int(len(PAN))
    mac = {
        "dvsatuan": f"{U:,}".replace(",", "."),
        # leave-one-earthquake-out runs = defining episodes with treated units, first exposure + absorbing
        "dvreplikat": str(sum(len(episodes(d, "krb" if sfx.startswith("_krb") else "all",
                                           "6" if sfx.endswith("_vi") else "7")) for d in ("fe", "ab"))),
        "dvEstar": str(int(O.E_star.max())),
        "dvsel": str(len(RR)),
        "dvpnol": str(int((RR.p_efek < 0.05).sum())),
        "dvbh": str(int((RR.p_bh < 0.10).sum())),
        "dvpra": str(int(RR.lolos_i_pratren.sum())),
        "dvdaya": str(int(RR.lolos_ii_daya.sum())),
        "dvtanda": str(int(RR.lolos_iv_tanda.sum())),
        "dvlolos": str(int(RR.bukti_kausal.sum())),
        "dvharap": f(0.05 * RR.p_efek.notna().sum(), 1),
    }
    return mac


# cohort tables: all Indonesia and KRB medium/high population, threshold VII (D8/D8b) and VI (D8c)
KRB = pd.read_stata(K.CLEAN / "d21b_krb_satuan_v3.dta").query("krb_sedang_tinggi == 1").uid
PAN = None
for vs, rom in (("", "VII"), ("_vi", "VI")):
    PV = pd.read_stata(K.CLEAN / f"d10_panel_paparan_v3{vs}.dta",
                       columns=["uid", "t", "G_fe", "G_ab", "drop_fe", "drop_ab"]).query("t == 1")
    if vs == "":
        PAN = PV
    rows = []
    for kh, G in (("2008", 2), ("2011", 3), ("2014", 4), ("2018", 5), ("2021", 6), ("2024", 7),
                  (f"Tidak pernah $\\ge$ {rom}", 0), ("Dibuang (waktu ambigu, pra-panel)", -1)):
        cells = []
        for d in ("fe", "ab"):
            sel = PV[f"drop_{d}"] == 1 if G == -1 else (PV[f"G_{d}"] == G) & (PV[f"drop_{d}"] == 0)
            cells += [int(sel.sum()), int((sel & PV.uid.isin(KRB)).sum())]
        if G > 0 and sum(cells) == 0:
            continue                                     # no unit has this cohort at this threshold
        rows.append(f"{kh} & " + " & ".join(f"{c:,}".replace(",", ".") for c in cells) + " \\\\")
    (OUTD / f"tab_kohort{vs}.tex").write_text(
        "\\begin{tabular}{lrrrr}\n\\toprule\n & \\multicolumn{2}{c}{Paparan pertama} & \\multicolumn{2}{c}{Menyerap} \\\\\n"
        "\\cmidrule(lr){2-3}\\cmidrule(lr){4-5}\nKohort (gelombang pertama yang melihat guncangan) & Indonesia & KRB & "
        "Indonesia & KRB \\\\\n\\midrule\n" + "\n".join(rows) + "\n\\bottomrule\n\\end{tabular}\n")

allmac = {}
for sfx, tag in (("", ""), ("_krb", "K"), ("_krb_vi", "KV"), ("_vi", "V")):
    if (K.TAB / f"d22_estimator_lengkap_v3{sfx}.csv").exists():
        allmac.update({k + tag: v for k, v in buat(sfx).items()})
(OUTD / "angka_d8.tex").write_text("".join(f"\\newcommand{{\\{k}}}{{{v}}}\n" for k, v in allmac.items()))
log.info(f"macros: {allmac}")
log.info("# done")
