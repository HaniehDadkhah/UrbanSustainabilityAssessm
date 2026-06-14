# CRISP validation & uncertainty battery — consolidated results
_Generated 2026-06-11 11:04 by run_all_uncertainty.py_

## Baseline (REFERENCE matrix)
```
                 Zone  CRISP  rank
             Del Mare  0.565     1
              Darsena  0.480     2
        Centro Urbano  0.461     3
          Castiglione  0.450     4
           Roncalceci  0.442     5
         Sant'Alberto  0.404     6
              Mezzano  0.361     7
San Pietro in Vincoli  0.338     8
           Piangipane  0.337     9
          Ravenna Sud  0.236    10
```
CRITIC weights: {'SocioDigital_SDG4_9': 0.226, 'HousingVacancy_SDG11': 0.172, 'DegradedLand_SDG15': 0.282, 'FloodExposure_SDG11_5': 0.167, 'BuildingDamage': 0.152}

## validation
```
{
  "n": 18023,
  "bias_mm_yr": 0.045,
  "rmse_mm_yr": 1.121,
  "pearson_r": 0.783,
  "pct_within_one_class": 97.0
}
```
**Published:** bias +0.04 mm/yr, RMSE 1.12, r = 0.78, 97.0% within one class

## moran
```
{
  "VEL_mm_yr": {
    "I": 0.796,
    "p_sim": 0.001,
    "n": 18023
  },
  "vulnerability": {
    "I": 0.655,
    "p_sim": 0.001,
    "n": 18023
  },
  "damage_eur": {
    "I": 0.692,
    "p_sim": 0.001,
    "n": 17882
  }
}
```
**Published:** I = 0.80 (velocity), 0.66 (vulnerability), 0.69 (damage); all p = 0.001

## classes
```
{
  "jenks_refit": [
    6195,
    6652,
    3522,
    1351,
    303
  ],
  "jenks_canonical_edges": [
    6138,
    6662,
    3538,
    1367,
    318
  ],
  "quantile": [
    3605,
    3604,
    3605,
    3604,
    3605
  ],
  "equal_interval": [
    15383,
    2463,
    159,
    12,
    6
  ],
  "severest_jenks_vs_equal": [
    318,
    6
  ]
}
```
**Published:** Jenks counts 6092/6669/3574/1372/319; equal-interval severest class = 6

## maup
```
{
  "populated_cells": 556,
  "top10pct_share_of_damage_pct": 70.6
}
```
**Published:** top 10% of populated 1-km cells hold 67% of total damage

## weighting
```
{
  "critic_weights": {
    "SocioDigital_SDG4_9": 0.226,
    "HousingVacancy_SDG11": 0.172,
    "DegradedLand_SDG15": 0.282,
    "FloodExposure_SDG11_5": 0.167,
    "BuildingDamage": 0.152
  },
  "spearman_critic_vs_equal": 0.818,
  "top_zone_stable": true,
  "bottom_zone_stable": true
}
```
**Published:** rho(CRITIC, equal) = 0.82; top & bottom zones stable

## damage
```
{
  "total_eur_M": {
    "linear": 6.1,
    "convex": 2.45,
    "logistic": 4.44
  },
  "spearman_linear_vs_convex": 0.939,
  "spearman_linear_vs_logistic": 0.988
}
```
**Published:** totals 6.10M / 2.45M / 4.44M EUR; rank rho = 0.94

## mc
```
{
  "sigma_mm_yr": 1.12,
  "N": 2000,
  "seed": 7,
  "baseline_matches_published_ranking": true,
  "spearman_mean": 1.0,
  "spearman_min": 1.0,
  "top_zone": "Del Mare",
  "pct_runs_top_zone_rank1": 100.0
}
```
**Published:** rho >= 0.99 in every run; top zone rank 1 in 100% of runs

## mcdm
```
{
  "spearman_vs_topsis": {
    "SAW": 0.891,
    "equal_weights": 0.818,
    "VIKOR": 0.745,
    "WASPAS": 0.539
  },
  "leave_one_out": {
    "rho_min": 0.833,
    "rho_mean": 0.965,
    "rho_max": 1.0,
    "top_zone_stays_1": "10/10",
    "bottom_zone_stays_last": "9/10"
  }
}
```
**Published:** SAW 0.89, VIKOR 0.75, WASPAS 0.54; LOO mean 0.97, top 10/10, bottom 9/10
