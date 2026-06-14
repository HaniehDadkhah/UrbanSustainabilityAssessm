# Classification sensitivity

**What this checks (in plain words):** Asks: does putting buildings into impact classes differently (Jenks vs quantile vs equal-interval) change the picture? Reports class membership under each.

**Data in this folder:**
- `buildings_points.csv`

**Code:** `classification_sensitivity.py`

**How to run:**
```
pip install pandas numpy scipy matplotlib geopandas
python classification_sensitivity.py
```

**What you should get:** membership shifts between schemes; Jenks retained and the dependence reported
