"""
zz_fable2a_timing_check.py  (READ-ONLY diagnostic, fable2a audit)
Quantify the calendar-year vs enumeration-window timing mismatch of the PRIMARY
lag treatment L1 (12b_merge_mmi_p2005.do: L1 = annual max MMI at calendar year
field_year-1) using true event dates in mmi_event_native_b2005.csv.

Definitions per village-wave (waves 2002 Aug-enumerated, else May-1):
  D6_L1cal : any event mmi_mean_event>=6 in calendar year (t-1)      [what 12b produces]
  D6_w0    : any event >=6 in (enum[t] - 12m, enum[t]]               [12-month pre-enumeration
             window, the documented intent in CLAUDE.md/quickref]
  D6_w1    : any event >=6 in (enum[t] - 24m, enum[t] - 12m]         [fully-pre-outcome lag]
Also: interval exposure D_int_cal (12b Step 6 rule: calendar years strictly between
waves: > prev_wave_year and <= t-1) vs D_int_true (events in (enum[t-1], enum[t]]).
"""
import pandas as pd
import numpy as np

ROOT = "/Users/billytulungen/PhD Project/2. paper 1"
ev = pd.read_csv(f"{ROOT}/3. temp/mmi_event_native_b2005.csv", dtype={"id_parent_2005": str})
ev["event_date"] = pd.to_datetime(ev["event_date"], errors="coerce")
ev = ev.dropna(subset=["event_date", "mmi_mean_event"])
strong = ev[ev["mmi_mean_event"] >= 6].copy()
print(f"strong (>=6) village-event rows: {len(strong):,}  events: {strong.event_id.nunique()}")

WAVES = [2002, 2005, 2008, 2011, 2014, 2018, 2021, 2024]
def enum_date(t):
    return pd.Timestamp(f"{t}-08-01") if t == 2002 else pd.Timestamp(f"{t}-05-01")

rows = []
for i, t in enumerate(WAVES):
    e = enum_date(t)
    cal_lo, cal_hi = pd.Timestamp(f"{t-1}-01-01"), pd.Timestamp(f"{t-1}-12-31")
    s = strong
    v_L1  = set(s.loc[(s.event_date >= cal_lo) & (s.event_date <= cal_hi), "id_parent_2005"])
    v_w0  = set(s.loc[(s.event_date > e - pd.DateOffset(months=12)) & (s.event_date <= e), "id_parent_2005"])
    v_w1  = set(s.loc[(s.event_date > e - pd.DateOffset(months=24)) &
                      (s.event_date <= e - pd.DateOffset(months=12)), "id_parent_2005"])
    both0 = len(v_L1 & v_w0); only_L1_0 = len(v_L1 - v_w0); only_w0 = len(v_w0 - v_L1)
    both1 = len(v_L1 & v_w1); only_L1_1 = len(v_L1 - v_w1); only_w1 = len(v_w1 - v_L1)
    rows.append([t, len(v_L1), len(v_w0), len(v_w1), only_L1_0, only_w0, only_L1_1, only_w1])

df = pd.DataFrame(rows, columns=["wave", "N_L1cal", "N_w0", "N_w1",
                                 "L1_not_w0", "w0_not_L1", "L1_not_w1", "w1_not_L1"])
print("\nVillage counts with D6=1 under each timing rule (village-level, per wave):")
print(df.to_string(index=False))
tot = df[["N_L1cal","N_w0","N_w1","L1_not_w0","w0_not_L1","L1_not_w1","w1_not_L1"]].sum()
print("\nTOTAL village-waves treated:")
print(tot.to_string())
print(f"\nL1cal vs w0 (12m pre-enumeration): disagreement = "
      f"{(tot['L1_not_w0']+tot['w0_not_L1']):,} village-waves "
      f"({(tot['L1_not_w0']+tot['w0_not_L1'])/max(tot['N_w0'],1):.1%} of w0-treated)")
print(f"L1cal vs w1 (fully-pre-outcome): disagreement = "
      f"{(tot['L1_not_w1']+tot['w1_not_L1']):,} ({(tot['L1_not_w1']+tot['w1_not_L1'])/max(tot['N_w1'],1):.1%} of w1-treated)")

# month distribution of strong exposure rows: how much mass sits in Jan-Apr?
strong["month"] = strong.event_date.dt.month
md = strong.groupby("month").size()
print("\nMonth distribution of strong village-event rows (all years):")
print(md.to_string())
print(f"Jan-Apr share: {md.reindex(range(1,5)).sum()/md.sum():.1%}")

# Interval exposure: 12b Step 6 rule vs true enumeration interval
print("\n=== D_exposure_interval: calendar rule vs true enumeration interval ===")
rows2 = []
for i in range(1, len(WAVES)):
    t, tp = WAVES[i], WAVES[i-1]
    e_t, e_p = enum_date(t), enum_date(tp)
    s = strong
    yr = s.event_date.dt.year
    v_cal  = set(s.loc[(yr > tp) & (yr <= t - 1), "id_parent_2005"])
    v_true = set(s.loc[(s.event_date > e_p) & (s.event_date <= e_t), "id_parent_2005"])
    rows2.append([f"{tp}->{t}", len(v_cal), len(v_true),
                  len(v_cal - v_true), len(v_true - v_cal)])
df2 = pd.DataFrame(rows2, columns=["interval", "N_cal", "N_true", "cal_not_true", "true_not_cal"])
print(df2.to_string(index=False))
t2 = df2[["N_cal","N_true","cal_not_true","true_not_cal"]].sum()
print(f"\nTOTAL: cal={t2['N_cal']:,} true={t2['N_true']:,}  "
      f"missed by calendar rule={t2['true_not_cal']:,} ({t2['true_not_cal']/max(t2['N_true'],1):.1%} of true)  "
      f"spurious under calendar rule={t2['cal_not_true']:,}")

# which specific events drive the w0/L1 mismatch (top misplaced events)
print("\nTop MMI>=6 events landing in Jan-Apr of a wave year (missed by L1cal for that wave):")
s = strong.copy()
s["yr"] = s.event_date.dt.year
s["mo"] = s.event_date.dt.month
mism = s[(s.yr.isin(WAVES)) & (s.mo <= 4)]
top = (mism.groupby(["event_id", "event_date"]).size().sort_values(ascending=False).head(10))
print(top.to_string())
