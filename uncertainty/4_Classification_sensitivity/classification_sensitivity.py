"""Classification sensitivity: how many buildings land in each impact class under
Jenks / quantile / equal-interval schemes (on |VEL|). Run: python classification_sensitivity.py
Needs: buildings_points.csv ; pip install pandas numpy (mapclassify optional for Jenks)
"""
import pandas as pd, numpy as np
b=pd.read_csv("buildings_points.csv"); v=np.abs(b.VEL_mm_yr.values); K=5
def counts(labels): return [int((labels==i).sum()) for i in range(K)]
# quantile
qe=np.quantile(v,np.linspace(0,1,K+1)); ql=np.clip(np.digitize(v,qe[1:-1]),0,K-1)
# equal interval
ee=np.linspace(v.min(),v.max(),K+1); el=np.clip(np.digitize(v,ee[1:-1]),0,K-1)
print("Quantile      :",counts(ql))
print("Equal interval:",counts(el))
try:
    import mapclassify as mc
    jl=mc.NaturalBreaks(v,k=K).yb; print("Jenks (NB)    :",counts(np.asarray(jl)))
except Exception as e:
    print("Jenks         : (install mapclassify to compute; published counts: 6092,6669,3574,1372,319)")
