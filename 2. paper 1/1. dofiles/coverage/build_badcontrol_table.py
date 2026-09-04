import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_stata(f'{R}/3. temp/badcontrol_baseline_nb2005.dta')
B={(r.outcome.strip(),r.spec.strip()):r for _,r in d.iterrows()}
st=lambda p:'^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
ROWS=[('none','No covariates (anchor)'),
      ('base','Baseline PODES 2003 levels (headline)'),
      ('baseline','Baseline 2005 levels'),
      ('noroad','Lagged set, paved road dropped'),
      ('demo','Geographic only (distance)')]
L=[r'% Auto-generated oleh 08_badcontrol_baseline_nb2005.do + build_badcontrol_table.py',
   r'\begin{tabular}{lccccc}',r'\toprule',
   r' & \multicolumn{3}{c}{Composite (\emph{conflict\_any})} & \emph{Warga} & \\',
   r'\cmidrule(lr){2-4}\cmidrule(lr){5-5}',
   r"Control set & CS(2021) ATT & (SE) & Pre\_avg ($p$) & CS(2021) ATT & Observations \\",r'\midrule']
for k,lab in ROWS:
    a=B[('conflict_any',k)]; w=B[('conflict_warga',k)]
    L.append(f'{lab} & ${a.att:.4f}{st(a.p)}$ & ({a.se:.4f}) & ${a.pre:+.4f}$ ({a.pre_p:.2f}) '
             f'& ${w.att:.4f}{st(w.p)}$ & {int(a.n):,} \\\\')
L+=[r'\bottomrule',
 r'\multicolumn{6}{p{0.92\textwidth}}{\footnotesize Each row re-estimates the',
 r"benchmark Callaway--Sant'Anna specification with a different covariate set on the",
 r'same panel. The headline row uses PODES 2003 baseline levels, enumerated August',
 r'2002 and therefore predetermined with respect to every exposure in the sample.',
 r'The composite estimate is stable across all five sets, from $-0.0148$ to',
 r'$-0.0161$; what varies is the pre-treatment average, which is significantly',
 r'positive under the level sets and insignificant under the lagged ones.',
 r"Estimates are Callaway--Sant'Anna (2021) group-time average treatment effects,",
 r'doubly-robust with not-yet-treated controls, with analytical influence-function',
 r'standard errors clustered at the village level.',
 r'Sample sizes differ because lagged covariates are unavailable in the first',
 r'wave. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_badcontrol_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[6:12]))
