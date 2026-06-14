"""Validation of EGMS velocities against the official ARPAE isokinetic product.
Run:  python validate.py
Needs: buildings_points.csv, ARPAE_isokinetics_2016_2021.geojson  (in this folder)
       pip install geopandas pandas numpy scipy matplotlib shapely
"""
import geopandas as gpd, pandas as pd, numpy as np
from shapely.geometry import Point
from scipy.stats import pearsonr
df=pd.read_csv("buildings_points.csv")
b=gpd.GeoDataFrame(df, geometry=[Point(x,y) for x,y in zip(df.x_25832,df.y_25832)], crs=25832)
a=gpd.read_file("ARPAE_isokinetics_2016_2021.geojson")
if a.crs is None: a=a.set_crs(25832)
a=a.to_crs(25832)
def mid(s):
    p=str(s).split(" - "); return (float(p[0].replace(",","."))+float(p[1].replace(",",".")))/2
a["vel_mid"]=a["MM_A"].apply(mid)
j=gpd.sjoin(b[["VEL_mm_yr","geometry"]],a[["vel_mid","geometry"]],how="left",predicate="within")
j=j[~j.index.duplicated(keep="first")]
miss=j.vel_mid.isna()
if miss.any():
    nn=gpd.sjoin_nearest(b.loc[miss.values,["geometry"]],a[["vel_mid","geometry"]],how="left")
    nn=nn[~nn.index.duplicated(keep="first")]; j.loc[miss.values,"vel_mid"]=nn.vel_mid.values
e=j.VEL_mm_yr.values; arp=j.vel_mid.values
r,_=pearsonr(e,arp)
print(f"n={len(e)}  bias(EGMS-ARPAE)={ (e-arp).mean():+.2f}  RMSE={np.sqrt(((e-arp)**2).mean()):.2f}  r={r:.2f}")
print(f"within 1 class (<=2.5): {100*(abs(e-arp)<=2.5).mean():.1f}%   both subsiding: {100*((e<0)&(arp<0)).mean():.1f}%")
