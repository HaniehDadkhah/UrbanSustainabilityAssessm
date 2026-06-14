"""Weighting sensitivity: does the ranking change if we use equal weights instead of CRITIC?
Run: python weighting_sensitivity.py ; Needs: zone_indicators.csv ; pip install pandas numpy scipy
"""
import pandas as pd, numpy as np
from scipy.stats import spearmanr
ind=pd.read_csv("zone_indicators.csv"); zones=list(ind.Zone)
M=ind[["SocioDigital_SDG4_9","HousingVacancy_SDG11","DegradedLand_SDG15","FloodExposure_SDG11_5","BuildingDamage"]].values.astype(float)
DIR=np.array([0,1,1,1,1])
def norm(M):
    n=np.zeros_like(M)
    for j in range(M.shape[1]):
        c=M[:,j]; rg=c.max()-c.min(); n[:,j]=0 if rg==0 else ((c-c.min())/rg if DIR[j]==1 else (c.max()-c)/rg)
    return n
def topsis(n,w):
    v=n*w; cl=np.sqrt(((v-v.min(0))**2).sum(1))/(np.sqrt(((v-v.max(0))**2).sum(1))+np.sqrt(((v-v.min(0))**2).sum(1))); return cl
n=norm(M); sd=n.std(0,ddof=1); C=np.nan_to_num(np.corrcoef(n,rowvar=False),nan=0); wc=sd*np.sum(1-C,1); wc/=wc.sum()
we=np.repeat(1/5,5)
clc=topsis(n,wc); cle=topsis(n,we)
rk=lambda s:(np.argsort(np.argsort(-s))+1)
print("CRITIC weights:",dict(zip(["SocioDig","Vacancy","DegLand","Flood","Damage"],np.round(wc,3))))
out=pd.DataFrame({"zone":zones,"CRITIC_rank":rk(clc),"equal_rank":rk(cle)}).sort_values("CRITIC_rank")
print(out.to_string(index=False))
print("Spearman(CRITIC, equal-weights) =",round(spearmanr(clc,cle).correlation,3))
