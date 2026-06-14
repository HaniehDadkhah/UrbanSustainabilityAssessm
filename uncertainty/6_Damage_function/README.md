# Damage-function sensitivity

**What this checks (in plain words):** Asks: does the ranking depend on assuming damage grows linearly with vulnerability? Tries convex and logistic shapes too.

**Data in this folder:**
- `buildings_points.csv`

**Code:** `damage_function.py`

**How to run:**
```
pip install pandas numpy scipy matplotlib geopandas
python damage_function.py
```

**What you should get:** absolute exposure changes but zone ranking barely moves (Spearman ~0.94)
