import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_csv(f'{R}/3. temp/descriptive_nb2005.csv')
LAB={'b0_any_hh_elec':'Any household electricity','b0_rd_asph':'Paved road access',
 'b0_internet':'Internet available','b0_police':'Police post present',
 'b0_pusk_avail':'Health centre present','b0_n_schl_prm':'Number of primary schools',
 'b0_dist_district_cap':'Distance to district capital (km)',
 # [2026-09-24] 0.273 adalah rata-rata dummy pasca-perlakuan, bukan pangsa desa
 # yang pernah terpapar (0.302); label lama "Ever exposed" menyesatkan (audit #18).
 'Ever exposed MMI>=VI (absorbing)':'Post first exposure, MMI>=VI (absorbing)'}
PAN={'A':'Panel A: Outcomes','B':'Panel B: Treatment',
     'C':'Panel C: Baseline Control Variables (PODES 2003, enumerated August 2002)'}
L=[r'% Auto-generated oleh 1. dofiles/11_descriptive_nb2005.do + build_descriptive_table.py',
   r'\begin{tabular}{lrrrrr}', r'\toprule',
   r'Variable & Mean & Std.\ Dev. & Min & Max & $N$ \\', r'\midrule']
for p in ['A','B','C']:
    L.append(r'\multicolumn{6}{l}{\textit{'+PAN[p]+r'}} \\')
    for _,r in d[d.panel==p].iterrows():
        nm=LAB.get(r["var"].strip(),r["var"].strip()).replace('warga',r'\emph{warga}').replace('>=',r'$\geq$')
        f=(lambda x: f'{x:,.1f}' if abs(x)>=10 else f'{x:.3f}')
        L.append(f'{nm} & {f(r["mean"])} & {f(r["sd"])} & {r["min"]:.0f} & {f(r["max"])} & {int(r["n"]):,} \\\\')
    if p!='C': L.append(r'\addlinespace')
L += [r'\bottomrule',
 r'\multicolumn{6}{p{0.92\textwidth}}{\footnotesize Sample: KRB Medium/High',
 r'seismic-hazard zones, PODES waves 2005--2024, native 2005-boundary baseline',
 r'(43,351 villages $\times$ 7 waves). Panel C reports the baseline controls used',
 r'throughout: PODES 2003 village characteristics, entered in levels for the',
 r"Callaway--Sant'Anna nuisance model and interacted with wave dummies in the",
 r'two-way fixed-effects specifications. Control $N$ falls below the outcome $N$',
 r'because baseline characteristics are missing for a small number of villages.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_descriptive_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[4:22]))
