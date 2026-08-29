import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_csv(f'{R}/3. temp/preferred_nb2005.csv')
B={(r.outcome.strip(),r.spec.strip()):r for _,r in d.iterrows()}
st=lambda p:'^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
ROWS=[('abs_noctrl','Absorbing exposure, no covariates'),
      ('abs_ctrl','Absorbing exposure, baseline covariates'),
      ('lag0','\\quad Event study: wave of exposure'),
      ('lag1','\\quad Event study: one wave after')]
pa=B[('conflict_any','abs_ctrl')]; pw=B[('conflict_warga','abs_ctrl')]
na=B[('conflict_any','abs_noctrl')]; nw=B[('conflict_warga','abs_noctrl')]
L=[r'% Auto-generated oleh 23_preferred_nb2005.do + build_preferred_table.py',
   r'\begin{tabular}{lcc}',r'\toprule',
   r' & Any communal & \emph{Warga} \\',
   r' & conflict & (definition-stable) \\',r'\midrule']
for k,lab in ROWS:
    a=B[('conflict_any',k)]; w=B[('conflict_warga',k)]
    L.append(f'{lab} & ${a.b:.4f}{st(a.p)}$ & ${w.b:.4f}{st(w.p)}$ \\\\')
    L.append(f' & $({a.se:.4f})$ & $({w.se:.4f})$ \\\\')
    L.append(r'\addlinespace')
L+=[r'\midrule',
 f'Pre-trend joint $p$ (leads $-4,-3,-2$) & {pa.pre_p:.3f} & {pw.pre_p:.3f} \\\\',
 f'Pre-exposure mean & {pa.premean:.4f} & {pw.premean:.4f} \\\\',
 f'Effect as \\% of pre-exposure mean & {100*pa.b/pa.premean:.1f} & {100*pw.b/pw.premean:.1f} \\\\',
 # N differs by row: the no-covariate spec keeps villages whose PODES 2003
 # baseline characteristics are missing. Reporting one N understated that.
 f'Observations, covariate rows & {int(pa.n):,} & {int(pw.n):,} \\\\',
 f'Observations, no-covariate row & {int(na.n):,} & {int(nw.n):,} \\\\',
 r'\bottomrule',
 r'\multicolumn{3}{p{0.88\textwidth}}{\footnotesize All columns include village and',
 r'province $\times$ wave fixed effects, with the always-treated cohort excluded, so',
 r'no already-treated village serves as a control. Standard errors clustered at the',
 r'village level. Covariates are PODES 2003 baseline characteristics interacted with',
 r'wave dummies. The two event-study rows come from a single regression that also',
 r'includes leads at $-4$, $-3$ and $-2$ and lags at $+2$, $+3$ and $+4$; the latter',
 r'are jointly indistinguishable from zero (composite $p = 0.38$), so the effect is',
 r'confined to the two waves following exposure. $^{*}p<0.1$, $^{**}p<0.05$,',
 r'$^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_preferred_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:20]))
