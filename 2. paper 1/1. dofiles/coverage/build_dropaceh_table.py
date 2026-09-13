"""Regenerasi tab_dropaceh_g6_nb2005.tex dari postfile 08_dropaceh_g6_nb2005.do.
Sebelumnya tabel ini tidak punya produsen hidup di repo, sehingga tidak
tereproduksi dan catatannya kehilangan pernyataan klaster.
"""
import os, pathlib
import pandas as pd
R = '/Users/billytulungen/PhD Project/2. paper 1'

# [2026-09-13] Sumber diganti dari log ke postfile. Pembangun ini dulu mem-regex
# "2. log/08_dropaceh_g6_nb2005.log" dan menuntut akhiran varian " B:" yang tidak
# lagi dicetak do-file-nya, jadi ia berhenti tanpa menghasilkan apa pun. Do-file
# sudah menulis "3. temp/dropaceh_g6_nb2005.dta" lewat postfile, sumber yang sama
# dipakai build_badcontrol_table.py, dan itu kebal terhadap perubahan format cetak.
DTA = pathlib.Path(f'{R}/3. temp/dropaceh_g6_nb2005.dta')
DO  = pathlib.Path(f'{R}/1. dofiles/08_dropaceh_g6_nb2005.do')
if not DTA.exists():
    raise SystemExit(f'{DTA.name} tidak ada; jalankan 08_dropaceh_g6_nb2005.do dulu')
# Penjaga kesegaran: postfile ditulis di akhir run, jadi kalau ia lebih tua
# daripada do-file-nya, spesifikasi sudah berubah sejak angka ini dihasilkan.
if DTA.stat().st_mtime < DO.stat().st_mtime:
    raise SystemExit(f'{DTA.name} lebih tua daripada {DO.name}; jalankan ulang do-file-nya')
d = pd.read_stata(DTA)
G = {(r.outcome.strip(), r.spec.strip()): r for _, r in d.iterrows()}
if len(G) != 8:
    raise SystemExit(f'diharapkan 8 baris (2 luaran x 4 spesifikasi), ditemukan {len(G)}')
st = lambda p: '^{***}' if p < .01 else '^{**}' if p < .05 else '^{*}' if p < .1 else ''
ROWS = [('main','Main (full sample)'), ('dropG6','Drop G6 cohort'),
        ('dropAceh','Drop Aceh province'), ('dropboth','Drop Aceh $+$ G6')]
L = [r'% Auto-generated oleh build_dropaceh_table.py dari 3. temp/dropaceh_g6_nb2005.dta',
     r'% CS(2021) dripw, notyet, long2, kontrol baseline level. Jangan diedit tangan.',
     r'\begin{table}[H]', r'  \centering',
     r'  \caption{Robustness: Dropping the G6 Cohort and Aceh Province\\',
     r'    \textit{Baseline: nb2005, window-aligned first exposure, CS(2021) with',
     r'    baseline controls. Takeaway: the headline estimate is stable when the',
     r'    positive-outlier G6/Aceh cohort is removed, so the outlier neither',
     r'    drives nor materially attenuates the result.}}',
     r'  \label{tab:dropaceh_g6}',
     r'  \small',
     r'  \begin{tabular}{lcccc}', r'  \toprule',
     r'   & \multicolumn{2}{c}{Composite (\emph{conflict\_any})} & \emph{Warga} & \\',
     r'  \cmidrule(lr){2-3}\cmidrule(lr){4-4}',
     r'  Specification & CS(2021) ATT & Pre\_avg ($p$) & CS(2021) ATT & $N$ \\', r'  \midrule']
for key, lab in ROWS:
    a = G[('conflict_any', key)]; w = G[('conflict_warga', key)]
    L.append(f'  {lab:<20} & ${a.att:.4f}{st(a.p)}$ & ${a.pre:+.4f}$ ({a.pre_p:.2f}) '
             f'& ${w.att:.4f}{st(w.p)}$ & {int(a.n):,} \\\\')
L += [r'  \bottomrule',
 r'  \multicolumn{5}{p{\dimexpr\textwidth-2\tabcolsep\relax}}{\footnotesize',
 r'    Each row re-estimates the benchmark CS(2021) specification (doubly-robust',
 r'    weighting, not-yet-treated controls, \texttt{long2}, baseline covariates)',
 r'    on a restricted sample. G6 is the Aceh Pidie Jaya cohort, the only cohort',
 r'    with a positive ATT; Aceh province is identified by the first two digits of',
 r'    the village identifier. Pre\_avg is the aggregate pre-treatment event-study',
 r'    coefficient (a conditional parallel-trends test). Standard errors are',
 r'    analytical, based on the Callaway--Sant\'Anna influence function and',
 r'    clustered at the village level. $N$ is the number of village-waves entering',
 r'    the estimator.',
 r'    $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}',
 r'  \end{tabular}', r'\end{table}']
open(f'{R}/6. paper/tables/tab_dropaceh_g6_nb2005.tex','w').write('\n'.join(L) + '\n')
print('\n'.join(L[9:14]))
