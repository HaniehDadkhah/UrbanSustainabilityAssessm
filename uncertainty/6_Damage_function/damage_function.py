"""Damage-function sensitivity: does the zone ranking depend on the loss shape?
Compare linear, convex (V^2) and logistic vulnerability->loss. Run: python damage_function.py
Needs: buildings_points.csv ; pip install pandas numpy scipy
"""
import pandas as pd, numpy as np
from scipy.stats import spearmanr
b=pd.read_csv("buildings_points.csv"); V=b.vulnerability.values
value=np.where(V>0, b.damage_eur.values/np.where(V==0,1,V), 0.0)  # market value implied by linear model
def total(transform):
    d=transform(V)*value; return b.assign(d=d).groupby("zone").d.sum()
lin=total(lambda v:v); conv=total(lambda v:v**2); logi=total(lambda v:1/(1+np.exp(-8*(v-0.5))))
print(f"Total exposure  linear={lin.sum()/1e6:.2f}M  convex={conv.sum()/1e6:.2f}M  logistic={logi.sum()/1e6:.2f}M")
rk=lambda s:s.rank(ascending=False)
print("Spearman(zone ranking) linear vs convex  :",round(spearmanr(rk(lin),rk(conv)).correlation,3))
print("Spearman(zone ranking) linear vs logistic:",round(spearmanr(rk(lin),rk(logi)).correlation,3))
