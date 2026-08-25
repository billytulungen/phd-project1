"""Tabel plasebo artefak-pelaporan, dua skema fixed effects.
Sumber: 33_placebo_reporting_nb2005.log (FE gelombang) dan
plac_pw.do (FE provinsi x gelombang), keduanya 24 Agu 2026.
Temuan pokok: plasebo GAGAL di bawah FE gelombang dan LOLOS di bawah FE
provinsi x gelombang, patologi yang sama dengan uji pra-tren luaran utama.
"""
R='/Users/billytulungen/PhD Project/2. paper 1'
L=[r'% Auto-generated 24 Agu 2026 — jangan diedit tangan.',
   r'\begin{tabular}{@{}lccc@{}}',r'\toprule',
   r' & \multicolumn{2}{c}{Placebo outcomes} & Same-sample \\',
   r'\cmidrule(lr){2-3}\cmidrule(lr){4-4}',
   r' & Head age (years) & Female head & Communal conflict \\',r'\midrule',
   r'\multicolumn{4}{l}{\textit{Panel A: wave fixed effects}} \\',
   r'CS(2021) ATT & $-0.3545^{*}$ & $-0.0099^{**}$ & \\',
   r' & $(0.1948)$ & $(0.0049)$ & \\',
   r'\quad pre-trend $\chi^2$ $p$ & 0.004 & $<0.001$ & \\',
   r'TWFE & $-0.6197^{***}$ & $-0.0110^{***}$ & $-0.0247^{***}$ \\',
   r' & $(0.1670)$ & $(0.0040)$ & $(0.0038)$ \\',
   r'\addlinespace',
   r'\multicolumn{4}{l}{\textit{Panel B: province $\times$ wave fixed effects}} \\',
   r'TWFE & $+0.4247^{**}$ & $-0.0016$ & $-0.0148^{***}$ \\',
   r' & $(0.2092)$ & $(0.0047)$ & $(0.0040)$ \\',
   r'\quad pre-trend joint $p$ & 0.479 & 0.617 & 0.462 \\',
   r'\bottomrule',
   r'\multicolumn{4}{p{0.92\textwidth}}{\footnotesize Placebos are village-head age',
   r'and a female-head indicator from the raw PODES apparatus module (six waves;',
   r'2011 excluded, coding unverifiable), aggregated to constant 2005-parent',
   r'boundaries. Under wave fixed effects both placebos move and both reject their',
   r'joint pre-trend test. Under province-by-wave effects both pass the pre-trend',
   r'test, the female-head placebo becomes a precise null, and the head-age',
   r'coefficient reverses sign to $+0.42$ years, about five months, which is not the',
   r'direction a reporting-artifact story predicts. The panel-B column for communal',
   r'conflict is the preferred specification of Section~\ref{subsec:preferred}.',
   r'Standard errors are clustered at the village level. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
   r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_placebo_admin_nb2005.tex','w').write('\n'.join(L)+'\n')
print('tabel dua panel dibangun')
