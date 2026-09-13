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
# [2026-09-13] Catatan tabel dulu mengetik rentang "$-0.0148$ ke $-0.0161$" sebagai
# teks keras; rentang yang benar-benar dihasilkan pipeline adalah -0.0177 ke -0.0155,
# jadi kedua ujungnya salah. Kalimat kedua juga menyebut pra-tren "insignificant under
# the lagged ones", padahal set tanpa jalan aspal signifikan pada taraf 10 persen dan
# kedua set lag bertanda negatif, bukan sekadar nol. Sekarang dihitung dari estimasi,
# dan asersi di bawah membuat kalimat kualitatifnya gagal keras kalau polanya berubah.
_LEVEL = ['none', 'base', 'baseline']
_LAG   = ['noroad', 'demo']
_att = [B[('conflict_any', k)].att for k, _ in ROWS]
_lo, _hi = min(_att), max(_att)
_lvl = [B[('conflict_any', k)] for k in _LEVEL]
_lag = [B[('conflict_any', k)] for k in _LAG]
assert all(r.pre > 0 and r.pre_p < .05 for r in _lvl), \
    'set level tidak lagi positif-signifikan; catatan tabel harus ditulis ulang'
assert all(r.pre < 0 for r in _lag), \
    'set lag tidak lagi bertanda negatif; catatan tabel harus ditulis ulang'
_nr, _dm = B[('conflict_any', 'noroad')], B[('conflict_any', 'demo')]
_NOTE_RANGE = [
    f'The composite estimate is stable across all five sets, from ${_lo:.4f}$ to',
    f'${_hi:.4f}$; what varies is the pre-treatment average, which is positive and',
    r'significant at the 5 percent level under the three level sets and negative under',
    f'the two lagged sets, where it reaches ${_nr.pre:+.4f}$ ($p = {_nr.pre_p:.2f}$) when the',
    f'paved-road control is dropped and ${_dm.pre:+.4f}$ ($p = {_dm.pre_p:.2f}$) for the geographic set.',
]
L+=[r'\bottomrule',
 r'\multicolumn{6}{p{0.92\textwidth}}{\footnotesize Each row re-estimates the',
 r"benchmark Callaway--Sant'Anna specification with a different covariate set on the",
 r'same panel. The headline row uses PODES 2003 baseline levels, enumerated August',
 r'2002 and therefore predetermined with respect to every exposure in the sample.',
 *_NOTE_RANGE,
 r"Estimates are Callaway--Sant'Anna (2021) group-time average treatment effects,",
 r'doubly-robust with not-yet-treated controls, with analytical influence-function',
 r'standard errors clustered at the village level.',
 r'Sample sizes differ because lagged covariates are unavailable in the first',
 r'wave. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_badcontrol_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[6:12]))
