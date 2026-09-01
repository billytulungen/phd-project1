import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_stata(f'{R}/3. temp/slopebalance_nb2005.dta')
B={(r.outcome.strip(),r.spec.strip()):r for _,r in d.iterrows()}
st=lambda p: '^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
LAB=[('main','Baseline controls (PODES 2003 levels)'),
     ('slope','$+$ pre-treatment growth slopes')]
L=[r'% Auto-generated oleh 08_slopebalance_nb2005.do + build_slopebalance_table.py',
   r'\begin{tabular}{lcccc}', r'\toprule',
   r' & \multicolumn{2}{c}{Composite (\emph{conflict\_any})} & \emph{Warga} & \\',
   r'\cmidrule(lr){2-3}\cmidrule(lr){4-4}',
   r"Control set & CS(2021) ATT & Pre\_avg ($p$) & CS(2021) ATT & $N$ \\", r'\midrule']
for k,lab in LAB:
    a=B[('conflict_any',k)]; w=B[('conflict_warga',k)]
    L.append(f'{lab} & ${a.att:.4f}{st(a.p)}$ & ${a.pre:.4f}$ ({a.pre_p:.2f}) '
             f'& ${w.att:.4f}{st(w.p)}$ & {int(a.n):,} \\\\')
L += [r'\bottomrule',
 r'\multicolumn{5}{p{0.9\textwidth}}{\footnotesize The second row adds each',
 r"village's pre-treatment growth in $\ln$(population) and $\ln$(households),",
 r'measured 2005--2008 and held time-invariant, to the baseline control set',
 r'(available for all 43,351 villages). Conditioning on these slopes directly is a',
 r'regression adjustment for differential pre-treatment trajectories; it addresses',
 r'the same concern as reweighting or matching on trends, though it is not',
 r'equivalent to entropy balancing or coarsened exact matching. The estimate is',
 r"Estimates are Callaway--Sant'Anna (2021) group-time average treatment effects,",
 r'doubly-robust with not-yet-treated controls, with analytical influence-function',
 r'standard errors clustered at the village level.',
 r'essentially unchanged. Pre\_avg is the aggregate pre-treatment event-study',
 r'coefficient. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_slopebalance_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[6:9]))
