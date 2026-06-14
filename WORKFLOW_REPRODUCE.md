> **Repo note:** paths in this guide map to the repository as follows:
> `Validation_ARPAE\\` and `Uncertainty\\1_Validation\\` → `uncertainty/1_Validation/`;
> `_FINAL/03_Code/` and `Final_pipeline/` → `code/` + `data/`; `Uncertainty\\` → `uncertainty/`;
> rankings/weights → `results/`.

# Reproduce-it-yourself workflow — Ravenna CRISP

For each stage: the **input data** (and where it is), the **code** to run, and the
**expected numbers** so you can check your output against the paper.

All paths are inside:
`C:\Users\hadad\OneDrive\Documents\Claude\Projects\Ravenna paper\`

Install once: `pip install geopandas pandas numpy scipy mapclassify shapely`

---

## Stage 1 — Building vulnerability & damage
**Input:** the contents of `RAVENNA.zip` (DBSN buildings, OMI zones + values, ISTAT census
sections, and the per-building EGMS velocity `VEL`).
**Code:** `github_code\01_building_market_values.py`, then `github_code\02_building_vulnerability_damage.py`
(these are the cleaned versions of Giando's `market_values.ipynb` / `vulnerability.ipynb`).
**Run:**
```
python 01_building_market_values.py
python 02_building_vulnerability_damage.py
```
**Expected (check against §3.3 / §4.4):**
- 54,928 building footprints → **18,026** with an EGMS velocity → **17,885** also with a market value.
- Vulnerability-class shares: **36.0% (0.0), 45.6% (0.25), 11.1% (0.5), 6.5% (0.75), 0.9% (1.0)**.
- Zonal mean damage highest in Del Mare, lowest in San Pietro in Vincoli.

---

## Stage 2 — Zone decision matrix (input to the ranking)
**File:** `final_indicator_set.csv` (also in `Final_pipeline\`).
Columns: `Zone, SocioDigital_SDG4_9, HousingVacancy_SDG11, DegradedLand_SDG15, FloodExposure_SDG11_5, BuildingDamage`.
**Check:** the 10 rows match Supplementary Table S2 (e.g. Centro Urbano DegradedLand = 35.56,
Del Mare HousingVacancy = 63.09, Roncalceci Flood = 54.085).

---

## Stage 3 — CRITIC–TOPSIS ranking and weights
**Input:** `final_indicator_set.csv`
**Code:** `Final_pipeline\critic_topsis_final.py`
**Run:** `python critic_topsis_final.py`
**Expected (check against §4.1 / §4.5 / Supp. S5–S6):**
- Weights: **Degraded 0.28, Socio-digital 0.23, Vacancy 0.17, Flood 0.17, Damage 0.15**.
- Ranking: **Del Mare 1 (0.566) … Ravenna Sud 10 (0.237)**; Darsena 2, Centro Urbano 3.
- Shift: **Ravenna Sud −8** (damage rank 2 → priority 10); Darsena 5 → 2.

---

## Stage 4 — Correlation, robustness, convergent validity, leave-one-out
**Input:** `final_indicator_set.csv`
**Code:** `github_code\03_verify_ranking_robustness.py`
**Run:** `python 03_verify_ranking_robustness.py final_indicator_set.csv`
**Expected (check against §4.1, §4.6, Supp. S3 / S7b):**
- Correlation: **socio-digital ↔ degraded |r| = 0.80**, flood ↔ damage **r = 0.04**.
- Weighting (CRITIC vs equal weights): Spearman **ρ = 0.82**.
- Convergent validity (vs TOPSIS): **SAW 0.90, equal-weight 0.82, VIKOR 0.77, WASPAS 0.61**.
- Leave-one-out: **ρ 0.85–1.00 (mean 0.97)**, Del Mare #1 in **10/10**, Ravenna Sud last in **9/10**.

---

## Stage 5 — Land-degradation areas (Appendix A.1)
**Input:** `land\ZonalHis_LandDeg.csv` (QGIS zonal histogram; pixel = 10 m → 0.01 ha).
**Quick check (Python):**
```python
import pandas as pd
d = pd.read_csv(r"land\ZonalHis_LandDeg.csv")
consumed = sum(d[c].sum() for c in d.columns
               if c.startswith("HISTO_") and c.split("_")[1] in
               ["1","111","112","113","114","115","116","117","118",
                "121","122","123","124","125","126"])
print("consumed ha:", consumed*0.01)   # expect ~7,324 ha
```
**Expected:** total consumed **7,324 ha = 10.9%**; buildings (111) ≈ **1,855 ha**, paved roads (112) ≈ **1,748 ha**.

---

## Stage 6 — InSAR validation (ARPAE / GNSS)
**Input/code (ARPAE):** `Validation_ARPAE\` (ARPAE isokinetic shapefile/GeoJSON, `make_validation_scatter.py`,
`arpae_validation.npz`, `VALIDATION_text_and_method.md`).
**Input/code (GNSS):** `Uncertainty\1_Validation\` (`gnss_check.py`, `gnss_stations_secreti2022.csv` —
station UP velocities from Secreti et al. 2022, Data in Brief 43:108342, Table 2 — and `buildings_points.csv`).
**Run:** `python make_validation_scatter.py` (or recompute the stats from `arpae_validation.npz`);
`python gnss_check.py` for the GNSS comparison.
**Expected (check against §4.3 / Supp. S9):**
- Mean bias **+0.04 mm/yr**, RMSE **1.12 mm/yr**, Pearson **r = 0.78**, **97.0%** within one velocity class.
- GNSS (RAVE/PCTA/FIUN) Pearson **r = 0.99** — `gnss_check.py` gives r = 0.992 (mean EGMS velocity of
  buildings within 500 m of each station vs published GNSS UP; stable at r = 0.99–1.00 for 500–2000 m radii),
  offset GNSS − EGMS ≈ −2.7 mm/yr (GNSS epoch 1998–2018 vs EGMS 2018–2023). ANGA has no EGMS-covered
  buildings within 2 km and is excluded, as stated in Supp. S8.

---

## Stage 7 — Remaining robustness (MAUP, damage function, Monte-Carlo)
These were computed from the building-level data. Expected values to match (§4.6 / Supp. S7):
- **MAUP:** top 10% of 1 km cells hold ≈ **67%** of total damage.
- **Damage function:** to