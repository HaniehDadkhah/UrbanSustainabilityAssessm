# ravenna-crisp

Data and code for **"A Multi-Criteria Framework for Subsidence Risk and Urban Sustainability Assessment"** — an open-data framework that couples EGMS Sentinel-1 ground motion (2018–2023), building-scale vulnerability and economic exposure, and SDG-aligned indicators into the **Composite Risk-Informed Spatial Prioritization (CRISP)** index for the ten administrative zones of Ravenna, Italy.

## Repository layout

```
ravenna-crisp/
├── data/
│   ├── final_indicator_set_REFERENCE.csv   Canonical 10-zone × 5-criterion decision matrix
│   ├── buildings_points.csv                18,023 buildings: EGMS velocity, impact class,
│   │                                       vulnerability, damage (EPSG:32632 / 25832)
│   ├── zones_CRISP_REFERENCE.csv           Zone-level CRISP scores/ranks for mapping
│   ├── Ravenna_CRISP_QGIS_v2.gpkg          GeoPackage for QGIS (zones, buildings, flood, ARPAE)
│   └── raw/                                Source datasets by theme (see data/raw/README.md):
│                                           buildings+InSAR+OMI, ISTAT 2021 census, AGCOM FTTH,
│                                           ISPRA flood, OSM services, ISPRA soil consumption
├── code/
│   ├── 01_building_market_values.py        OMI market values → buildings
│   ├── 02_building_vulnerability_damage.py Impact classes, resistance, vulnerability, damage
│   ├── 03_verify_ranking_robustness.py     Quick ranking verification
│   ├── 04_flood_exposure_section_level.py  Population-weighted flood exposure per zone
│   ├── 05_critic_topsis_final.py           CRITIC–TOPSIS → results/FINAL_ranking.csv
│   └── maps/                               Map rendering (matplotlib) + GeoPackage update
├── uncertainty/
│   ├── run_all_uncertainty.py              All 8 tests in one run → ALL_RESULTS/
│   ├── 1_Validation/                       ARPAE validation (validate.py) and GNSS
│   │                                       cross-check (gnss_check.py + station data)
│   ├── 2…7_*/                              Individual test folders (Monte-Carlo, weighting,
│   │                                       classification, MAUP, damage function, Moran's I)
│   └── ALL_RESULTS/                        Computed outputs (JSON/CSV/figure + summary.md)
├── results/
│   ├── FINAL_ranking.csv                   CRISP scores and ranks (canonical)
│   └── FINAL_weights.json                  CRITIC weights
└── WORKFLOW_REPRODUCE.md                   Stage-by-stage reproduction guide
```

## Quick start

```bash
pip install pandas numpy scipy matplotlib geopandas mapclassify libpysal esda pyproj

# Reproduce the CRISP ranking (seconds)
cd code && python 05_critic_topsis_final.py

# Reproduce the full validation + uncertainty battery
cd ../uncertainty && python run_all_uncertainty.py        # or --only mc,moran
```

## Headline numbers to expect

| Item | Value |
|---|---|
| CRITIC weights | degraded land 0.28, socio-digital 0.23, vacancy 0.17, flood 0.17, damage 0.15 |
| CRISP ranking | Del Mare #1 … San Pietro in Vincoli #8, Piangipane #9, Ravenna Sud #10 |
| ARPAE validation | bias +0.04 mm/yr, RMSE 1.12 mm/yr, r = 0.78, 97.0% within one class |
| GNSS cross-check (RAVE/PCTA/FIUN) | r = 0.99; offset ≈ −2.7 mm/yr (epoch difference) |
| Monte-Carlo (σ = 1.12 mm/yr, N = 2000) | ρ ≥ 0.99 every run; Del Mare rank 1 in 100% |
| Weighting (CRITIC vs equal) | ρ = 0.82; top/bottom zones stable |
| MAUP (1-km grid) | top 10% of cells hold ~71% of damage |
| Damage function (linear/convex/logistic) | totals €6.10M/€2.45M/€4.44M; ordering ρ ≈ 0.94 |
| Moran's I | 0.80 (velocity), 0.66 (vulnerability), 0.69 (damage), p = 0.001 |

## Data sources

EGMS (Copernicus, Sentinel-1 2018–2023, Basic L2a); ISTAT 2021 permanent census (sezioni);
ISPRA Consumo di Suolo 2022; ISPRA PGRA flood-hazard mosaic; AGCOM/Infratel FTTH coverage;
OMI (Agenzia delle Entrate) market values 2022; ARPAE Emilia-Romagna isokinetic subsidence
product 2016–2021; GNSS station velocities from Secreti et al. (2022), Data in Brief 43:108342.
Large reference archives not duplicated here (full ISTAT regional package, census-section
geometries beyond the included zip) are available from ISTAT (https://www.istat.it).

## Licensing and data attribution

- **Code** (`code/`, `uncertainty/`, all `.py`): MIT License — see `LICENSE`.
- **Author's data and figures** (processed indicator tables, derived layers,
  CRISP scores/ranks, uncertainty results, figures): CC BY 4.0 — see `LICENSE-DATA`.
- **Third-party source data** retain their provi