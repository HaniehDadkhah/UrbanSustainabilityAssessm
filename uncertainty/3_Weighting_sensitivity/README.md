# Weighting sensitivity

**What this checks (in plain words):** Asks: does the ranking depend on HOW we weight the criteria? Compares objective CRITIC weights with simple equal weights.

**Data in this folder:**
- `zone_indicators.csv`

**Code:** `weighting_sensitivity.py`

**How to run:**
```
pip install pandas numpy scipy matplotlib geopandas
python weighting_sensitivity.py
```

**What you should get:** Spearman ~0.99 between CRITIC and equal-weights rankings; top zone unchanged
