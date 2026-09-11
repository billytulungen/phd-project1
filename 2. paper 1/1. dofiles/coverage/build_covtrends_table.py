import pandas as pd
R='/Users/billytulungen/PhD Project/2. paper 1'
d=pd.read_csv(f'{R}/3. temp/covtrends_nb2005.csv').dropna(subset=['pre'])
LAB={'any_hh_elec':'Any household electricity','rd_asph':'Paved road access',
 'internet':'Internet available','police':'Police post present',
 'n_puskesmas':'Number of health centres','pusk_avail':'Health centre present',
 'n_schl_prm':'Number of primary schools','dist_district_cap':'Distance to district capital'}
st=lambda p:'^{***}' if p<.01 else '^{**}' if p<.05 else '^{*}' if p<.1 else ''
L=[r'% Auto-generated oleh 29_covtrends_nb2005.do + build_covtrends_table.py',
   r'\begin{tabular}{lcccc}',r'\toprule',
   r'Covariate & Pre-treatment & $p$ & Post-treatment & $p$ \\',
   r' & aggregate & & aggregate & \\',r'\midrule']
for _,r in d.iterrows():
    nm=LAB.get(r['var'].strip(),r['var'].strip())
    L.append(f"{nm} & ${r.pre:.4f}{st(r.pre_p)}$ & {r.pre_p:.3f} & ${r.post:.4f}{st(r.post_p)}$ & {r.post_p:.3f} \\\\")
L+=[r'\bottomrule',
 r'\multicolumn{5}{p{0.9\textwidth}}{\footnotesize Each row runs the benchmark',
 r"Callaway--Sant'Anna specification with the covariate as the outcome and no",
 r'controls, on the analysis sample with the always-treated cohort dropped.',
 r'A significant pre-treatment aggregate indicates that the covariate itself',
 r'trends differentially before exposure, which is why the design conditions on',
 r'covariates rather than assuming unconditional parallel trends. Population and',
 r'household counts cannot be tested here: BPS stopped disseminating them after',
 r'the 2011 wave, so they are missing for four of the seven waves and the',
 r'event-study aggregate is not estimable. Their pre-treatment growth is examined',
 r'separately over 2005--2008 in Supplementary Material Section~S7.',
 r'$^{*}p<0.1$, $^{**}p<0.05$, $^{***}p<0.01$.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_covtrends_nb2005.tex','w').write('\n'.join(L)+'\n')
print('\n'.join(L[5:14]))
