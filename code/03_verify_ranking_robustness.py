"""
03_verify_ranking_robustness.py
============================================================================
Re-computes EVERY CRITIC-TOPSIS / correlation / robustness number reported in
the manuscript, so you can check them against the paper. Reads the zone-level
decision matrix (final_indicator_set.csv).

Run:
    python 03_verify_ranking_robustness.py final_indicator_set.csv
Requires: pandas, numpy, scipy

The expected paper values are written next to each block — your printout
should match them.
============================================================================
"""
import sys, pandas as pd, numpy as np
from scipy.stats import spearmanr

CSV = sys.argv[1] if len(sys.argv) > 1 else "final_indicator_set.csv"
COLS = ["SocioDigital_SDG4_9", "HousingVacancy_SDG11", "DegradedLand_SDG15",
        "FloodExposure_SDG11_5", "BuildingDamage"]
LAB  = ["Socio-digital", "Vacancy", "Degraded", "Flood", "Damage"]
DIR  = np.array([-1, 1, 1, 1, 1])   # socio-digital = cost (-1); the four others = benefit (+1)

# ---- methods (identical to critic_topsis_final.py) ----
def norm(M, dirs):
    n = np.zeros_like(M, float)
    for j in range(M.shape[1]):
        c = M[:, j]; mn, mx = c.min(), c.max()
        nn = np.full_like(c, 0.5) if mx == mn else (c - mn) / (mx - mn)
        n[:, j] = nn if dirs[j] == 1 else 1 - nn      # direction-aware min-max
    return n
def critic(n):
    std = n.std(0, ddof=1); corr = np.nan_to_num(pd.DataFrame(n).corr().values, nan=0.0)
    C = std * np.sum(1 - corr, axis=0); return C / C.sum()
def topsis(n, w):
    V = n * w; dp = np.sqrt(((V - V.max(0))**2).sum(1)); dm = np.sqrt(((V - V.min(0))**2).sum(1))
    return dm / (dp + dm)
def saw(n, w):    return (n * w).sum(1)
def waspas(n, w, lam=0.5):
    ne = np.clip(n, 1e-6, None); return lam*(n*w).sum(1) + (1-lam)*np.prod(ne**w, axis=1)
def vikor(n, w, v=0.5):
    fs = n.max(0); fm = n.min(0); rng = np.where(fs-fm == 0, 1, fs-fm)
    S = (w*(fs-n)/rng).sum(1); R = (w*(fs-n)/rng).max(1)
    z = lambda x: (x-x.min())/((x.max()-x.min()) or 1)
    return -(v*z(S) + (1-v)*z(R))
def rk(s): return pd.Series(s).rank(ascending=False).astype(int).values

df = pd.read_csv(CSV); M = df[COLS].values.astype(float); zones = df["Zone"].tolist()
n = norm(M, DIR); w = critic(n); cl = topsis(n, w)

print("=== CRITIC weights  [expect: Degraded 0.28, Socio 0.23, Vacancy 0.17, Flood 0.17, Damage 0.15] ===")
for l, wi in zip(LAB, w): print(f"  {l:14s} {wi:.3f}")

sdg = topsis(norm(M[:, :4], DIR[:4]), critic(norm(M[:, :4], DIR[:4])))
out = pd.DataFrame({"Zone": zones, "CRISP": cl.round(3), "rank": rk(cl),
                    "damage_only": rk(M[:, 4]), "sdg_only": rk(sdg)})
out["shift"] = out["damage_only"] - out["rank"]
print("\n=== Ranking  [expect: Del Mare 1=0.566 ... Ravenna Sud 10=0.237; Ravenna Sud shift -8; Darsena 5->2] ===")
print(out.sort_values("rank").to_string(index=False))

C = df[COLS].corr()
print("\n=== Correlation  [expect: socio-degraded |r|=0.80 ; flood-damage r=0.04] ===")
print(f"  socio-degraded = {C.iloc[0,2]:+.2f}   flood-damage = {C.iloc[3,4]:+.2f}")

print("\n=== Convergent validity (Spearman vs TOPSIS)  [expect: SAW 0.90, equal-w 0.82, VIKOR 0.77, WASPAS 0.61] ===")
for name, s in [("SAW", saw(n, w)), ("TOPSIS equal-w", topsis(n, np.repeat(1/5, 5))),
                ("VIKOR", vikor(n, w)), ("WASPAS", waspas(n, w))]:
    print(f"  {name:16s} rho = {spearmanr(cl, s).correlation:+.2f}")

print("\n=== Leave-one-out  [expect: rho 0.85-1.00 (mean 0.97); top zone #1 in 10/10; bottom last in 9/10] ===")
tz, bz = zones[int(np.argmax(cl))], zones[int(np.argmin(cl))]; rhos = []; topk = botk = 0
for i in range(len(zones)):
    keep = [k for k in range(len(zones)) if k != i]
    Mk = M[keep]; nk = norm(Mk, DIR); sk = topsis(nk, critic(nk)); zk = [zones[k] for k in keep]
    rhos.append(spearmanr(cl[keep], sk).correlation)
    if zones[i] == tz or zk[int(np.argmax(sk))] == tz: topk += 1
    if zones[i] == bz or zk[int(np.argmin(sk))] == bz: botk += 1
rhos = np.array(rhos)
print(f"  rho  min={rhos.min():.2f}  mean={rhos.mean():.2f}  max={rhos.max():.2f}")
print(f"  top zone ({tz}) stays #1: {topk}/10   |   bottom zone ({bz}) stays last: {botk}/10")
