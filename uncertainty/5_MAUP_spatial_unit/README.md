# Spatial-unit (MAUP) check

**What this checks (in plain words):** Asks: do the 10 big zones hide local hotspots? Re-aggregates damage onto a 1 km grid.

**Data in this folder:**
- `buildings_points.csv`

**Code:** `maup.py`

**How to run:**
```
pip install pandas numpy scipy matplotlib geopandas
python maup.py
```

**What you should get:** top 10% of 1-km cells hold ~67% of total damage (hotspots the zones smooth)
