"""
01_building_market_values.py
============================================================================
Assign a real-estate market value (Compr_mean, EUR/m2) to every building.

Pipeline
--------
1. Load DBSN building footprints, the OMI zone polygons, and the OMI value table.
2. Reduce the detailed building-use code (`edifc_uso`) to a macro-use class and
   map it to an OMI building typology (Descr_Tipologia).
3. Spatially join each building to the OMI zone it mostly falls in
   (largest area of intersection).
4. Merge the OMI mean unit value, Compr_mean = (Compr_min + Compr_max) / 2,
   on (municipality, zone, typology).
5. Fill missing values per typology using the k nearest buildings of the same type.
6. Save the buildings with their market value.

Adapted (cleaned + commented) from the workflow of Mastrantoni et al. (2023).
Requires: geopandas, pandas, numpy, shapely
============================================================================
"""

import geopandas as gpd
import pandas as pd
from shapely.geometry import Point

# ----------------------------------------------------------------------------
# CONFIG — edit these paths
# ----------------------------------------------------------------------------
BUILDINGS_SHP = "data/buildings_ravenna_dbsn_selection_32632.shp"   # DBSN footprints (EPSG:32632)
OMI_ZONES_SHP = "data/OMI_Zones_Ravenna_32632.shp"                  # OMI micro-zone polygons
OMI_VALUES_CSV = "data/OMI_VALORI_Ravenna.csv"                      # OMI value table (semicolon-separated)
OUT_GPKG = "results/buildings_w_values.gpkg"
CRS = "EPSG:32632"   # ETRS89 / UTM zone 32N


# ----------------------------------------------------------------------------
# Helper functions
# ----------------------------------------------------------------------------
def merge_use_category(code):
    """Collapse a detailed DBSN use code to its 2-digit macro-use class."""
    macro_cats = ['01', '02', '03', '04', '05', '06', '07',
                  '08', '09', '10', '11', '12', '95', '93']
    for macro in macro_cats:
        if str(code).startswith(macro):
            return macro
    return None


def largest_intersection(gdf_left, gdf_right, predicate="intersects"):
    """One-to-one spatial join: keep, for each left feature, the right polygon
    with which it shares the largest intersection area."""
    out = gpd.sjoin(gdf_left, gdf_right, how="left", predicate=predicate).dropna(how="all")
    out["intersection"] = [
        a.intersection(gdf_right.loc[b].geometry).area
        for a, b in zip(out.geometry.values, out.index_right)
    ]
    out["_idx"] = out.index
    out = (out.sort_values("intersection")
              .drop_duplicates(subset="_idx", keep="last")   # keep largest overlap
              .sort_values("_idx")
              .drop(columns=["index_right", "intersection", "_idx"]))
    return out


def fill_missing_by_type(gdf, col, col_type="Descr_Tipologia", k=5):
    """Fill NaNs in `col` using the mean of the k nearest buildings of the same
    typology; any residual NaNs are filled with the typology mean."""
    result = gpd.GeoDataFrame()
    for t in gdf[col_type].dropna().unique():
        sub = gdf.loc[gdf[col_type] == t].copy()
        for idx, row in sub.loc[sub[col].isnull()].iterrows():
            point = Point(row.geometry.centroid.x, row.geometry.centroid.y)
            nearest = sub.distance(point).sort_values().index[:k]
            vals = sub.loc[sub.index.isin(nearest) & (sub.index != idx), col]
            sub.loc[idx, col] = vals.mean()
        sub[col] = sub[col].fillna(sub[col].mean())   # residual NaNs -> type mean
        result = pd.concat([result, sub])
    return result


# ----------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------
def main():
    # 1. Load inputs
    buildings = gpd.read_file(BUILDINGS_SHP).to_crs(CRS)
    omi_poly = gpd.read_file(OMI_ZONES_SHP).to_crs(CRS)
    omi_values = pd.read_csv(OMI_VALUES_CSV, sep=";")

    # 2. Macro use class + mapping to OMI typology
    buildings["edifc_uso_macro"] = buildings["edifc_uso"].apply(merge_use_category)
    buildings = buildings.reset_index(drop=True)

    use_to_typology = {
        '01': 'Abitazioni civili',          '02': 'Uffici',
        '03': 'Abitazioni di tipo economico', '04': 'Uffici',
        '05': 'Culto',                       '06': 'Abitazioni di tipo economico',
        '07': 'Negozi',                      '08': 'Capannoni tipici',
        '09': 'Capannoni tipici',            '10': 'Abitazioni di tipo economico',
        '11': 'Abitazioni di tipo economico','12': 'Abitazioni di tipo economico',
        '95': 'Abitazioni civili',           '93': 'Abitazioni civili',
    }

    # 3. Assign each building to its OMI zone (largest intersection)
    buildings = largest_intersection(buildings, omi_poly, "intersects")
    buildings["Descr_Tipologia"] = buildings["edifc_uso_macro"].map(use_to_typology)

    # 4. OMI mean unit value and merge on (municipality, zone, typology)
    omi_values["Compr_mean"] = (omi_values["Compr_max"] + omi_values["Compr_min"]) / 2
    omi_values = omi_values.rename(columns={"Comune_amm": "CODCOM", "Zona": "CODZONA"})
    keep = ['CODCOM', 'CODZONA', 'Descr_Tipologia', 'Compr_mean']

    buildings["ID"] = range(1, len(buildings) + 1)
    buildings = buildings.merge(omi_values[keep],
                                on=['CODCOM', 'CODZONA', 'Descr_Tipologia'], how="left")
    # if several OMI records match, keep the highest value per building
    buildings = (buildings.sort_values(['ID', 'Compr_mean'])
                          .drop_duplicates(subset=['ID'], keep='last'))

    # 5. Fill gaps in Compr_mean
    buildings = fill_missing_by_type(buildings, "Compr_mean", "Descr_Tipologia", k=5)

    # 6. Save
    buildings = gpd.GeoDataFrame(buildings, geometry="geometry", crs=CRS)
    buildings.to_file(OUT_GPKG, driver="GPKG")
    print(f"Saved {len(buildings)} buildings with market values -> {OUT_GPKG}")
    print(f"Buildings still missing a value: {buildings['Compr_mean'].isna().sum()}")


if __name__ == "__main__":
    main()
