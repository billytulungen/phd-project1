"""11_trace2005_graph.py (2026-09-30)
Penelusuran desa survei PODES 2005 (68.637 kode) ke semua gelombang 2008-2024.
Graf: simpul (gelombang, id mentah) + ('P', induk crosswalk lama). Sisi, berurutan:
 E1 crosswalk lama 2. paper 1 (chain_crosswalk_to_2005.csv): (t, wave_id)-(P, induk)
 E2 induk P ke kode survei 2005: kode sama DAN nama cocok (>=0,80); jika P tak ada di
    survei 2005: nama cocok unik di kecamatan (7 digit) yang sama, lalu di kabupaten yang sama
 E3 sisa: desa 2005 yang belum hadir di gelombang t dicocokkan ke desa mentah t yang belum
    terpakai, nama cocok unik di kecamatan yang sama (kode atau nama kecamatan), lalu kabupaten.
Komponen terhubung = satuan (desa yang menyatu digabung). Output ke 3. temp/trace2005/.
"""
import pandas as pd, numpy as np, difflib, sys
from collections import defaultdict
T = "/Users/billytulungen/PhD Project/2. paper 1/3. temp/trace2005"
P1 = "/Users/billytulungen/PhD Project/2. paper 1/3. temp"
W = ['2005', '2008', '2011', '2014', '2018', '2021', '2024']
N = pd.read_parquet(f"{T}/names_raw.parquet"); P = pd.read_parquet(f"{T}/names_P.parquet")
cw = pd.read_csv(f"{P1}/chain_crosswalk_to_2005.csv", dtype=str)
nm = {(r.wave, r.id): r.n for r in N.itertuples()}
nk = {(r.wave, r.id): r.nk for r in N.itertuples()}
nmP = dict(zip(P.id, P.n))
rawset = {w: set(N[N.wave == w].id) for w in W}
def sim(a, b):
    if not a or not b: return 0.0
    return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()

par = {}
def find(x):
    while par.setdefault(x, x) != x:
        par[x] = par[par[x]]; x = par[x]
    return x
def union(a, b): par[find(a)] = find(b)
edges = defaultdict(int)
def add(a, b, tag): union(a, b); edges[tag] += 1

for w in W: [find((w, i)) for i in rawset[w]]
# E0 (2026-09-30, iterasi): simpul yang oleh crosswalk lama ditempel ke desa 2005 bernama lain padahal namanya
# persis = satu desa 2005 lain di kab & nama kec sama (kode dinomori ulang). Sisi E1-nya dibuang, simpul
# langsung disambung ke desa 2005 yang benar. Daftar dari 18_konflik_nama.py (kumulatif).
import os
KF = f"{T}/override_nama.csv"
bl = set()
if os.path.exists(KF):
    ov = pd.read_csv(KF, dtype=str)
    for r in ov.itertuples():
        bl.add((r.wave, r.id)); add((r.wave, r.id), ('2005', r.id2005_benar), 'E0_nama_' + r.wave)
    print('override nama:', len(ov))
# E1
for r in cw[cw.year_podes != '2005'].itertuples():
    if (r.year_podes, r.wave_id) in bl: edges['E1_blacklist'] += 1; continue
    if r.wave_id in rawset[r.year_podes]: add((r.year_podes, r.wave_id), ('P', r.id_parent_2005), 'E1_cw_' + r.year_podes)
    else: edges['E1_skip_notraw_' + r.year_podes] += 1
# E2
r05 = N[N.wave == '2005'].set_index('id')
used05 = set()
Pl = P.id.tolist()
pend = []
for p in Pl:
    if p in rawset['2005']:
        s = sim(nmP.get(p, ''), nm[('2005', p)])
        if s >= 0.8 or nmP.get(p, '') == '':
            add(('P', p), ('2005', p), 'E2_code_name'); used05.add(p)
        else: pend.append(p)
    else: pend.append(p)
