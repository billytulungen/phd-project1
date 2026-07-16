#!/usr/bin/env python3
"""
08_permutation.py — randomization / permutation inference (Fisher) for the
absorbing windowed first-exposure effect (nb2005). Randomly reassigns the cohort
timing g_wave ACROSS villages (keeps cohort sizes fixed, breaks treatment-outcome
link), recomputes the two-way-FE absorbing-TWFE coefficient, and builds the null
distribution. Strong falsification robust to few-cluster / spatial-correlation
concerns.

Balanced panel => two-way within transform is one-pass:
  x_tilde = x - mean_v - mean_t + mean_all ; beta = sum(Ytil*Ttil)/sum(Ttil^2).
Fully vectorised over the (n_villages x 7) matrix -> thousands of draws in seconds.
No controls (standard for RI; matches Bacon e(twfe) ~ -0.020 for conflict_any).
"""
import os
import numpy as np
import pandas as pd

BASE = os.environ.get("PROJECT_ROOT", "/Users/billytulungen/PhD Project/2. paper 1") + "/3. temp"
NPERM = 2000
RNG = np.random.default_rng(42)

df = pd.read_csv(f"{BASE}/perm_input_nb2005.csv")
waves = np.array([2, 3, 4, 5, 6, 7, 8])
piv_any = df.pivot(index="village_code", columns="wave_num", values="conflict_any").reindex(columns=waves)
piv_war = df.pivot(index="village_code", columns="wave_num", values="conflict_warga").reindex(columns=waves)
gv = (df.groupby("village_code")["g_wave"].first().reindex(piv_any.index).to_numpy())
Y_any = piv_any.to_numpy(dtype=float)
Y_war = piv_war.to_numpy(dtype=float)
nvil = Y_any.shape[0]
print(f"[load] villages={nvil:,}  waves={len(waves)}  (balanced {nvil*7:,} cells)")

def twoway_demean(M):
    return M - M.mean(axis=1, keepdims=True) - M.mean(axis=0, keepdims=True) + M.mean()

Yt_any = twoway_demean(Y_any)
Yt_war = twoway_demean(Y_war)

def beta(g, Yt):
    T = ((waves[None, :] >= g[:, None]) & (g[:, None] > 0)).astype(float)
    Tt = twoway_demean(T)
    denom = (Tt * Tt).sum()
    return (Yt * Tt).sum() / denom if denom > 0 else np.nan

b_any = beta(gv, Yt_any)
b_war = beta(gv, Yt_war)
print(f"[actual] beta conflict_any = {b_any:.5f}   conflict_warga = {b_war:.5f}")
print("         (sanity: any ~ Bacon e(twfe) -0.0203)")

perm_any = np.empty(NPERM)
perm_war = np.empty(NPERM)
for i in range(NPERM):
    gp = RNG.permutation(gv)
    perm_any[i] = beta(gp, Yt_any)
    perm_war[i] = beta(gp, Yt_war)

def report(name, b, perm):
    p_two = np.mean(np.abs(perm) >= abs(b))
    p_left = np.mean(perm <= b)           # one-sided (effect is negative)
    lo, hi = np.percentile(perm, [2.5, 97.5])
    print(f"\n=== {name} ===")
    print(f"  actual beta      = {b:.5f}")
    print(f"  placebo mean/sd  = {perm.mean():.5f} / {perm.std():.5f}")
    print(f"  placebo 95% band = [{lo:.5f}, {hi:.5f}]")
    print(f"  RI p (two-sided) = {p_two:.4f}   RI p (one-sided, <=) = {p_left:.4f}")
    print(f"  actual more extreme than {100*(1-p_two):.1f}% of placebos")

report("conflict_any", b_any, perm_any)
report("conflict_warga", b_war, perm_war)
print(f"\n[perms] {NPERM} draws, seed 42")
