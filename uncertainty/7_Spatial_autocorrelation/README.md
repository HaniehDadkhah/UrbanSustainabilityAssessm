# Spatial autocorrelation (Moran's I)

**What this checks (in plain words):** Asks: is the spatial pattern REAL (clustered) or just random noise? Computes Moran's I.

**Data in this folder:**
- `buildings_points.csv`

**Code:** `morans_i.py`

**How to run:**
```
pip install pandas numpy scipy matplotlib geopandas
python morans_i.py
```

**What you should get:** strong, significant clustering: VEL 0.80, vulnerability 0.66, damage 0.69 (p=0.001)
