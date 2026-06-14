"""
Section-level flood exposure for the Ravenna CRISP index.

Replaces the crude zone-level area method
    exposed = P1_zone * (flood_area_zone / zone_area_zone)        # = flood AREA share
with population-weighted areal apportionment at the census-SECTION level
    exposed = sum_over_sections[ P1_section * (flooded_area_section / section_area_section) ]
    exposure_% = exposed / P1_zone * 100

Inputs (all under Raw_input_data/):
  - 02_ISTAT_census_2021/R08_21_sezioni_geometry/SHP/R08_21_WGS84.shp  (section polygons, EPSG:32632)
  - 02_ISTAT_census_2021/R08_indicatori_2021_sezioni.xlsx  -> Census_Data_2021 (P1 by SEZ21_ID)
  - 04_flood_ISPRA/FLOODRAVENNA.shp  (ISPRA/PGRA High-Probability Hazard P3 polygons)

All geometry is projected to EPSG:32632 (UTM 32N) so areas are in m^2.
"""
import geopandas as gpd
import openpyxl

BASE = "Raw_input_data"
XLSX = f"{BASE}/02_ISTAT_census_2021/R08_indicatori_2021_sezioni.xlsx"
SEC  = f"{BASE}/02_ISTAT_census_2021/R08_21_sezioni_geometry/SHP/R08_21_WGS84.shp"
FLOOD = f"{BASE}/04_flood_ISPRA/FLOODRAVENNA.shp"

ZONE_NAMES = {
    "39014001": "Centro Urbano", "39014002": "Ravenna Sud", "39014003": "Darsena",
    "39014007": "Sant'Alberto", "39014008": "Mezzano", "39014009": "Piangipane",
    "39014010": "Roncalceci", "39014011": "San Pietro in Vincoli",
    "39014012": "Castiglione", "39014013": "Del Mare",
}

# --- sections (Ravenna only), projected to UTM 32N ---
sec = gpd.read_file(SEC)
sec = sec[sec["PRO_COM"].astype(str) == "39014"].to_crs(32632).copy()

# --- census P1 per section, keyed by SEZ21_ID (consistent with the workbook) ---
wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
ws = wb["Census_Data_2021"]
it = ws.iter_rows(values_only=True)
hdr = next(it)
ix = {c: i for i, c in enumerate(hdr)}
p1 = {}
for r in it:
    if str(r[ix["PROCOM"]]) == "39014":
        p1[str(r[ix["SEZ21_ID"]])] = r[ix["P1"]] or 0
sec["SEZ21_ID"] = sec["SEZ21_ID"].astype(str)
sec["P1"] = sec["SEZ21_ID"].map(p1).fillna(0)

# --- flood polygons: reproject + dissolve to a single union (avoids double counting overlaps) ---
fl = gpd.read_file(FLOOD).to_crs(32632)
fl["geometry"] = fl.geometry.buffer(0)        # repair invalid rings
flood_union = fl.union_all()

# --- section-level intersection ---
sec["geometry"]   = sec.geometry.buffer(0)
sec["sec_area"]   = sec.geometry.area
sec["flood_area"] = sec.geometry.intersection(flood_union).area
sec["frac"]       = (sec["flood_area"] / sec["sec_area"]).clip(0, 1)
sec["exposed"]    = sec["P1"] * sec["frac"]

# --- aggregate by zone (COM_ASC1) ---
sec["COM_ASC1"] = sec["COM_ASC1"].astype(str)
g = (sec.groupby("COM_ASC1")
        .agg(P1=("P1", "sum"), exposed=("exposed", "sum"),
             sec_area=("sec_area", "sum"), flood_area=("flood_area", "sum"))
        .reset_index())
g = g[g["COM_ASC1"].isin(ZONE_NAMES)].copy()
g["zone"] = g["COM_ASC1"].map(ZONE_NAMES)
g["exposure_pct"] = g["exposed"] / g["P1"] * 100
g = g.sort_values("COM_ASC1")

for _, r in g.iterrows():
    print(f"{r['zone']:>22}  P1={int(r['P1']):>6}  exposed={r['exposed']:>8.1f}  "
          f"exposure%={r['exposure_pct']:>6.3f}")
print(f"\nTOTAL exposed {round(g['exposed'].sum()):>6} / P1 {int(g['P1'].sum())} "
      f"= {g['exposed'].sum()/g['P1'].sum()*100:.2f}%")

g.to_csv("flood_exposure_section_level.csv", index=False)
