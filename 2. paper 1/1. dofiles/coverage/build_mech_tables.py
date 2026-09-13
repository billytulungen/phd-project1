"""Dua tabel mekanisme apendiks, DIBACA dari log Stata.

Versi sebelumnya hanya mem-parse kolom N; ATT, SE, p, dan Pre_avg diketik tangan
dari log 8 Agustus 2026 dan tidak pernah ikut berubah ketika panel dibangun
ulang. Selisihnya bukan kosmetik: ATT `signal_none` tertulis -0,0003 padahal log
yang berlaku memberi +0,0013, yaitu berganti tanda. Sekarang seluruh kolom
di-parse. Salinan lama disimpan sebagai .bak_hardcoded.

Kolom rata-rata pra-paparan dicetak ke log sejak 2026-09-11 (lihat 09_mech_*.do).

[2026-09-13] Cadangan numeriknya dibuang. Setiap nilai cadangan yang tersisa sudah
basi terhadap log yang berlaku (signal_none 0,1136 lawan 0,11119; light_street
0,7142 lawan 0,72941; sport_any 0,9432 lawan 0,94248; n_sport 3,7175 lawan
3,74242) dan tak satu pun terpakai, karena seluruh rerata itu kini ada di log.
Nilai semacam itu adalah perangkap laten: begitu sebuah log kehilangan barisnya,
tabel akan mencetak angka dari run yang tak diketahui, hanya ditemani peringatan
di stdout yang mungkin tak dibaca siapa pun. Sekarang berhenti keras, sejalan
dengan build_numbers_auto.py.
"""
import re, sys, pathlib

R = pathlib.Path("/Users/billytulungen/PhD Project/2. paper 1")

def parse(logname):
    s = re.sub(r"[ \t]+", " ", (R / "2. log" / logname).read_text(errors="ignore"))
    N = {m.group(1): int(m.group(2))
         for m in re.finditer(r"RESULT csdid_N (\w+) = (\d+)", s)}
    ATT = {m.group(1): (float(m.group(2)), float(m.group(3)), float(m.group(4)))
           for m in re.finditer(
               r"RESULT csdid (\w+) ATT: b= ?(-?[\d.]+) SE= ?([\d.]+) p=([\d.]+)", s)}
    PRE = {m.group(1): (float(m.group(2)), float(m.group(3)))
           for m in re.finditer(r"RESULT (\w+) Pre_avg b= ?(-?[\d.]+) p=([\d.]+)", s)}
    PM = {m.group(1): float(m.group(2))
          for m in re.finditer(r"RESULT premean (\w+) = ?(-?[\d.]+)", s)}
    return N, ATT, PRE, PM

st = lambda p: "^{***}" if p < .01 else "^{**}" if p < .05 else "^{*}" if p < .1 else ""
CLUST = (r"Standard errors are analytical, based on the Callaway--Sant'Anna influence "
         r"function and clustered at the village level; $N$ is the number of village-waves "
         r"entering the estimator. ")
def build(rows, fn, note, logname):
    N, ATT, PRE, PM = parse(logname)
    L = [r"% DIBANGKITKAN OTOMATIS oleh build_mech_tables.py; seluruh kolom di-parse",
         rf"% dari 2. log/{logname}. Jangan diedit tangan.",
         r"\setlength{\tabcolsep}{2pt}\footnotesize",
         r"\begin{tabular}{@{}p{0.26\textwidth}cccccc@{}}", r"\toprule",
         r"Outcome & Treated & CS(2021) & (SE) & $p$ & Pre\_avg & Observations \\",
         r" & pre-mean & ATT & & & ($p$) & \\", r"\midrule"]
    for lab, key in rows:
        if key not in ATT:
            raise SystemExit(f"ATT untuk '{key}' tidak ada di {logname}")
        b, se, p = ATT[key]
        pa, pap = PRE.get(key, (float("nan"), float("nan")))
        if key not in PM:
            raise SystemExit(
                f"rerata pra-paparan '{key}' tidak ada di {logname}; "
                f"jalankan ulang do-file mekanisme yang bersangkutan")
        pm = PM[key]
        pmS = f"{pm:.3f}" if pm < 10 else f"{pm:.2f}"
        nS = f"{N[key]:,}" if key in N else "---"
        L.append(f"{lab} & {pmS} & ${b:+.4f}{st(p)}$ & ({se:.4f}) & {p:.3f} "
                 f"& ${pa:+.4f}$ ({pap:.3f}) & {nS} \\\\")
    L += [r"\bottomrule",
          r"\multicolumn{7}{p{0.92\textwidth}}{\footnotesize " + note + r"}\\",
          r"\end{tabular}"]
    (R / "6. paper" / "tables" / fn).write_text("\n".join(L) + "\n", encoding="utf-8")
    print(fn)
    print("\n".join(L[8:8 + len(rows)]))

build([("No mobile signal", "signal_none"),
       ("Any street lighting", "light_street")],
      "tab_mech_mobilization_nb2005.tex",
      r"No mobile signal is the indicator that a village has no mobile-phone "
      r"reception. Street lighting is built from PODES items r502a and r502b, whose "
      r"2018 redesign produces a level break; its own pre-treatment aggregate is "
      r"insignificant. Callaway--Sant'Anna, doubly-robust, not-yet-treated "
      r"controls, no covariates. " + CLUST +
      r"$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.",
      "09_mech_mobilization_nb2005.log")

build([("Sports-activity group (any)", "sport_any"),
       ("Sports groups (count)", "n_sport"),
       ("Karang taruna (any)", "karang_taruna"),
       ("Village institutions (ihs)", "ihs_lembaga")],
      "tab_mech_socialcapital_nb2005.tex",
      r"Social-capital outcomes from PODES. The sports-group count and the village-"
      r"institution index both fail their own pre-treatment test, so neither is read "
      r"as evidence either way; they are reported because the mechanism discussion "
      r"refers to them. Callaway--Sant'Anna, doubly-robust, not-yet-treated "
      r"controls, no covariates. " + CLUST +
      r"$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.",
      "09_mech_socialcapital_nb2005.log")
