"""Regenerasi tab_dropaceh_g6_nb2005.tex dari log Stata (varian B: kontrol baseline).
Sebelumnya tabel ini tidak punya produsen hidup di repo, sehingga tidak
tereproduksi dan catatannya kehilangan pernyataan klaster.
"""
import re
R = '/Users/billytulungen/PhD Project/2. paper 1'
t = re.sub(r'\n> ', '', open(f'{R}/2. log/08_dropaceh_g6_nb2005.log', errors='ignore').read())
t = re.sub(r'[ \t]+', ' ', t)
pat = re.compile(r'RESULT (conflict_\w+) (\w+) B: ATT=\s*(-?[\d.]+) SE=\s*([\d.]+) '
                 r'p=\s*([\d.]+) Pre_avg=\s*(-?[\d.]+) p=\s*([\d.]+) N=(\d+)')
G = {(m.group(1), m.group(2)): m.groups()[2:] for m in pat.finditer(t)}
if not G: raise SystemExit('tidak ada baris RESULT varian B di log')
st = lambda p: '^{***}' if float(p) < .01 else '^{**}' if float(p) < .05 else '^{*}' if float(p) < .1 else ''
ROWS = [('main','Main (full sample)'), ('dropG6','Drop G6 cohort'),
        ('dropAceh','Drop Aceh province'), ('dropboth','Drop Aceh $+$ G6')]
L = [r'% Auto-generated oleh build_dropaceh_table.py dari 2. log/08_dropaceh_g6_nb2005.log',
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
    L.append(f'  {lab:<20} & ${float(a[0]):.4f}{st(a[2])}$ & ${float(a[3]):+.4f}$ ({float(a[4]):.2f}) '
             f'& ${float(w[0]):.4f}{st(w[2])}$ & {int(a[5]):,} \\\\')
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
