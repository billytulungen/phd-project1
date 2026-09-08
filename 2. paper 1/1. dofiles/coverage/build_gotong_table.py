import pandas as pd, re
R='/Users/billytulungen/PhD Project/2. paper 1'

# DIPERBAIKI 2026-09-08. Catatan tabel dulu mengetik estimasi CS sebagai teks keras
# (-0.0330, p=0.008); nilai yang benar-benar dihasilkan pipeline adalah -0.0324,
# p=0.022, jadi catatan itu menaikkan signifikansinya dari 5 ke 1 persen. Sekarang
# dibaca dari log. Ditemukan oleh coverage/verify_manuscript.py.
_lg = open(f'{R}/2. log/09_gotong_mechanism_nb2005.log', errors='ignore').read()
_m = re.search(r'RESULT csdid gotong_pub_high: b=\s*(-?[\d.]+)\s+SE=\s*([\d.]+)\s+p=\s*([\d.]+)', _lg)
if not _m:
    raise SystemExit('GAGAL: estimasi CS gotong_pub_high tidak ada di log; jalankan 09_gotong_mechanism_nb2005.do dulu')
CS_B, CS_SE, CS_P = float(_m.group(1)), float(_m.group(2)), float(_m.group(3))
d=pd.read_stata(f'{R}/3. temp/gotong_did.dta')
B={(r.outcome.strip(),r.fe.strip()):r for _,r in d.iterrows()}
MEAN={'gotong_pub_high':0.863,'gotong_pub_any':0.994,
      'gotong_mus_high':0.911,'gotong_mus_any':0.996,'conflict_any':0.0}
st=lambda p:'^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
ROWS=[('gotong_pub_high','Public-purpose \\emph{gotong royong}, high involvement'),
      ('gotong_pub_any', '\\quad any involvement'),
      ('gotong_mus_high','Misfortune-response \\emph{gotong royong}, high involvement'),
      ('gotong_mus_any', '\\quad any involvement')]
L=[r'% Auto-generated oleh 09_gotong_mechanism_nb2005.do + build_gotong_table.py',
   r'\setlength{\tabcolsep}{3pt}\footnotesize', r'\begin{tabular}{@{}p{0.33\textwidth}cccc@{}}',r'\toprule',
   r' & Wave FE & Province $\times$ & Pre-exposure & \\',
   r'Outcome & & wave FE & mean & $N$ \\',r'\midrule']
for k,lab in ROWS:
    w=B[(k,'wave')]; p=B[(k,'provwave')]
    L.append(f'{lab} & ${w.b:.4f}{st(w.p)}$ & ${p.b:.4f}{st(p.p)}$ & {MEAN[k]:.3f} & {int(w.n):,} \\\\')
    L.append(f' & $({w.se:.4f})$ & $({p.se:.4f})$ & & \\\\')
    L.append(r'\addlinespace')
cw=B[('conflict_any','wave')]; cp=B[('conflict_any','provwave')]
L+=[r'\midrule',
 r'\multicolumn{5}{l}{\textit{Power calibration on the same restricted sample}} \\',
 f'Any communal conflict & ${cw.b:.4f}{st(cw.p)}$ & ${cp.b:.4f}{st(cp.p)}$ & 0.026 & {int(cw.n):,} \\\\',
 f' & $({cw.se:.4f})$ & $({cp.se:.4f})$ & & \\\\',
 r'\bottomrule',
 r'\multicolumn{5}{p{0.9\textwidth}}{\footnotesize \emph{Gotong royong} is measured on',
 r'an identical three-point scale in PODES 2018, 2021 and 2024 (1 = present, most',
 r'residents involved; 2 = present, few involved; 3 = no such custom); the item is',
 r'absent or differently coded in earlier waves, so the window is three waves. Only',
 r'cohorts first exposed in 2021 and 2024 are identified within it (942 villages,',
 r'1.8 percent of village-waves treated); villages exposed at or before 2018 are',
 r'always-treated here and dropped. The calibration row shows that the conflict',
 r'effect itself loses significance on this restricted sample under the preferred',
 r'fixed effects, so these estimates are low-powered by construction. A',
 rf"Callaway--Sant'Anna estimate on the same item gives ${CS_B:.4f}$ (standard error ${CS_SE:.4f}$, $p={CS_P:.3f}$),",
 r'and the single pre-treatment lead the three waves permit does not reject',
 r'($+0.030$, $p=0.38$), though a test built on one lead has little power',
 r'The 2021 wave was enumerated',
 r'during the COVID-19 period, which depresses collective activity in level;',
 r'wave fixed effects absorb that shock where it is common across villages.',
 r'Standard errors are clustered at the village level. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_gotong_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:14]))
