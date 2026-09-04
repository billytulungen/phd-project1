"""Tabel artefak penentuan waktu (kontribusi kedua).
Sumber: 3. temp/timing_artifact_nb2005.dta, hasil 57_timing_artifact_nb2005.do.
Kedua penentuan waktu diestimasi pada SAMPEL YANG SAMA (N identik).
"""
import pandas as pd
R = '/Users/billytulungen/PhD Project/2. paper 1'
d = pd.read_stata(f'{R}/3. temp/timing_artifact_nb2005.dta')
d = d.assign(**{c: d[c].str.strip() for c in ['outcome', 'timing', 'term']})
G = {(r.outcome, r.timing, r.term): r for _, r in d.iterrows()}
st = lambda p: '^{***}' if p < .01 else '^{**}' if p < .05 else '^{*}' if p < .1 else ''
LAB = {'lag1': 'Exposure, one wave before', 'lag2': 'Exposure, two waves before',
       'lag3': 'Exposure, three waves before'}

L = [r'% Auto-generated oleh build_timing_artifact_table.py dari',
     r'% 57_timing_artifact_nb2005.do. Jangan diedit tangan.',
     r'\setlength{\tabcolsep}{3pt}\footnotesize', r'\begin{tabular}{lcccc}', r'\toprule',
     r' & \multicolumn{2}{c}{Composite} & \multicolumn{2}{c}{\emph{Warga}} \\',
     r'\cmidrule(lr){2-3}\cmidrule(lr){4-5}',
     r'Exposure lag & Calendar-year & Survey-aligned & Calendar-year & Survey-aligned \\',
     r'\midrule']
for t in ['lag1', 'lag2', 'lag3']:
    cs = [G[(y, tm, t)] for y in ['conflict_any', 'conflict_warga'] for tm in ['calendar', 'aligned']]
    L.append(LAB[t] + ''.join(f' & ${r.b:+.4f}{st(r.p)}$' for r in cs) + r' \\')
    L.append(''.join(f' & $({r.se:.4f})$' for r in cs) + r' \\')
    L.append(r'\addlinespace')
n = int(G[('conflict_any', 'calendar', 'lag1')].n)
L += [r'\midrule', f'Observations & {n:,} & {n:,} & {n:,} & {n:,} \\\\', r'\bottomrule',
      r'\multicolumn{5}{p{0.94\textwidth}}{\footnotesize Each column is a distributed-lag '
      r'two-way fixed-effects regression with village and wave fixed effects and standard '
      r'errors clustered at the village level. The calendar-year columns date exposure by the '
      r'calendar year of the earthquake; the survey-aligned columns date it by the May-to-May '
      r'window that matches the PODES enumeration month, so that each lag falls entirely before '
      r'the twelve-month conflict reference window. Both timings are estimated on the identical '
      r'sample, so the columns differ only in how exposure is dated. Misalignment does not '
      r'reverse any sign; it attenuates the response and displaces it by one lag. '
      r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
      r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_timing_artifact_nb2005.tex', 'w').write('\n'.join(L) + '\n')
print('\n'.join(L[6:18]))
