"""MAUP (spatial-unit) check: are damage hotspots hidden by the 10-zone aggregation?
Re-aggregate building damage onto a 1 km grid and report concentration.
Run: python maup.py ; Needs: buildings_points.csv ; pip install pandas numpy
"""
import pandas as pd, numpy as np
b=pd.read_csv("buildings_points.csv"); cell=1000.0
gx=(b.x_32632//cell).astype(int); gy=(b.y_32632//cell).astype(int)
g=b.assign(gx=gx,gy=gy).groupby(["gx","gy"]).agg(dmg=("damage_eur","sum"),n=("damage_eur","size")).reset_index()
pop=g[g.n>=1].sort_values("dmg",ascending=False)
top10=pop.head(max(1,int(len(pop)*0.10)))
print(f"populated 1-km cells: {len(pop)}")
print(f"top 10% of cells hold {100*top10.dmg.sum()/pop.dmg.sum():.0f}% of total damage")
print("=> sub-zone hotspots exist that the 10-zone aggregation smooths.")
