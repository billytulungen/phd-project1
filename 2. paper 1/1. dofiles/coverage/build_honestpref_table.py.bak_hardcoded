R='/Users/billytulungen/PhD Project/2. paper 1'
ROWS=[('Original', -0.024, -0.004), ('0.00', -0.023, -0.004), ('0.25', -0.026, -0.001),
      ('0.50', -0.031,  0.003), ('0.75', -0.037,  0.009), ('1.00', -0.043,  0.016)]
L=[r'% Auto-generated — sumber: 36_honestdid_preferred_nb2005.do',
   r'\begin{tabular}{lccc}',r'\toprule',
   r'$\bar{M}$ & Lower & Upper & Excludes zero \\',r'\midrule']
for m,lo,hi in ROWS:
    ex = 'Yes' if hi < 0 else 'No'
    lab = m if m=='Original' else f'${m}$'
    L.append(f'{lab} & ${lo:.3f}$ & ${hi:.3f}$ & {ex} \\\\')
L+=[r'\bottomrule',
 r'\multicolumn{4}{p{0.82\textwidth}}{\footnotesize Relative-magnitudes identified',
 r'sets \citep{rambachan_roth2023} for the preferred specification of',
 r'Section~\ref{subsec:preferred}. $\bar{M}$ is the permitted post-treatment',
 r'violation as a multiple of the largest deviation between consecutive',
 # DIPERBARUI 2026-08-27. Sumber: 2. log/36_honestdid_preferred_nb2005.log,
 # baris 'MAX deviasi (yardstick M=1)' = 0.01174 dan 'rasio yardstick/efek
 # (lag0)' = 0.694, dihitung SETELAH bin ujung (leadfar/lagfar) menghapus
 # observasi rel<=-5 dan rel>=+5 dari kategori referensi. Nilai lama 0.0112/
 # 0.64 berasal dari spesifikasi tanpa bin dan dibagi lag1, bukan lag0 yang
 # sebenarnya dipertahankan honestdid. Jaga agar tetap sinkron dengan log itu.
 r'pre-treatment leads. In this specification that yardstick is $0.0117$, which is',
 r'$0.69$ times the effect being defended; under the wave-fixed-effects',
 r'specification it was $0.037$, or $2.2$ times the effect, which is why the',
 r'breakdown point moves. The identified set excludes zero through',
 r'$\bar{M} = 0.25$ and admits zero at $\bar{M} = 0.50$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_honestdid_preferred.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[4:11]))
