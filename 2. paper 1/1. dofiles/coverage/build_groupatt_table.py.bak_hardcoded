"""Tabel ATT per kohort, dari 08_analysis_csdid_nb2005.log (17 Agu 2026).
Menggantikan tabel ketik-tangan berlabel "with lagged controls", skema kontrol
yang sudah tidak dipakai sejak perbaikan bad-control 28 Jul 2026. Kohort G3 juga
hilang dari versi lama.
"""
R='/Users/billytulungen/PhD Project/2. paper 1'
WAVE={'G3':'Wave 3 (2008)','G4':'Wave 4 (2011)','G5':'Wave 5 (2014)',
      'G6':'Wave 6 (2018)','G7':'Wave 7 (2021)','G8':'Wave 8 (2024)'}
COMP=[('G3',-.008594,.0064458,-1.33,.182),('G4',-.0121439,.0070191,-1.73,.084),
      ('G5',-.1280693,.0703531,-1.82,.069),('G6',.0322243,.0121285,2.66,.008),
      ('G7',-.0526408,.0117863,-4.47,.000),('G8',-.0244408,.0174069,-1.40,.160)]
WARG=[('G3',-.0028829,.0052806,-0.55,.585),('G4',-.0056351,.0053543,-1.05,.293),
      ('G5',-.0845881,.0568564,-1.49,.137),('G6',.0252026,.0096829,2.60,.009),
      ('G7',-.0202257,.0088013,-2.30,.022),('G8',-.0182292,.0165598,-1.10,.271)]
L=[r'% Auto-generated dari 08_analysis_csdid_nb2005.log (17 Agu 2026)',
   r'\begin{tabular}{lccccc}',r'\toprule',
   r'Cohort & First treated wave & ATT & SE & $z$ & $p$ \\',r'\midrule',
   r'\multicolumn{6}{l}{\textit{Panel A: Composite (any communal conflict)}} \\']
for g,b,se,z,p in COMP:
    L.append(f'{g} & {WAVE[g]} & ${b:+.4f}$ & {se:.4f} & ${z:+.2f}$ & {p:.3f} \\\\')
L.append(r'Simple ATT & (all cohorts) & $-0.0150$ & 0.0043 & $-3.50$ & 0.000 \\')
L+=[r'\midrule', r'\multicolumn{6}{l}{\textit{Panel B: \emph{Warga} (definition-consistent)}} \\']
for g,b,se,z,p in WARG:
    L.append(f'{g} & {WAVE[g]} & ${b:+.4f}$ & {se:.4f} & ${z:+.2f}$ & {p:.3f} \\\\')
L.append(r'Simple ATT & (all cohorts) & $-0.0060$ & 0.0034 & $-1.78$ & 0.075 \\')
L+=[r'\bottomrule',
 r'\multicolumn{6}{p{0.9\textwidth}}{\footnotesize Group-time ATTs from',
 r"Callaway--Sant'Anna with baseline PODES 2003 covariates, doubly-robust",
 r'weighting and not-yet-treated controls. G6, the Aceh Pidie Jaya cohort, is the',
 r'only positive-ATT group; Appendix Table~\ref{tab:dropaceh_g6} shows that dropping',
 r'it leaves the pooled estimate essentially unchanged. G5 contains 37 treated',
 r'villages and its estimate is correspondingly imprecise.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_group_att_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:14]))
