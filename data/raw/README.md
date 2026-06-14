# Raw input data — Ravenna compound subsidence–flood study (CRISP index)

This folder collects the raw / source datasets used to build the framework, organised by theme.
All layers refer to the municipality of Ravenna (Emilia-Romagna, Italy). Projected CRS used in the
analysis: **EPSG:32632 (WGS84 / UTM zone 32N)**.

```
Raw_input_data/
├── 01_buildings_InSAR_OMI_census2011/
│   ├── buildings_VEL_vulnerability_damage.gpkg   Building-level layer used in the analysis:
│   │                                             vertical velocity (VEL, mm/yr, EGMS PS-InSAR),
│   │                                             structural resistance, vulnerability, OMI value,
│   │                                             potential damage (18,026 buildings).
│   ├── administrative_zones.gpkg                 The 10 administrative zones (W_NO 1–10).
│   └── OMI_VALORI_Ravenna.csv   *** REMOVED ***  OMI real-estate market values. NOT redistributed:
│                                                 OMI (Agenzia delle Entrate) is not openly licensed.
│                                                 Download from the "Forniture dati OMI" service and
│                                                 run code/01_building_market_values.py to rebuild.
│        (Upstream source package: the original "RAVENNA" archive — EGMS Sentinel-1 points,
│         DBSN building footprints, ISTAT 2011 census sections, OMI — provided separately; it is
│         ~256 MB and not duplicated here.)
│
├── 02_ISTAT_census_2021/
│   ├── R08_indicatori_2021_sezioni.xlsx          ISTAT 2021 permanent census, section level,
│   │                                             Emilia-Romagna (R08) — the data actually used
│   │                                             (education, dwellings, etc.).
│   ├── TRACCIATO_FILE_REGIONALI.xlsx             Variable dictionary for the 2021 census fields.
│   ├── R08_21_sezioni_geometry.zip               2021 census-section boundaries (geometry).
│   ├── Comuni_2021.zip                            2021 census for major municipalities (reference).
│   ├── ASC_21.zip                                 2021 sub-municipal areas (reference).
│   └── Dati_regionali_2021.zip  *** INCOMPLETE ***  partial copy of the full multi-region archive
│                                             (interrupted upload). DELETE this file; only the R08
│                                             xlsx above was used. Full archive: ISTAT (see below).
│
├── 03_broadband_FTTH/
│   ├── PMI3.shp (+ .dbf/.shx/.prj/.cpg)           SME fibre (FTTH) availability clusters
│   │                                             (n_imp, n_imp_ftth) — source of the digital-
│   │                                             connectivity indicator (AGCOM/Infratel, EPSG:3857).
│   └── Reportistica_221231_-_Comuni.xls          AGCOM/Infratel comune-level broadband report (2022).
│
├── 04_flood_ISPRA/
│   └── FLOODRAVENNA.shp (+ siblings)             ISPRA PGRA high-probability fluvial-flood hazard
│                                                  envelope, clipped to Ravenna (EPSG:7791).
│
├── 05_service_accessibility_OSM/
│   └── HUBDIS.shp (+ siblings)                   OSM hospitals/pharmacies/clinics/fire stations
│                                                  (tested for accessibility; excluded for redundancy).
│
└── 06_indicator_table/
    └── ravenna_indicators3.xlsx                  Earlier zone-level SDG indicator table (the
                                                   pre-screening candidate set).
```

## Which datasets feed which indicator (final CRISP set)

| Indicator | SDG | Built from |
|---|---|---|
| Socio-digital capacity | 4 & 9.c | 02 (education) + 03 (FTTH, PMI3) |
| Housing vacancy | 11.1 | 02 (2021 census dwellings) |
| Degraded land | 15.3 | ISPRA Consumo di Suolo (from upstream package / ISPRA) |
| Flood exposure | 11.5 | 04 (FLOODRAVENNA) |
| Building damage | physical | 01 (EGMS + OMI) |

Tested and **rejected** for redundancy/low variation: demographic dependency (02), service
accessibility (05, HUBDIS), mobile coverage (03, comune report).

## Official sources / download links
- EGMS Sentinel-1 ground motion: Copernicus European Ground Motion Service — https://egms.land.copernicus.eu/
- ISTAT 2021 permanent census (sezioni): https://www.istat.it/notizia/basi-territoriali-e-variabili-censuarie/
- AGCOM broadband map / OpenData: https://maps.agcom.it/ , https://geo.agcom.it/opendata/
- Infratel Banda Ultra Larga: https://bandaultralarga.italia.it/
- ISPRA land consumption: https://www.isprambiente.gov.it/ (Consumo di Suolo)
- ISPRA flood hazard (PGRA): https://www.isprambiente.gov.it/ (Mosaicatura aree a pericolosità idraulica)
- OMI real-estate values: Agenzia delle Entrate — https://www.agenziaentrate.gov.it/

## Notes
- CRS: source layers are in various CRS (32632, 3857, 7791); all were reprojected to EPSG:32632 bef