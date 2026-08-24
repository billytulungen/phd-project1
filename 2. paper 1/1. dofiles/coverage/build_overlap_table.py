"""Tabel overlap / common support untuk estimator doubly-robust (checklist DiD butir 7).
Sumber: 95_overlap.do -> 5. output/tables/tab_overlap.csv
"""
import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_csv(f'{R}/5. output/tables/tab_overlap.csv')
d=d[d.anchor==2005].copy()          # baseline nb2005
L=[r'% Auto-generated oleh 95_overlap.do + build_overlap_table.py',
   r'\begin{tabular}{lrrrrrr}',r'\toprule',
   r'Cohort & Treated & Controls & Max treated & Controls above & Max & Weight in \\',
   r'wave & villages & & propensity & treated support & weight & top 1\% \\',r'\midrule']
for _,r in d.sort_values('coh_wave').iterrows():
    L.append(f"{int(r.coh_wave)} & {int(r.n_treat):,} & {int(r.n_ctrl):,} & {r.p_treat_max:.3f} & "
             f"{100*r.share_ctrl_above_tmax:.2f}\\% & {r.max_w:.2f} & {100*r.top1pct_wshare:.1f}\\% \\\\")
nb=len(pd.read_csv(f'{R}/5. output/tables/tab_overlap.csv'))
L+=[r'\bottomrule',
 r'\multicolumn{7}{p{0.92\textwidth}}{\footnotesize Overlap diagnostics for the',
 r"doubly-robust Callaway--Sant'Anna estimator, cohort by cohort. The propensity",
 r'score is fitted on the baseline covariates within each comparison. ``Controls',
 r"above treated support'' is the share of control villages whose propensity",
 r'exceeds the largest value observed among the treated, the standard support',
 r'violation; it never exceeds 5 percent in any cohort, on any of the four boundary',
 f'anchors examined ({nb} cohort-anchor cells in total). ``Weight in top 1\\%\'\' is the',
 r'share of total control weight carried by the most heavily weighted one percent of',
 r'controls; it exceeds 20 percent in three of those cells, which is where the',
 r'doubly-robust estimator leans hardest on a small number of comparison villages.',
 r'No cohort is dropped on overlap grounds.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_overlap_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:12]))
