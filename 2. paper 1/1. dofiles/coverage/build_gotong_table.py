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
# [2026-09-13] MEAN dulu diketik keras. Nilainya kebetulan benar untuk empat item
# gotong, tetapi tidak bisa ditelusuri ke log mana pun, dan rerata konflik di baris
# kalibrasi (diketik 0.026) tidak pernah dihitung sama sekali; nilai pipeline-nya
# 0.0240. Kolomnya berjudul "Pre-exposure mean", jadi yang dipakai sekarang adalah
# rerata pada baris belum terpapar (D==0) yang dicetak do-file, bukan rerata seluruh
# sampel terbatas yang dulu dicetak log dan berbeda di digit ketiga.
MEAN = {m.group(1): float(m.group(2)) for m in
        re.finditer(r'RESULT premean (\w+): mean=\s*(-?[\d.]+)', _lg)}
_NEED = ['gotong_pub_high','gotong_pub_any','gotong_mus_high','gotong_mus_any','conflict_any']
_miss = [k for k in _NEED if k not in MEAN]
if _miss:
    raise SystemExit(f'GAGAL: rerata pra-paparan {_miss} tidak ada di log; '
                     'jalankan ulang 09_gotong_mechanism_nb2005.do')

# Uji lead tunggal. Catatan tabel dulu mengetik "+0.030, p=0.38"; angka itu adalah
# Pre_avg Callaway-Sant'Anna untuk gotong_high di 09_mech_direct, luaran dan sampel
# yang berbeda, bukan uji lead pada tabel ini. Uji leadnya kini benar-benar dijalankan.
_ml = re.search(r'RESULT lead1 gotong_pub_high: b=\s*(-?[\d.]+) se=\s*([\d.]+) p=\s*([\d.]+)', _lg)
if not _ml:
    raise SystemExit('GAGAL: uji lead tunggal tidak ada di log; '
                     'jalankan ulang 09_gotong_mechanism_nb2005.do')
LEAD_B, LEAD_SE, LEAD_P = float(_ml.group(1)), float(_ml.group(2)), float(_ml.group(3))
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
 f'Any communal conflict & ${cw.b:.4f}{st(cw.p)}$ & ${cp.b:.4f}{st(cp.p)}$ '
 f'& {MEAN["conflict_any"]:.3f} & {int(cw.n):,} \\\\',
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
 rf'(${LEAD_B:+.4f}$, standard error ${LEAD_SE:.4f}$, $p={LEAD_P:.2f}$), though a test built on',
 r'one lead has little power. The 2021 wave was enumerated',
 r'during the COVID-19 period, which depresses collective activity in level;',
 r'wave fixed effects absorb that shock where it is common across villages.',
 r'Standard errors are clustered at the village level. $^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_gotong_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:14]))
