"""Tabel sensitivitas tahun awal katalog gempa.
Angka dari 31_lookback_nb2005.do (TWFE) dan 31b_lookback_cs_nb2005.do (CS).
Kohort per jendela dibangun oleh build_lookback_cohorts.py dari
3. temp/mmi_event_native_b2005.csv.
"""
R='/Users/billytulungen/PhD Project/2. paper 1'
ROWS=[('1990 (baseline)', -0.0202, 0.0033, -0.0150, 0.0043, 227045, 9856),
      ('1995',            -0.0193, 0.0033, -0.0143, 0.0042, 231049, 9263),
      ('2000',            -0.0172, 0.0032, -0.0122, 0.0041, 236005, 8483)]
L=[r'% Auto-generated — sumber: 31_lookback_nb2005.do, 31b_lookback_cs_nb2005.do',
   r'\begin{tabular}{lccccc}', r'\toprule',
   r'Catalogue & Absorbing TWFE & Callaway--Sant\'{}Anna & $N$ (CS) & Always-treated \\',
   r'start year & (SE) & (SE) & & villages dropped \\', r'\midrule']
for lab,t,ts,c,cs,n,at in ROWS:
    L.append(f'{lab} & ${t:.4f}^{{***}}$ & ${c:.4f}^{{***}}$ & {n:,} & {at:,} \\\\')
    L.append(f' & $({ts:.4f})$ & $({cs:.4f})$ & & \\\\')
L+=[r'\bottomrule',
 r'\multicolumn{5}{p{0.9\textwidth}}{\footnotesize Each row rebuilds the',
 r'first-exposure cohort using only earthquakes from the stated year onward, then',
 r're-estimates the absorbing TWFE (baseline controls interacted with wave, village',
 r'and wave fixed effects) and the primary Callaway--Sant\'{}Anna specification.',
 r'Shortening the catalogue moves villages shaken in the 1990s out of the',
 r'always-treated cohort and into the comparison group, which raises the estimation',
 r'sample and attenuates the estimate by 15 percent (TWFE) and 18 percent (CS). All',
 r'six estimates are significant at the 1 percent level. Standard errors are',
 r'clustered at the village level. The 1990 start is retained',
 r'because it is the only one under which cohort assignment is not contaminated by',
 r'unobserved pre-panel exposure; the attenuation under shorter catalogues is',
 r'reported rather than resolved.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_lookback_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:12]))
