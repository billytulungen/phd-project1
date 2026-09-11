"""Tabel HonestDiD atas event study Sun-Abraham. Sumber: 2. log/08_honestdid_sa_nb2005.log
(8 Agu 2026). Menggantikan tabel ketik-tangan yang terjangkar pada SA t0 = -0.0174
(vintage Juli); nilai berlaku adalah -0.0199 komposit dan -0.0075 warga.
"""
R='/Users/billytulungen/PhD Project/2. paper 1'
# (M, komposit lb, ub, warga lb, ub)
ROWS=[('0.0 (original)', -0.029, -0.010, -0.015,  0.000),
      ('0.5',            -0.044,  0.003, -0.022,  0.006),
      ('1.0',            -0.061,  0.021, -0.032,  0.016),
      ('1.5',            -0.081,  0.040, -0.043,  0.027),
      ('2.0',            -0.100,  0.059, -0.054,  0.038)]
L=[r'% Auto-generated — sumber: 08_honestdid_sa_nb2005.do (8 Agu 2026)',
   r'\begin{tabular}{lcccc}',r'\toprule',
   r' & \multicolumn{2}{c}{Composite ($t_0 = -0.0199$)} & \multicolumn{2}{c}{\emph{Warga} ($t_0 = -0.0075$)} \\',
   r'\cmidrule(lr){2-3}\cmidrule(lr){4-5}',
   r'$\bar{M}$ & lower & upper & lower & upper \\',r'\midrule']
for m,cl,cu,wl,wu in ROWS:
    f=lambda x: f'${x:+.3f}$'.replace('+','')
    L.append(f'{m:15s} & {f(cl)} & {f(cu)} & {f(wl)} & {f(wu)} \\\\')
L+=[r'\bottomrule',
 r'\multicolumn{5}{p{0.86\textwidth}}{\footnotesize\textit{Notes:} 95 percent',
 r'robust identified sets under $\Delta^{RM}(\bar{M})$ (C-LF method,',
 r'$\alpha = 0.05$), computed on the window-aligned Sun--Abraham event study',
 r'(2 pre-periods, 4 post-periods) for the wave-of-exposure effect $t_0$, under wave',
 r'fixed effects. Both outcomes admit zero at $\bar{M} = 0.5$. The corresponding',
 r'analysis on the preferred province-by-wave specification, where the',
 r'pre-treatment leads are smaller and the breakdown point correspondingly',
 r'higher, is reported in Table~\ref{tab:honestpref}.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_honestdid_sa_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[6:12]))
