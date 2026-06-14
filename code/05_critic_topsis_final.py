"""
Authoritative CRITIC-TOPSIS for the final 5-criterion CRISP index (single source of truth).
Method: min-max (benefit/cost) normalization -> CRITIC objective weights
        (Diakoulaki 1995: w_j ~ std_j * sum_k(1-r_jk)) -> TOPSIS closeness.
Directions: socio-digital capacity = COST (more capacity -> lower priority);
            housing vacancy, degraded land, flood exposure, building damage = BENEFIT
            (more -> higher intervention priority).
Run: python 05_critic_topsis_final.py   (reads ../data/final_indicator_set_REFERENCE.csv,
     writes ../results/FINAL_ranking.csv and ../results/FINAL_weights.json)
"""
import pandas as pd, numpy as np, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
COLS=["SocioDigital_SDG4_9","HousingVacancy_SDG11","DegradedLand_SDG15","FloodExposure_SDG11_5","BuildingDamage"]
LAB =["Socio-digital capacity","Housing vacancy","Degraded land","Flood exposure","Building damage"]
DIR =np.array([-1,1,1,1,1])   # -1 cost, +1 benefit

def norm(M,dirs):
    n=np.zeros_like(M,float)
    for j in range(M.shape[1]):
        c=M[:,j]; mn,mx=c.min(),c.max()
        nn=np.full_like(c,0.5) if mx==mn else (c-mn)/(mx-mn)
        n[:,j]=nn if dirs[j]==1 else 1-nn
    return n
def critic(n):
    std=n.std(0,ddof=1); corr=np.nan_to_num(pd.DataFrame(n).corr().values,nan=0.0)
    C=std*np.sum(1-corr,axis=0); return C/C.sum()
def topsis(M,dirs,w=None):
    n=norm(M,dirs); w=critic(n) if w is None else w
    V=n*w; cl=np.sqrt(((V-V.min(0))**2).sum(1))/(np.sqrt(((V-V.max(0))**2).sum(1))+np.sqrt(((V-V.min(0))**2).sum(1)))
    return cl,w
def ranks(s): return pd.Series(s).rank(ascending=False).astype(int).values

def run(df):
    M=df[COLS].values.astype(float); zones=df["Zone"].tolist()
    cl,w=topsis(M,DIR)                                   # integrated CRISP
    sdg_cl,_=topsis(M[:,:4],DIR[:4])                     # SDG-only (4 indicators)
    dmg_rank=ranks(M[:,4])                               # damage-only (higher damage = rank1)
    out=pd.DataFrame({"Zone":zones,"CRISP_score":np.round(cl,4),"CRISP_rank":ranks(cl),
                      "sdg_only_rank":ranks(sdg_cl),"damage_only_rank":dmg_rank})
    out["shift_dmg_to_integrated"]=out["damage_only_rank"]-out["CRISP_rank"]
    out=out.sort_values("CRISP_rank").reset_index(drop=True)
    weights={l:round(float(wi),3) for l,wi in zip(LAB,w)}
    return out,weights

if __name__=="__main__":
    df=pd.read_csv(HERE.parent / "data" / "final_indicator_set_REFERENCE.csv")
    out,weights=run(df)
    (HERE.parent / "results").mkdir(exist_ok=True)
    out.to_csv(HERE.parent / "results" / "FINAL_ranking.csv",index=False)
    json.dump(weights,open(HERE.parent / "results" / "FINAL_weights.json","w"),indent=2)
    print("CRITIC weights:",json.dumps(weights,indent=2))
    print(out.to_string(index=False))
