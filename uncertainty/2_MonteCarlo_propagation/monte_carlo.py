"""Monte-Carlo error propagation: how the validated velocity error (sigma=1.12 mm/yr)
moves the final CRISP ranking. Run: python monte_carlo.py
Needs: buildings_points.csv, zone_indicators.csv ; pip install pandas numpy scipy matplotlib
"""
import pandas as pd, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr
rng=np.random.default_rng(7); SIGMA=1.12; N=2000
b=pd.read_csv("buildings_points.csv"); ind=pd.read_csv("zone_indicators1.csv")
zones=list(ind.Zone); zi={n:k for k,n in enumerate(zones)}
zidx=b.zone.map(zi).values.astype(int)
VEL=b.VEL_mm_yr.values; Rcl=b.R_class.values.astype(int); vuln=b.vulnerability.values; dam=b.damage_eur.values
# vulnerability lookup [impact,R] learned from data
VM=np.zeros((5,5))
for i in range(5):
    for r in range(5):
        m=(b.impact_class.values==i)&(Rcl==r)
        if m.sum(): VM[i,r]=np.median(vuln[m])
value=np.where(vuln>0, np.divide(dam,vuln,out=np.zeros_like(dam),where=vuln>0), np.nan)
for r in range(5):
    med=np.nanmedian(value[(Rcl==r)&np.isfinite(value)]); value[(Rcl==r)&~np.isfinite(value)]=med
value=np.nan_to_num(value,nan=np.nanmedian(value[np.isfinite(value)]))
EDGES=np.array([-7.462,-4.849,-2.994,-1.612]); impact=lambda v:4-np.digitize(v,EDGES)
SDG=ind[["SocioDigital_SDG4_9","HousingVacancy_SDG11","DegradedLand_SDG15","FloodExposure_SDG11_5"]].values
DIR=np.array([0,1,1,1,1])   # socio-digital capacity = resilience (cost); others = priority (benefit)
def critic_topsis(M):
    n=np.zeros_like(M)
    for j in range(M.shape[1]):
        c=M[:,j]; rg=c.max()-c.min()
        n[:,j]=0 if rg==0 else ((c-c.min())/rg if DIR[j]==1 else (c.max()-c)/rg)
    sd=n.std(0,ddof=1); C=np.nan_to_num(np.corrcoef(n,rowvar=False),nan=0); w=sd*np.sum(1-C,1); w/=w.sum()
    v=n*w; cl=np.sqrt(((v-v.min(0))**2).sum(1))/(np.sqrt(((v-v.max(0))**2).sum(1))+np.sqrt(((v-v.min(0))**2).sum(1)))
    return cl
rank=lambda s:(np.argsort(np.argsort(-s))+1)
zd0=np.bincount(zidx,VM[impact(VEL),Rcl]*value,minlength=len(zones)); cl0=critic_topsis(np.column_stack([SDG,zd0])); r0=rank(cl0)
SC=np.zeros((N,len(zones))); sp=np.zeros(N)
for k in range(N):
    Vk=VEL+rng.normal(0,SIGMA,VEL.shape)
    zdk=np.bincount(zidx,VM[impact(Vk),Rcl]*value,minlength=len(zones))
    SC[k]=critic_topsis(np.column_stack([SDG,zdk])); sp[k]=spearmanr(SC[k],cl0).correlation
R=np.array([rank(SC[k]) for k in range(N)])
top=zones[int(np.argmin(r0))]
print(f"N={N}, sigma={SIGMA} mm/yr")
print(f"Spearman vs baseline: mean {sp.mean():.3f}, min {sp.min():.3f}")
print(f"P(top zone '{top}' stays rank 1): {100*(R[:,np.argmin(r0)]==1).mean():.1f}%")
order=np.argsort(r0)
fig,ax=plt.subplots(figsize=(8.5,5))
ax.boxplot([SC[:,i] for i in order],whis=(2.5,97.5),showfliers=False)
ax.set_xticklabels([zones[i] for i in order],rotation=40,ha="right"); ax.set_ylabel("CRISP score")
ax.set_title(f"CRISP score stability under velocity uncertainty (sigma={SIGMA} mm/yr, N={N})")
plt.tight_layout(); plt.savefig("monte_carlo_result.png",dpi=160); print("saved monte_carlo_result.png")
