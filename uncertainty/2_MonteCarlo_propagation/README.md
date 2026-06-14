    # Monte-Carlo error propagation

    **What this checks (in plain words):** Asks: if every velocity is wrong by its measured error (+/-1.12 mm/yr), does the final CRISP ranking change? Repeats the whole pipeline 2000 times with random errors.

    **Data in this folder:**
    - `buildings_points.csv`
- `zone_indicators.csv`

    **Code:** `monte_carlo.py`

    **How to run:**
    ```
    pip install pandas numpy scipy matplotlib geopandas
    python monte_carlo.py
    ```

    **What you should get:** ranking essentially unchanged: Spearman >=0.99 every run; top zone stays #1 in 100%
