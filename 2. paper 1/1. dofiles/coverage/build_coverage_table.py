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
# Baris "sampel analisis" sebelumnya tidak dapat direkonsiliasi dengan baris di
# atasnya: 42,333 + 1,249 = 43,582, bukan 43,351. Selisih 231 adalah desa yang
# hadir di ketujuh gelombang tetapi punya setidaknya satu gelombang dengan
# conflict_any hilang (14,2 persen sel mereka), sehingga gugur oleh syarat deret
# outcome lengkap. Baris itu kini ditampilkan agar tabelnya menutup.
unlinked=len(pan-mfd); linked=len(pan&mfd); dropped_incomplete=full-linked
rows=[(r'Villages in the 2005 Master File Desa (universe)',univ,''),
      (r'\quad enumerated in PODES 2005',surv,f'{100*surv/univ:.1f}'),
      (r'\quad in KRB Medium/High hazard zones (risk set)',risk,f'{100*risk/univ:.1f}'),
      (r'\quad\quad observed in all seven waves',full,f'{100*full/risk:.1f}'),
      (r'\quad\quad\quad less those with an incomplete conflict series',-dropped_incomplete,''),
      (r'\quad\quad\quad with a complete conflict series',linked,f'{100*linked/risk:.1f}'),
      (r'Plus post-2005 units not linked to a 2005 parent',unlinked,''),
      (r'Analysis sample',ana,'')]
L=[r'% Auto-generated oleh 1. dofiles/coverage/build_coverage_table.py — jangan diedit tangan.',
   r'\begin{tabular}{lrr}', r'\toprule',
   r' & Villages & \% \\', r'\midrule']
for lab,n,p in rows:
    L.append(f'{lab} & {n:,} & {p} \\\\')
L += [r'\bottomrule',
 r'\multicolumn{3}{p{0.86\textwidth}}{\footnotesize The universe is the 2005 Master File Desa,',
 r'not the set of parent identifiers in the constructed panel: the latter contains'
 f' {unlinked:,} units in the analysis sample (and 13,138 overall) that correspond to villages created after',
 r'2005 whose chain linkage did not resolve to a 2005 parent; these enter the panel under their own',
 r'identifier and are retained, since the design needs only a consistent unit across waves, not a 2005 ancestor.',
 f' The {dropped_incomplete:,} villages observed in all seven waves but excluded have at least one wave with a',
 r'missing conflict outcome, and the estimation sample requires a complete series.',
 r'Percentages are shares of the universe except the last two, which are shares of the risk set.}\\',
 r'\end{tabular}']
open(f'{R}/6. paper/tables/tab_coverage_nb2005.tex','w').write('\n'.join(L)+'\n')
for lab,n,p in rows: print(f'{lab.replace(chr(92)+"quad","  "):55s} {n:8,d}  {p}')
