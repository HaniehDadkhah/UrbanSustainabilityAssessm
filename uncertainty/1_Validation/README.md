    # Validation of the InSAR velocities

    **What this checks (in plain words):** Checks that the EGMS velocities are ACCURATE by comparing them, building by building, to the independent official ARPAE subsidence product.

    **Data in this folder:**
    - `buildings_points.csv`
- `ARPAE_isokinetics_2016_2021.geojson`

    **Code:** `validate.py`

    **How to run:**
    ```
    pip install pandas numpy scipy matplotlib geopandas
    python validate.py
    ```

    **What you should get:** bias +0.04 mm/yr, RMSE 1.12 mm/yr, r=0.78, 97% within one velocity class

## GNSS cross-check (added)
- `gnss_check.py` — reproduces the GNSS comparison in §4.3 / Supp. S8: EGMS building velocities (mean within 500 m) vs the vertical velocities of RAVE/PCTA/FIUN from Secreti et al. 2022 (Data in Brief 43, 108342, Table 2). Expected: **r = 0.99**, GNSS−EGMS offset ≈ −2.7 mm/yr; result stable for radii 500–2000 m. ANGA has no EGMS buildings within 2 km and is excluded.
