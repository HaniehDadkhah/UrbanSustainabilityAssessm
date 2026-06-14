"""
EGMS vs ARPAE validation scatter — teaching script
==================================================
Reproduces the building-scale validation figure step by step.

What it does:
  1. Load the buildings (each has an EGMS vertical velocity, field VEL).
  2. Load the official ARPAE isokinetic polygons (field MM_A = velocity class).
  3. Assign each building the ARPAE class it falls inside (point-in-polygon).
  4. Compute agreement statistics (bias, RMSE, correlation, % within a class).
  5. Draw the scatter: every building + the mean EGMS per ARPAE class + 1:1 line.

Requirements:  pip install geopandas pandas numpy scipy matplotlib
Edit the two paths in the CONFIG block, then run.
"""

import numpy as np
import geopandas as gpd
import matplotlib.pyplot as plt
from scipy.stats import pearsonr

# ----------------------------------------------------------------------
# CONFIG  — edit these two paths to where your files are
# ----------------------------------------------------------------------
BUILDINGS = "buildings_VEL_vulnerability_damage.gpkg"          # has field VEL (mm/yr)
ARPAE     = "ARPAE_isokinetics_2016_2021_official.geojson"     # has field MM_A
WORK_CRS  = 25832    # ETRS89 / UTM 32N — both layers will be put in this CRS

# ----------------------------------------------------------------------
# STEP 1 — load the buildings and reduce each one to its centroid point
# ----------------------------------------------------------------------
b = gpd.read_file(BUILDINGS).to_crs(WORK_CRS)
b = b[["VEL", "geometry"]].copy()
b["geometry"] = b.geometry.centroid          # polygon -> single point per building

# ----------------------------------------------------------------------
# STEP 2 — load ARPAE polygons and turn the class label into a number
#   MM_A looks like "-5 - -2,5"  (Italian decimals use a comma).
#   We take the midpoint of the class as the reference velocity.
# ----------------------------------------------------------------------
a = gpd.read_file(ARPAE)
if a.crs is None:
    a = a.set_crs(WORK_CRS)
a = a.to_crs(WORK_CRS)

def class_midpoint(label):
    lo, hi = str(label).split(" - ")            # "-5" , "-2,5"
    lo = float(lo.replace(",", "."))            # -5.0
    hi = float(hi.replace(",", "."))            # -2.5
    return (lo + hi) / 2                         # -3.75

a["vel_mid"] = a["MM_A"].apply(class_midpoint)
a = a[["vel_mid", "geometry"]]

# ----------------------------------------------------------------------
# STEP 3 — point-in-polygon: which ARPAE class is each building inside?
#   sjoin(predicate="within") gives every building the polygon that
#   contains it. A few buildings fall in tiny gaps -> snap to nearest.
# ----------------------------------------------------------------------
j = gpd.sjoin(b, a, how="left", predicate="within")
j = j[~j.index.duplicated(keep="first")]        # guard against double matches

missing = j["vel_mid"].isna()
if missing.any():
    near = gpd.sjoin_nearest(b.loc[missing], a, how="left")
    near = near[~near.index.duplicated(keep="first")]
    j.loc[missing, "vel_mid"] = near["vel_mid"].values

# keep only buildings that got a value
ok    = j["vel_mid"].notna().values
egms  = b["VEL"].values[ok]      # x-data source: measured EGMS velocity
arpae = j["vel_mid"].values[ok]  # reference: ARPAE class midpoint

# ----------------------------------------------------------------------
# STEP 4 — the numbers that go in the text box
# ----------------------------------------------------------------------
r, _   = pearsonr(egms, arpae)
bias   = (egms - arpae).mean()
rmse   = np.sqrt(((egms - arpae) ** 2).mean())
within = 100 * (np.abs(egms - arpae) <= 2.5).mean()   # within one 2.5 mm/yr class
print(f"n={len(egms)}  r={r:.2f}  bias={bias:+.2f}  RMSE={rmse:.2f}  within 1 class={within:.1f}%")

# ----------------------------------------------------------------------
# STEP 5 — the figure
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.2, 5.6))

# (a) every building as a faint dot. ARPAE is class-based (steps of 2.5),
#     so we add a little horizontal "jitter" to spread the points out and
#     make the cloud readable instead of stacked on vertical lines.
jit = (np.random.rand(len(arpae)) - 0.5) * 1.6
ax.scatter(arpae + jit, egms, s=5, alpha=0.12, color="#c0504d",
           edgecolors="none", zorder=2)

# (b) the summary line: mean EGMS within each ARPAE class (+/- 1 SD).
#     If the datasets agree, these points sit on the 1:1 line.
classes = sorted(set(arpae))
means = [egms[arpae == c].mean() for c in classes]
sds   = [egms[arpae == c].std()  for c in classes]
ax.errorbar(classes, means, yerr=sds, fmt="o-", color="#1f3864",
            ms=8, lw=2, capsize=4, zorder=4,
            label="Mean EGMS per ARPAE class (±1 SD)")

# (c) the 1:1 reference line (perfect agreement)
ax.plot([-15, 2], [-15, 2], "--", color="#888", lw=1.4, zorder=1, label="1:1 line")

# (d) cosmetics
ax.set_xlim(-13, 2); ax.set_ylim(-15, 2)
ax.set_xlabel("ARPAE official isokinetic class (mm yr$^{-1}$)", fontsize=11)
ax.set_ylabel("EGMS PS-InSAR velocity (mm yr$^{-1}$)", fontsize=11)
ax.set_title("Validation of EGMS velocities against the official ARPAE\n"
             "isokinetic vector (point-in-polygon, 2016–2021)", fontsize=10.5)

# (e) the stats box
txt = (f"n = {len(egms):,} buildings\nPearson r = {r:.2f}\n"
       f"mean bias = {bias:+.2f} mm yr$^{{-1}}$\nRMSE = {rmse:.2f} mm yr$^{{-1}}$\n"
       f"{within:.1f}% within ±1 class")
ax.text(0.03, 0.97, txt, transform=ax.transAxes, va="top", ha="left", fontsize=9.5,
        bbox=dict(boxstyle="round", fc="white", ec="#999", alpha=0.9))

ax.legend(loc="lower right", fontsize=9, framealpha=0.9)
ax.grid(alpha=0.25)
plt.tight_layout()
plt.savefig("Fig_validation_scatter.png", dpi=200)   # saved next to the script
plt.show()
