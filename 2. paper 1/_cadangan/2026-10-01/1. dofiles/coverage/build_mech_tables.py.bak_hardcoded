"""Dua tabel mekanisme apendiks.
ATT/SE/p/Pre_avg: log 8 Agu 2026 (diverifikasi, dipertahankan sebagai konstanta).
N: di-parse dari baris "RESULT csdid_N" pada log Stata, jadi kolom Observations
   tereproduksi dari output Stata, bukan diketik tangan.
"""
import re
R = '/Users/billytulungen/PhD Project/2. paper 1'

def _NS(log):
    s = re.sub(r'[ \t]+', ' ', open(f'{R}/2. log/{log}', errors='ignore').read())
    return {m.group(1): int(m.group(2)) for m in re.finditer(r'RESULT csdid_N (\w+) = (\d+)', s)}

NMOB = _NS('09_mech_mobilization_nb2005.log')
NSOC = _NS('09_mech_socialcapital_nb2005.log')
st = lambda p: '^{***}' if p < .01 else '^{**}' if p < .05 else '^{*}' if p < .1 else ''

CLUST = (r"Standard errors are analytical, based on the Callaway--Sant'Anna influence "
         r"function and clustered at the village level; $N$ is the number of village-waves "
         r"entering the estimator. ")

def build(rows, fn, note, nmap):
    L = [r'% Auto-generated oleh build_mech_tables.py. ATT dari log 8 Agu 2026;',
         r'% N di-parse dari RESULT csdid_N pada log Stata. Jangan diedit tangan.',
         r'\setlength{\tabcolsep}{2pt}\footnotesize', r'\begin{tabular}{@{}p{0.26\textwidth}cccccc@{}}', r'\toprule',
         r'Outcome & Treated & CS(2021) & (SE) & $p$ & Pre\_avg & Observations \\',
         r' & pre-mean & ATT & & & ($p$) & \\', r'\midrule']
    for lab, pm, b, se, p, pa, pap, key in rows:
        pmS = '---' if pm is None else (f'{pm:.3f}' if pm < 10 else f'{pm:.2f}')
        nS = f'{nmap[key]:,}' if key in nmap else '---'
        L.append(f'{lab} & {pmS} & ${b:+.4f}{st(p)}$ & ({se:.4f}) & {p:.3f} '
                 f'& ${pa:+.4f}$ ({pap:.3f}) & {nS} \\\\')
    L += [r'\bottomrule',
          r'\multicolumn{7}{p{0.92\textwidth}}{\footnotesize ' + note + r'}\\',
          r'\end{tabular}']
    open(f'{R}/6. paper/tables/{fn}', 'w').write('\n'.join(L) + '\n')
    print(fn); print('\n'.join(L[6:6 + len(rows)]))

build([('No mobile signal',    0.1136, -0.0003, 0.0064, 0.9644, 0.0268, 0.0000, 'signal_none'),
       ('Any street lighting', 0.7142,  0.0458, 0.0086, 0.0000, 0.0057, 0.4874, 'light_street')],
      'tab_mech_mobilization_nb2005.tex',
      r'No mobile signal is the indicator that a village has no mobile-phone '
      r'reception. Street lighting is built from PODES items r502a and r502b, whose '
      r'2018 redesign produces a level break; its own pre-treatment aggregate is '
      r"insignificant. Callaway--Sant'Anna, doubly-robust, not-yet-treated "
      r'controls, no covariates. ' + CLUST +
      r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.', NMOB)

build([('Sports-activity group (any)', 0.9432,  0.0003, 0.0049, 0.9494,  0.0002, 0.9499, 'sport_any'),
       ('Sports groups (count)',       3.7175,  0.1044, 0.0455, 0.0218,  0.1133, 0.0001, 'n_sport'),
       ('Karang taruna (any)',         0.8570,  0.0006, 0.0114, 0.9555, -0.0100, 0.1152, 'karang_taruna'),
       ('Village institutions (ihs)',  None,   -0.0077, 0.0244, 0.7507,  0.2106, 0.0008, 'ihs_lembaga')],
      'tab_mech_socialcapital_nb2005.tex',
      r'Social-capital outcomes from PODES. The sports-group count and the village-'
      r'institution index both fail their own pre-treatment test, so neither is read '
      r'as evidence either way; they are reported because the mechanism discussion '
      r"refers to them. Callaway--Sant'Anna, doubly-robust, not-yet-treated "
      r'controls, no covariates. ' + CLUST +
      r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.', NSOC)
