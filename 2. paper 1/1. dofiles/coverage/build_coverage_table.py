"""Bangun tabel cakupan sampel (semesta 2005 -> sampel analisis).
Sumber semesta: MFD_PODES06-FIN.dbf (master wilayah 2005), BUKAN unit panel,
karena unit id_parent_2005 memuat desa pasca-2005 yang gagal ditautkan.
Keluaran: 6. paper/tables/tab_coverage_nb2005.tex
"""
import pandas as pd
from dbfread import DBF
R='/Users/billytulungen/PhD Project/2. paper 1'
m=pd.DataFrame(list(DBF(f'{R}/00. rawdata/PODES/PODES 2005/MFD_PODES06-FIN.dbf',encoding='latin-1')))
for c in ['PROP','KABU','KECA','DESA']: m[c]=m[c].astype(str).str.strip()
m=m[(m.DESA!='000')&(m.DESA!='')]
mfd=set(m.PROP+m.KABU+m.KECA+m.DESA)
survey=set(pd.read_csv(f'{R}/00. rawdata/PODES/PODES 2005/podes2005_iddesa_gab.csv',dtype=str).iddesa_gab.str.strip())
u=pd.read_stata(f'{R}/4. cleandata/podes_panel_p2005_unbalanced.dta',columns=['id_parent_2005','year_podes'])
u['id_parent_2005']=u.id_parent_2005.astype(str).str.strip()
nw=u.groupby('id_parent_2005').year_podes.nunique()
k5=pd.read_csv(f'{R}/4. cleandata/krb_flag_native_b2005.csv',dtype={'id_parent_2005':str})
ks=set(k5.loc[k5.in_sample==1,'id_parent_2005'].str.strip())
pan=set(pd.read_stata(f'{R}/4. cleandata/analysis_panel_nb2005.dta',columns=['id_parent_2005']).id_parent_2005.astype(str).str.strip())
gen7=set(nw[(nw==7)&(nw.index.isin(mfd))].index)

univ=len(mfd); surv=len(mfd&survey); risk=len(ks&mfd); full=len(ks&gen7); ana=len(pan)
rows=[(r'Villages in the 2005 Master File Desa (universe)',univ,''),
      (r'\quad enumerated in PODES 2005',surv,f'{100*surv/univ:.1f}'),
      (r'\quad in KRB Medium/High hazard zones (risk set)',risk,f'{100*risk/univ:.1f}'),
      (r'\quad\quad observed in all seven waves',full,f'{100*full/risk:.1f}'),
      (r'Analysis sample',ana,'')]
L=[r'% Auto-generated oleh 1. dofiles/coverage/build_coverage_table.py — jangan diedit tangan.',
   r'\begin{tabular}{lrr}', r'\toprule',
   r' & Villages & \% \\', r'\midrule']
for lab,n,p in rows:
    L.append(f'{lab} & {n:,} & {p} \\\\')
L += [r'\bottomrule',
 r'\multicolumn{3}{p{0.86\textwidth}}{\footnotesize The universe is the 2005 Master File Desa,',
 r'not the set of parent identifiers in the constructed panel: the latter contains'
 f' {len(pan-mfd)+0:,} units in the analysis sample (and 13,138 overall) that correspond to villages created after',
 r'2005 whose chain linkage did not resolve to a 2005 parent. Percentages in the',
 r'last two rows are shares of the universe and of the risk set, respectively.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_coverage_nb2005.tex','w').write('\n'.join(L)+'\n')
for lab,n,p in rows: print(f'{lab.replace(chr(92)+"quad","  "):55s} {n:8,d}  {p}')
