# Uncertainty & robustness assessment — Ravenna CRISP framework

This folder lets you reproduce, and understand, every test we used to show the
results are trustworthy. Each subfolder is self-contained: a plain-language
README, the code, and the data it needs.

## The idea in one line
Every empirical model has uncertainty (in the satellite velocities, the weights,
the classification, …). A study is *strong* when it tests these and the
conclusions hold — which is exactly what happens here.

## What each test checks and what we found

| # | Test | What it probes (plain words) | Result |
|---|------|------------------------------|--------|
| 1 | Validation (ARPAE/GNSS) | Are the EGMS velocities **accurate**? | bias +0.04, RMSE 1.12 mm/yr, r=0.78, 97% within 1 class |
| 2 | Monte-Carlo propagation | If velocities are off by their measured error, does the **ranking** move? | No — Spearman ≥0.99 every run; top zone #1 in 100% |
| 3 | Weighting sensitivity | Does the ranking depend on **CRITIC vs equal** weights? | Spearman ≈0.98–0.99; top zone unchanged |
| 4 | Classification sensitivity | Does the impact **binning** scheme matter? | Membership shifts; Jenks retained, dependence reported |
| 5 | Spatial unit (MAUP) | Do the 10 zones hide local **hotspots**? | Top 10% of 1-km cells hold ~67–71% of damage |
| 6 | Damage-function shape | Does assuming **linear** loss matter? | Totals change; zone ranking stable (ρ≈0.94) |
| 7 | Spatial autocorrelation (Moran's I) | Is the pattern **real/clustered**, not noise? | I=0.80 (VEL), 0.66 (vuln), 0.69 (damage), p=0.001 |

## How to run any test
```
pip install pandas numpy scipy matplotlib geopandas mapclassify libpysal esda
cd <method folder>
python <script>.py
```

## Folders
1_Validation · 2_MonteCarlo_propagation · 3_Weighting_sensitivity ·
4_Classification_sensitivity · 5_MAUP_spatial_unit · 6_Damage_function ·
7_Spatial_autocorrelation · _shared_data (common inputs)

## Shared data (`_shared_data/`)
- `buildings_points.csv` — one row per building: coordinates (UTM 32N / 25832),
  EGMS velocity, impact class, resistance class, vulnerability, damage, zone.
- `zone_indicators.csv` — the 10 zones × (4 SDG indicators + building damage).
- `baseline_ranking.csv` — the published CRISP ranking.
- `ARPAE_isokinetics_2016_2021.geojson` — official ARPAE reference layer.
