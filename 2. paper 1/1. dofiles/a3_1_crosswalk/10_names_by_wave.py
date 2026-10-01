"""10_names_by_wave.py (2026-09-30)
Bangun tabel (gelombang, id_mentah, nama desa, nama kec, kode kec) untuk PODES 2005-2024
dan nama untuk kode induk crosswalk lama (vintage P). Hanya baca data mentah di BILLY.
Output: 3. temp/trace2005/names_raw.parquet, names_P.parquet
"""
import pandas as pd, dbfread, re, warnings
warnings.filterwarnings('ignore')
R = "/Volumes/BILLY/PhD-Archive/paper1-offload/00. rawdata/PODES"
OUT = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
P1 = "/Users/billytulungen/PhD Project/2. paper 1/3. temp"
LEG = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/legacy_chain_podes.dta"

def nrm(s):
    s = str(s).upper()
    s = re.sub(r'\b(DESA|KELURAHAN|KEL|DS|KAMPUNG|KAMPONG|GAMPONG|GAMPOENG|NAGARI|JORONG|NEGERI|NEGERI ADM|DUSUN|LEMBANG|PEKON|TIUH|KAMPUNG ADAT|DESA ADAT|KUTA)\b\.?', ' ', s)
    s = re.sub(r'[^A-Z0-9]', '', s)
    return s

rows = []
# 2005: kode survei = MFD_PODES06 kode baru
m = pd.DataFrame(iter(dbfread.DBF(f"{R}/PODES 2005/MFD_PODES06-FIN.dbf", char_decode_errors='ignore'))).astype(str)
kec = m[(m.DESA == '000') & (m.KECA != '000')].assign(kk=lambda d: d.PROP + d.KABU + d.KECA)[['kk', 'NAMA']].rename(columns={'NAMA': 'nm_kec'})
d = m[(m.DESA != '000')].assign(id=lambda d: d.PROP + d.KABU + d.KECA + d.DESA, kk=lambda d: d.PROP + d.KABU + d.KECA)
d = d.merge(kec, on='kk', how='left')
raw05 = set(pd.read_csv(f"{R}/PODES 2005/podes2005_iddesa_gab.csv", dtype=str).iddesa_gab)
d = d[d.id.isin(raw05)]
rows.append(pd.DataFrame({'wave': '2005', 'id': d.id, 'nm': d.NAMA, 'nm_kec': d.nm_kec, 'kk': d.kk}))
# 2008: mfd_podes08
m8 = pd.DataFrame(iter(dbfread.DBF(f"{R}/PODES 2008/mfd_podes08.dbf", char_decode_errors='ignore')))
m8['id'] = m8.KNKEC.astype(str).str.zfill(7) + m8.DESA.astype(int).astype(str).str.zfill(3)
raw08 = set(pd.read_csv(f"{R}/PODES 2008/podes2008_iddesa_gab.csv", dtype=str).iddesa_gab)
m8 = m8[m8.id.isin(raw08)]
rows.append(pd.DataFrame({'wave': '2008', 'id': m8.id, 'nm': m8.NAMADESA, 'nm_kec': m8.KECAMATAN, 'kk': m8.id.str[:7]}))
for y in ['2011', '2014', '2018', '2021', '2024']:
    g = pd.read_csv(f"{R}/PODES {y}/podes{y}_iddesa_gab.csv", dtype=str)
    rows.append(pd.DataFrame({'wave': y, 'id': g.iddesa_gab, 'nm': g.nm_desa, 'nm_kec': g.nm_kec, 'kk': g.iddesa_gab.str[:7]}))
# 2011: 648 nagari Sumatera Barat dicacah dengan kuesioner nagari terpisah, tidak ada di iddesa_gab
ng = pd.DataFrame(iter(dbfread.DBF(f"{R}/PODES 2011/PODES 2011 Nagari/mfd_podes_nagari2011.dbf", char_decode_errors='ignore'))).astype(str)
ng['id'] = ng.KODE_PROV.str.zfill(2) + ng.KODE_KAB.str.zfill(2) + ng.KODE_KEC.str.zfill(3) + ng.KODE_DESA.str.zfill(3)
g11 = set(pd.read_csv(f"{R}/PODES 2011/podes2011_iddesa_gab.csv", dtype=str).iddesa_gab)
ng = ng[~ng.id.isin(g11)]
print('nagari 2011 ditambahkan:', len(ng))
rows.append(pd.DataFrame({'wave': '2011', 'id': ng.id, 'nm': ng.NAMA_DESA, 'nm_kec': ng.NAMA_KEC, 'kk': ng.id.str[:7]}))
N = pd.concat(rows, ignore_index=True)
N['n'] = N.nm.map(nrm); N['nk'] = N.nm_kec.map(nrm)
N.to_parquet(f"{OUT}/names_raw.parquet")
print(N.groupby('wave').agg(n=('id', 'size'), uniq=('id', 'nunique'), noname=('n', lambda s: (s == '').sum())))
for y, f in [('2008', raw08)]:
    print('raw08 tanpa nama MFD08:', len(f - set(m8.id)))

# nama vintage P (induk crosswalk lama) dari rantai Cassidy
L = pd.read_stata(LEG, columns=['id2005', 'nm2005', 'id_se06', 'nm_se06', 'kodekec'], convert_categoricals=False)
cw = pd.read_csv(f"{P1}/chain_crosswalk_to_2005.csv", dtype=str)
par = pd.Series(sorted(set(cw[cw.year_podes == '2005'].id_parent_2005)), name='id')
def pick(idc, nmc):
    t = L[[idc, nmc]].dropna(); t = t[t[nmc].astype(str).str.strip() != '']
    t['id'] = t[idc].astype('int64').astype(str).str.zfill(10)
    return t.drop_duplicates('id').set_index('id')[nmc]
a, b = pick('id2005', 'nm2005'), pick('id_se06', 'nm_se06')
P = pd.DataFrame({'id': par})
P['nm'] = P.id.map(a).fillna(P.id.map(b))
P['n'] = P.nm.fillna('').map(nrm)
P.to_parquet(f"{OUT}/names_P.parquet")
print('P:', len(P), ' bernama:', (P.n != '').sum())
