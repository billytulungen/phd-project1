"""Tabel konvergensi lima desain -> 6. paper/tables/tab_convergence_nb2005.tex
Baris 1-5 dari 22_convergence_nb2005.do; baris 6 (stacked lokal) dari
16_local_stacked_nb2005.do, yang strukturnya berbeda dan tidak bisa disatukan.
"""
import re
import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_csv(f'{R}/3. temp/convergence_nb2005.csv')
pre=float(d.premean.iloc[0])
def st(p): return '^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
LAB={'TWFE absorbing, prov x wave FE':'Absorbing TWFE, province $\\times$ wave FE',
     'Finite-duration (two waves), prov x wave':'Finite duration (two waves)',
     'Event study, wave of exposure':'\\quad Event study: wave of exposure',
     'Event study, one wave after':'\\quad Event study: one wave after',
     "Callaway-Sant'Anna (2021), wave FE":"Callaway--Sant'Anna (2021)"}
L=[r'% Auto-generated — jangan diedit tangan.',
   r'% Sumber: 22_convergence_nb2005.do (baris 1-5), 16_local_stacked_nb2005.do (baris 6).',
   r'\setlength{\tabcolsep}{3pt}\footnotesize', r'\begin{tabular}{lccccc}', r'\toprule',
   r'Design & Estimate & \% of pre- & Pre-trend & $N$ \\',
   r' & (SE) & exposure mean & joint $p$ & \\', r'\midrule']
for _,r in d.iterrows():
    lab=LAB.get(r.desain.strip(),r.desain.strip())
    pp = f'{r.pre_p:.3f}' if pd.notna(r.pre_p) and r.pre_p<=1 else '---'
    L.append(f'{lab} & ${r.b:.4f}{st(r.p)}$ & {100*r.b/pre:.1f} & {pp} & {int(r.n):,} \\\\')
    L.append(f' & $({r.se:.4f})$ & & & \\\\')
# [2026-09-12] Baris ini dulu diketik sebagai konstanta dan sudah tidak cocok
# dengan lognya: -0,0153 (0,0039) N 149.130 melawan -0,0174 (0,0040) N 147.905.
# Sekarang di-parse dari 2. log/16_local_stacked_nb2005.log.
_lg = open(f'{R}/2. log/16_local_stacked_nb2005.log', errors='ignore').read()
# [2026-09-13] SE berklaster gempa dan jumlah gempa dulu dipatok keras di catatan
# ("24 earthquakes", "$0.0093$"). Log 16 sekarang memberi SE 0.0098, jadi catatan
# tabel bertentangan dengan tabelnya sendiri. Keduanya kini diparsing.
_me = re.search(r'RESULT conflict_any_eclust: D= *(-?[\d.]+) \(SE *([\d.]+)\)'
                r'[^\n]*nclust=(\d+)', _lg)
if not _me:
    raise SystemExit('tidak ada baris RESULT conflict_any_eclust di log 16')
_se_e = f'{float(_me.group(2)):.4f}'
_ne   = _me.group(3)

_m = re.search(r'RESULT conflict_any_vclust: D= *(-?[\d.]+) \(SE *([\d.]+)\) '
               r'p=([\d.]+) N=(\d+)', _lg)
if not _m:
    raise SystemExit('baris stacked tidak terbaca dari log 16')
_b, _se, _p, _n = float(_m.group(1)), float(_m.group(2)), float(_m.group(3)), int(_m.group(4))
_pm = re.search(r'RESULT conflict_any_placebo[^\n]*p=([\d.]+)', _lg)
_pp = f'{float(_pm.group(1)):.3f}' if _pm else '---'
L += [r'\addlinespace',
 f'Stacked within-earthquake & ${_b:.4f}{st(_p)}$ & {100*_b/pre:.1f} & {_pp} & {_n:,} \\\\',
 f' & $({_se:.4f})$ & & & \\\\',
 r'\bottomrule',
 r'\multicolumn{5}{p{0.94\textwidth}}{\footnotesize Rows 1--5 are estimated on the',
 r'same sample (KRB Medium/High, always-treated cohort excluded) with baseline',
 r'PODES 2003 controls; standard errors clustered at the village level. Pre-trend',
 f'joint $p$ tests leads at $-4$, $-3$ and $-2$ against zero. The pre-exposure mean is {pre:.4f}.',
 r"Callaway--Sant'Anna uses wave fixed effects, since the estimator does not",
 r'accommodate province $\times$ wave absorption; its pre-trend is reported',
 r'separately via \texttt{estat pretrend}. The stacked design compares villages',
 r'exposed at MMI $\geq$ VI to villages that felt the \emph{same} earthquake at',
 r'MMI $\in [4,6)$, with event $\times$ village and event $\times$ wave fixed',
 rf'effects over {_ne} earthquakes; clustering by earthquake widens its standard error',
 rf'to ${_se_e}$. $^{{*}}p<0.1$, $^{{**}}p<0.05$, $^{{***}}p<0.01$.}}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_convergence_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[6:20]))
