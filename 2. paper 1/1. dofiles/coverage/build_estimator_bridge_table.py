"""Tabel jembatan: bagaimana efek level bergantung pada CARA tren provinsi ditangani.
Sumber (semua di-parse dari log Stata, tidak ada angka ketik tangan):
  63_csdid_province_nb2005.log  -> CS baseline; CS + dummy provinsi (dripw)
  64_csdid_region_nb2005.log    -> CS + dummy region (dripw)
  65_csdid_provreg_nb2005.log   -> CS + dummy provinsi (regression adjustment)
  41_eventstudy_robust_provwave_nb2005.log -> Sun-Abraham, FE provinsi x gelombang
"""
import re
R = '/Users/billytulungen/PhD Project/2. paper 1'
def rd(n):
    s = open(f'{R}/2. log/{n}', errors='ignore').read()
    return re.sub(r'[ \t]+', ' ', re.sub(r'\n> ', '', s))

def att(txt, tag):
    m = re.search(r'RESULT (conflict_\w+) ' + tag +
                  r' ATT = (-?[\d.]+) \(SE ([\d.]+)\) p=([\d.]+) N=(\d+)', txt)
    return m.groups() if m else None

def pre(txt, after):
    """uji pre-trend gabungan yang muncul setelah posisi `after`"""
    m = re.search(r'chi2\((\d+)\) = ([\d.]+)\s*\np-value = ([\d.]+)', txt[after:])
    return m.groups() if m else None

L63, L64, L65 = rd('63_csdid_province_nb2005.log'), rd('64_csdid_region_nb2005.log'), rd('65_csdid_provreg_nb2005.log')

def row(txt, tag, y):
    m = re.search(r'RESULT ' + y + ' ' + tag + r' ATT = (-?[\d.]+) \(SE ([\d.]+)\) p=([\d.]+) N=(\d+)', txt)
    if not m: return None
    b, se, p, n = m.groups()
    pr = pre(txt, m.end())
    return dict(b=float(b), se=float(se), p=float(p), n=int(n),
                df=pr[0] if pr else '--', chi=float(pr[1]) if pr else None,
                pp=float(pr[2]) if pr else None)

SPECS = [('CS(2021), wave effects, baseline covariates', L63, 'base'),
         ('\\quad $+$ island-region indicators (doubly robust)', L64, 'isl6'),
         ('\\quad $+$ province indicators (doubly robust)',      L63, 'prov'),
         ('\\quad $+$ province indicators (regression adj.)',    L65, 'isl6')]
st = lambda p: '^{***}' if p < .01 else '^{**}' if p < .05 else '^{*}' if p < .1 else ''

L = [r'% Auto-generated oleh build_estimator_bridge_table.py dari log Stata 63/64/65/41.',
     r'% Jangan diedit tangan.',
     r'\setlength{\tabcolsep}{3pt}\footnotesize', r'\begin{tabular}{@{}p{0.33\textwidth}cccc@{}}', r'\toprule',
     r' & \multicolumn{2}{c}{Composite} & \multicolumn{2}{c}{\emph{Warga}} \\',
     r'\cmidrule(lr){2-3}\cmidrule(lr){4-5}',
     r'Handling of province-specific trends & ATT & Pre-trend & ATT & Pre-trend \\',
     r' & (SE) & $\chi^{2}$ ($p$) & (SE) & $\chi^{2}$ ($p$) \\', r'\midrule']
for lab, txt, tag in SPECS:
    a = row(txt, tag, 'conflict_any'); w = row(txt, tag, 'conflict_warga')
    if not a: continue
    def cell(r):
        if not r: return ' & ---'
        c = f' & ${r["b"]:+.4f}{st(r["p"])}$'
        return c
    def pcell(r):
        if not r or r['chi'] is None: return ' & ---'
        return f' & {r["chi"]:.1f} ({r["pp"]:.3f})'
    L.append(lab + cell(a) + pcell(a) + cell(w) + pcell(w) + r' \\')
    L.append(f'  & $({a["se"]:.4f})$ & df~{a["df"]}' +
             (f' & $({w["se"]:.4f})$ & df~{w["df"]}' if w else ' & & ') + r' \\')
    L.append(r'\addlinespace')
# Sun-Abraham dari log 41
S = rd('41_eventstudy_robust_provwave_nb2005.log')
l0 = re.search(r'L0e \| (-?[\d.]+) ([\d.]+)', S)
l1 = re.search(r'L1e \| (-?[\d.]+) ([\d.]+)', S)
sa = re.search(r'joint pretrend: chi2\((\d+)\)= *([\d.]+) p=([\d.]+)', S)
if l0 and l1 and sa:
    L.append(r'Sun--Abraham, village $+$ province $\times$ wave FE'
             f' & ${float(l0.group(1)):+.4f}^{{***}}$ & {float(sa.group(2)):.1f} ({float(sa.group(3)):.2f}) & --- & --- \\\\')
    L.append(f'  \\quad wave of exposure & $({float(l0.group(2)):.4f})$ & df~{sa.group(1)} & & \\\\')
    L.append(f'  \\quad one wave after & ${float(l1.group(1)):+.4f}^{{***}}$ $({float(l1.group(2)):.4f})$ & & & \\\\')
# baris Observations, N di-parse dari log yang sama
_ns = []
for lab, txt, tag in SPECS:
    a = row(txt, tag, 'conflict_any')
    if a: _ns.append((lab, a['n']))
if _ns:
    L.append(r'\midrule')
    L.append('Observations & ' + f'{_ns[0][1]:,}' + r' & & ' + f'{_ns[0][1]:,}' + r' & \\')
    _other = sorted({n for _, n in _ns} - {_ns[0][1]})
    if _other:
        L.append(r'\quad doubly-robust rows with province indicators & '
                 + f'{_other[0]:,}' + r' & & ' + f'{_other[0]:,}' + r' & \\')
L += [r'\bottomrule',
 r'\multicolumn{5}{p{0.95\textwidth}}{\footnotesize All rows use the same panel, '
 r"window-aligned first exposure, not-yet-treated controls and the always-treated "
 r'cohort excluded. The first four rows differ only in how province-specific '
 r'trajectories enter the Callaway--Sant\'Anna nuisance models: not at all, as '
 r'island-region indicators, or as province indicators, and under either the '
 r'doubly-robust or the regression-adjustment implementation. The doubly-robust '
 r'rows with province indicators lose group-time cells to overlap failure, which is '
 r'why their degrees of freedom fall and their standard errors inflate. The final '
 r'row absorbs the same trends as saturated fixed effects instead of conditioning on '
 r'them as covariates. Pre-trend is the joint Wald test that all pre-treatment '
 r'coefficients are zero. Standard errors are clustered at the village level. '
 r'$N$ is the number of village-waves entering the estimator. '
 r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_estimator_bridge_nb2005.tex','w').write('\n'.join(L) + '\n')
print('\n'.join(L[8:22]))