free05 = r05[~r05.index.isin(used05)]
byk7 = free05.groupby('kk'); byk4 = free05.groupby(free05.kk.str[:4])
for p in pend:
    n = nmP.get(p, '')
    if not n: edges['E2_P_noname'] += 1; continue
    done = False
    for grp, key, tag in [(byk7, p[:7], 'E2_name_kec'), (byk4, p[:4], 'E2_name_kab')]:
        if key not in grp.groups: continue
        c = grp.get_group(key); c = c[~c.index.isin(used05)]
        ex = c[c.n == n]
        if len(ex) == 1:
            add(('P', p), ('2005', ex.index[0]), tag); used05.add(ex.index[0]); done = True; break
    if not done: edges['E2_unmatched'] += 1
print(dict(edges)); sys.stdout.flush()

def comp_presence():
    comp = defaultdict(set)
    for w in W:
        for i in rawset[w]: comp[find((w, i))].add(w)
    return comp
# E3 per wave
for rnd in range(2):
    comp = comp_presence()
    for w in W[1:]:
        # desa mentah t yang belum di komponen mana pun yang memuat desa 2005
        has05 = {k for k, v in comp.items() if '2005' in v}
        free_t = N[(N.wave == w) & ~N.id.map(lambda i: find((w, i)) in has05)]
        miss05 = [i for i in rawset['2005'] if w not in comp[find(('2005', i))]]
        fk7 = free_t.groupby('kk'); fk4 = free_t.groupby(free_t.kk.str[:4]); fnk = free_t.groupby(free_t.kk.str[:4] + '|' + free_t.nk)
        usedt = set(); cnt = defaultdict(int)
        for i in miss05:
            n = nm[('2005', i)]; k = nk[('2005', i)]
            if not n: cnt['noname'] += 1; continue
            hit = None
            for grp, key, tag in [(fk7, i[:7], 'kec'), (fnk, i[:4] + '|' + k, 'kecnm'), (fk4, i[:4], 'kab')]:
                if key not in grp.groups: continue
                c = grp.get_group(key); c = c[~c.id.isin(usedt)]
                ex = c[c.n == n]
                if len(ex) == 1: hit = (ex.id.iloc[0], tag); break
                if tag != 'kab' and len(ex) == 0 and len(c) > 0:
                    s = c.n.map(lambda x: sim(x, n)); b = s.max()
                    if b >= 0.9 and (s >= b - 0.05).sum() == 1: hit = (c.id[s.idxmax()], tag + '_fuzzy'); break
            if hit:
                add(('2005', i), (w, hit[0]), f'E3_{hit[1]}_{w}'); usedt.add(hit[0]); cnt[hit[1]] += 1
            else: cnt['none'] += 1
        print('ronde', rnd, w, 'hilang', len(miss05), dict(cnt)); sys.stdout.flush()

comp = comp_presence()
rows = []
for i in rawset['2005']:
    c = find(('2005', i)); rows.append((i, str(c), *[w in comp[c] for w in W]))
res = pd.DataFrame(rows, columns=['id2005', 'unit', *['h' + w for w in W]])
res['semua'] = res[['h' + w for w in W]].all(axis=1)
res['unit_n05'] = res.groupby('unit').id2005.transform('size')
res.to_parquet(f"{T}/trace2005_result.parquet")
# peta mentah -> satuan
mp = [(w, i, str(find((w, i)))) for w in W for i in rawset[w]]
pd.DataFrame(mp, columns=['wave', 'id', 'unit']).to_parquet(f"{T}/raw_to_unit.parquet")
print('\nDesa survei 2005:', len(res), ' tertelusur 7 gelombang:', res.semua.sum(), f"({100*res.semua.mean():.2f}%)")
print('hadir per gelombang:', {w: round(100 * res['h' + w].mean(), 2) for w in W})
print('satuan:', res.unit.nunique(), ' ukuran (desa 2005 per satuan):', res.drop_duplicates('unit').unit_n05.value_counts().sort_index().to_dict())
