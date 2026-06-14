"""
GNSS cross-check of the EGMS building-scale vertical velocities.
Reproduces the "Pearson r = 0.99 (RAVE/PCTA/FIUN)" statement in the
manuscript (Section 4.3) and Supplementary S8/S9.

Reference values: Secreti et al. (2022), Data in Brief 43, 108342,
Table 2 — vertical (UP) velocities of the permanent GNSS stations,
Adria-fixed frame, epoch ~1998-2018.
EGMS values: mean VEL of buildings within RADIUS m of each station
(buildings_points.csv, EPSG:32632, EGMS Basic 2018-2023).

Notes
-----
* ANGA (-17.76 mm/yr) has NO EGMS-covered buildings within 2 km
  (rural/coastal location) -> only RAVE, PCTA, FIUN are usable,
  exactly as stated in the supplementary.
* n = 3 stations: the correlation is reported as evidence that EGMS
  reproduces the spatial gradient, NOT as a formal statistic.
* The result is insensitive to the sampling radius:
  r = 0.992 (500 m), 1.000 (1000 m), 0.999 (1500 m), 0.992 (2000 m).
* GNSS magnitudes are systematically larger (offset ~2.7-3.8 mm/yr)
  consistent with the documented decline of subsidence rates between
  the GNSS epoch (1998-2018) and the EGMS period (2018-2023).

Run:  pip install pandas numpy scipy pyproj
      python gnss_check.py
"""
import numpy as np
import pandas as pd
from pyproj import Transformer
from scipy.stats import pearsonr

RADIUS = 500  # metres; see sensitivity table printed below

# Secreti et al. 2022, Table 2: name: (lon, lat, UP mm/yr, sigma_UP)
STATIONS = {
    "RAVE": (12.1919, 44.4053, -3.327, 0.507),
    "PCTA": (12.2671, 44.4948, -7.408, 0.369),
    "FIUN": (12.3159, 44.3973, -13.968, 0.384),
    "ANGA": (12.3436, 44.3910, -17.757, 0.394),  # no EGMS buildings nearby
}

df = pd.read_csv("buildings_points.csv")
tr = Transformer.from_crs("EPSG:4326", "EPSG:32632", always_xy=True)


def egms_at(lon, lat, radius):
    x, y = tr.transform(lon, lat)
    d = np.hypot(df.x_32632 - x, df.y_32632 - y)
    sel = df.loc[d <= radius, "VEL_mm_yr"]
    return sel.mean(), len(sel)


print(f"Sampling radius: {RADIUS} m\n")
print(f"{'station':8}{'GNSS UP':>9}{'EGMS mean':>11}{'n bld':>7}")
g, e = [], []
for name, (lon, lat, up, su) in STATIONS.items():
    m, n = egms_at(lon, lat, RADIUS)
    print(f"{name:8}{up:9.2f}{(m if n else float('nan')):11.2f}{n:7}")
    if name != "ANGA" and n > 0:
        g.append(up)
        e.append(m)

r, _ = pearsonr(g, e)
off = np.mean(np.array(g) - np.array(e))
print(f"\nRAVE/PCTA/FIUN  (n = 3 stations)")
print(f"Pearson r           = {r:.3f}   (published: 0.99)")
print(f"Offset GNSS - EGMS  = {off:+.2f} mm/yr  (GNSS epoch 1998-2018 vs EGMS 2018-2023)")

print("\nRadius sensitivity:")
for rad in (500, 1000, 1500, 2000):
    gg, ee = [], []
    for name, (lon, lat, up, su) in STATIONS.items():
        if name == "ANGA":
            continue
        m, n = egms_at(lon, lat, rad)
        if n:
            gg.append(up)
            ee.append(m)
    rr, _ = pearsonr(gg, ee)
    print(f"  {rad:5} m : r = {rr:.3f}")
