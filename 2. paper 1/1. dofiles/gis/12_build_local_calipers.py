#!/usr/bin/env python3
"""
12_build_local_calipers.py

KEBERATAN YANG DIJAWAB. Desain gempa-yang-sama menahan gempa dan gelombang, tetapi
TIDAK menahan geografi: desa di atas dan di bawah ambang MMI berbeda dalam jarak ke
rupture, topografi, dan akses pasar. Untuk lengan onset, luaran pra-perlakuan nol
menurut konstruksi, sehingga isi pengidentifikasinya mendekati lintas-seksi dan
asumsi geografis itu menjadi mengikat.

YANG DIHITUNG DI SINI. Dua besaran per desa-gempa, dipakai membangun pembanding yang
benar-benar lokal secara spasial:
  d_epi_km : jarak lingkaran besar dari sentroid desa ke episentrum gempa
  d_opp_km : jarak ke desa TERDEKAT berstatus perlakuan berlawanan dalam gempa yang
             sama. Caliper 30/20/10 km dibangun dari besaran ini, sehingga tiap desa
             terpapar yang dipertahankan punya pembanding di dekatnya secara fisik.
  cell25   : sel grid 25 km, untuk efek tetap gempa x grid x gelombang.

Keluaran: 3. temp/local_calipers_nb2005.csv
"""
import os, numpy as np, pandas as pd
from scipy.spatial import cKDTree

R = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1")

st = pd.read_csv(f"{R}/3. temp/local_control_stacks.csv", dtype={"id_parent_2003": str})
st["id_parent_2003"] = st["id_parent_2003"].str.zfill(10)

cen = pd.read_csv(f"{R}/3. temp/village_centroids_p2005.csv", dtype={"id_parent_2005": str})
cen["id_parent_2003"] = cen["id_parent_2005"].str.zfill(10)
cen = cen[["id_parent_2003", "lon", "lat"]].drop_duplicates("id_parent_2003")

eq = pd.read_csv(f"{R}/4. cleandata/mmi_event_raw.csv",
                 usecols=["event_id", "lat_eq", "lon_eq", "mag"]).drop_duplicates("event_id")

d = st.merge(cen, on="id_parent_2003", how="left").merge(eq, on="event_id", how="left")
miss = d["lat"].isna().sum()
print(f"[gabung] {len(d)} desa-gempa, sentroid hilang {miss} ({100*miss/len(d):.2f} persen)")
d = d.dropna(subset=["lat", "lon", "lat_eq", "lon_eq"]).copy()

def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0088
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp, dl = p2 - p1, np.radians(lon2 - lon1)
    a = np.sin(dp/2)**2 + np.cos(p1)*np.cos(p2)*np.sin(dl/2)**2
    return 2*r*np.arcsin(np.sqrt(a))

d["d_epi_km"] = haversine(d["lat"].values, d["lon"].values,
                          d["lat_eq"].values, d["lon_eq"].values)

# proyeksi lokal ke km, cukup akurat pada skala puluhan km di lintang Indonesia
lat0 = d["lat"].mean()
d["x_km"] = d["lon"] * 111.320 * np.cos(np.radians(lat0))
d["y_km"] = d["lat"] * 110.574

out = []
for ev, g in d.groupby("event_id", sort=False):
    t = g[g["treated"] == 1]
    c = g[g["treated"] == 0]
    g = g.copy()
    g["d_opp_km"] = np.inf
    if len(t) and len(c):
        tree_c = cKDTree(c[["x_km", "y_km"]].values)
        tree_t = cKDTree(t[["x_km", "y_km"]].values)
        dt, _ = tree_c.query(t[["x_km", "y_km"]].values, k=1)
        dc, _ = tree_t.query(c[["x_km", "y_km"]].values, k=1)
        g.loc[t.index, "d_opp_km"] = dt
        g.loc[c.index, "d_opp_km"] = dc
    out.append(g)
d = pd.concat(out, ignore_index=True)

d["cell25"] = (np.floor(d["x_km"]/25).astype("int64").astype(str) + "_" +
               np.floor(d["y_km"]/25).astype("int64").astype(str))

for k in (30, 20, 10):
    d[f"cal{k}"] = (d["d_opp_km"] <= k).astype(int)
    print(f"[caliper {k:>2} km] dipertahankan {d[f'cal{k}'].sum():6d} dari {len(d)} "
          f"({100*d[f'cal{k}'].mean():.1f} persen); "
          f"terpapar {int(d.loc[d.treated==1, f'cal{k}'].sum())}")

print(f"[jarak episentrum] p50 {d.d_epi_km.median():.0f} km, "
      f"terpapar p50 {d.loc[d.treated==1,'d_epi_km'].median():.0f} km, "
      f"kontrol p50 {d.loc[d.treated==0,'d_epi_km'].median():.0f} km")

# bearing dari episentrum ke desa, untuk sektor arah rambat
dlon = np.radians(d["lon"].values - d["lon_eq"].values)
p1, p2 = np.radians(d["lat_eq"].values), np.radians(d["lat"].values)
y = np.sin(dlon) * np.cos(p2)
x = np.cos(p1)*np.sin(p2) - np.sin(p1)*np.cos(p2)*np.cos(dlon)
d["bearing"] = (np.degrees(np.arctan2(y, x)) + 360) % 360
d["sector45"] = (d["bearing"] // 45).astype(int)
d["dbin10"] = (d["d_epi_km"] // 10).astype(int)
d["dbin20"] = (d["d_epi_km"] // 20).astype(int)
print(f"[bearing] sektor 45 derajat: {d.sector45.nunique()} nilai; "
      f"bin jarak 10 km: {d.dbin10.nunique()} nilai")

cols = ["event_id", "id_parent_2003", "treated", "d_epi_km", "d_opp_km",
        "cell25", "cal30", "cal20", "cal10", "mag",
        "lon", "lat", "bearing", "sector45", "dbin10", "dbin20"]
d[cols].to_csv(f"{R}/3. temp/local_calipers_nb2005.csv", index=False)
print(f"[tulis] 3. temp/local_calipers_nb2005.csv, {len(d)} baris")
