"""Bangun panel gotong royong tingkat desa dari Podes mentah.
Variabelnya BERPINDAH NOMOR antargelombang -- 2018: r809a/b, 2021 & 2024: r808a/b --
jadi ekstraksi mengikuti layout, bukan pola penomoran. Skala identik di ketiganya:
1 = ada, sebagian besar warga terlibat; 2 = ada, sebagian kecil; 3 = tidak ada kebiasaan.
Podes 2014 memakai konstruk biner yang berbeda dan TIDAK disertakan.
Output: 3. temp/gotong_panel.csv  (id_parent_2003 x year_podes)
"""
import os
import pandas as pd
# Akar proyek: hormati PROJECT_ROOT bila diset (replikasi), jika tidak jalur penulis.
R=os.environ.get('PROJECT_ROOT','/Users/billytulungen/PhD Project/2. paper 1')
SPEC={2018:('00. rawdata/PODES/PODES 2018/podes18.dta','r809a','r809b'),
      2021:('00. rawdata/PODES/PODES 2021/podes21_desa_3.dta','r808a','r808b'),
      2024:('00. rawdata/PODES/PODES 2024/podes2024_desa_02.dta','r808a','r808b')}
cw=pd.read_stata(f'{R}/3. temp/crosswalk_all_waves_to_2003.dta')
cw['id_raw_str']=cw.id_raw_str.astype(str).str.strip()
cw['id_parent_2003']=cw.id_parent_2003.astype(str).str.strip()
out=[]
for y,(f,va,vb) in SPEC.items():
    d=pd.read_stata(f'{R}/{f}',columns=['r101','r102','r103','r104',va,vb],convert_categoricals=False)
    z=lambda s,n: s.astype(str).str.strip().str.replace(r'\.0$','',regex=True).str.zfill(n)
    d['id']=z(d.r101,2)+z(d.r102,2)+z(d.r103,3)+z(d.r104,3)
    d=d.rename(columns={va:'a',vb:'b'})
    for c in ('a','b'): d[c]=pd.to_numeric(d[c],errors='coerce')
    d=d[d[['a','b']].isin([1,2,3]).all(axis=1)]
    d['gotong_pub_high']=(d.a==1).astype(int)
    d['gotong_pub_any']=d.a.isin([1,2]).astype(int)
    d['gotong_mus_high']=(d.b==1).astype(int)
    d['gotong_mus_any']=d.b.isin([1,2]).astype(int)
    m=cw[cw.year_podes==y][['id_raw_str','id_parent_2003']].drop_duplicates('id_raw_str')
    d=d.merge(m,left_on='id',right_on='id_raw_str',how='inner')
    print(f'{y}: {len(d):,} desa tercocok ({100*len(d)/len(m):.1f}% dari {len(m):,} kode wave)')
    g=d.groupby('id_parent_2003')[['gotong_pub_high','gotong_pub_any','gotong_mus_high','gotong_mus_any']].max()
    g['year_podes']=y
    out.append(g.reset_index())
p=pd.concat(out)
p.to_csv(f'{R}/3. temp/gotong_panel.csv',index=False)
print(f'\npanel: {len(p):,} baris, {p.id_parent_2003.nunique():,} desa induk')
print(p.groupby('year_podes')[['gotong_pub_high','gotong_mus_high']].mean().round(3).to_string())
