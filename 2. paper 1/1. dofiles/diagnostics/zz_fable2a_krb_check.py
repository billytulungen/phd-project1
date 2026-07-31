"""
zz_fable2a_krb_check.py  (READ-ONLY diagnostic, fable2a audit)
Verify KRB in_sample construction:
 1. kelas_num -> KELAS label mapping in the source GPKG (is 3=Medium, 4=High?)
 2. krb_flag_native_b2005.csv: counts, in_sample distribution, krb_area_frac distribution
 3. Sensitivity: how many villages have LOW total KRB coverage (krb_area_frac<0.5)
    yet are classified in_sample==1 by the dominant-class rule?
"""
import geopandas as gpd
import pandas as pd

KRB = ("/Users/billytulungen/PhD Project/0. dataset/gis/gempa bumi/kawasan rawan gempa/"
       "vector/00. INDONESIA_kelas.gpkg")
CSV = "/Users/billytulungen/PhD Project/2. paper 1/4. cleandata/krb_flag_native_b2005.csv"

krb = gpd.read_file(KRB, ignore_geometry=True)
print("KRB attribute rows:", len(krb))
print(krb.groupby(["kelas_num", "KELAS"]).size().to_string())

df = pd.read_csv(CSV, dtype={"id_parent_2005": str})
print(f"\nkrb_flag_native_b2005.csv rows: {len(df):,}")
print("in_sample counts:\n", df["in_sample"].value_counts(dropna=False).to_string())
print("krb_kelas_num x in_sample:\n",
      df.groupby(["krb_kelas_num", "in_sample"], dropna=False).size().to_string())
print("\nkrb_area_frac (total KRB cover fraction) among in_sample==1:")
s = df.loc[df["in_sample"] == 1, "krb_area_frac"]
print(s.describe().to_string())
print(f"in_sample==1 with krb_area_frac < 0.5: {(s < 0.5).sum():,} ({(s < 0.5).mean():.1%})")
print(f"in_sample==1 with krb_area_frac < 0.99: {(s < 0.99).sum():,} ({(s < 0.99).mean():.1%})")
print(f"\nno_krb_cover==1: {(df['no_krb_cover']==1).sum():,}")
