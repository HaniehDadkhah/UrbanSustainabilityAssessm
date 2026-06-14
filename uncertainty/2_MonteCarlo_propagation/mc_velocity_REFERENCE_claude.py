#!/usr/bin/env python3
"""Regenerate the four stale stats figures + run velocity-MC on REFERENCE data.
Outputs into /tmp/v27figs/. All from final_indicator_set_REFERENCE + buildings_points."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from scipy.stats import spearmanr
import glob, os

for f in glob.glob("/usr/share/fonts/truetype/liberation2/LiberationSans*.ttf"):
    fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Liberation Sans"})

ROOT = "/sessions/beautiful-elegant-thompson/mnt/Ravenna paper"
OUT = "/tmp/v27figs"; os.makedirs(OUT, exist_ok=True)
ref = pd.read_csv(f"{ROOT}/_FINAL/03_Code/final_indicator_set_REFERENCE.csv")
zones = list(ref.Zone)
COLS = ["SocioDigital_SDG4_9","HousingVacancy_SDG11","DegradedLand_SDG15","FloodExposure_SDG11_5","BuildingDamage"]
DIR = np.array([0,1,1,1,1])

def critic_topsis(M):
    n = np.zeros_like(M, float)
    for j in range(M.shape[1]):
        c = M[:,j]; rg = c.max()-c.min()
        n[:,j] = 0 if rg==0 else ((c-c.min())/rg if DIR[j]==1 else (c.max()-c)/rg)
    sd = n.std(0, ddof=1); C = np.nan_to_num(np.corrcoef(n, rowvar=False), nan=0)
    w = sd*np.sum(1-C,1); w /= w.sum()
    v = n*w
    cl = np.sqrt(((v-v.min(0))**2).sum(1))/(np.sqrt(((v-v.max(0))**2).sum(1))+np.sqrt(((v-v.min(0))**2).sum(1)))
    return cl
rank = lambda s: (np.argsort(np.argsort(-s))+1)

M0 = ref[COLS].values.astype(float)
cl0 = critic_topsis(M0); r0 = rank(cl0)
dmg_rank = rank(M0[:,4])
print("baseline ranks:", dict(zip(zones, r0)))

# ---------------- 1. ranking shift (slopegraph/dumbbell) ----------------
fig, ax = plt.subplots(figsize=(7.6, 5.6), dpi=300)
order = np.argsort(-(dmg_rank - r0))   # biggest risers first
ypos = np.arange(len(zones))[::-1]
for yy, i in zip(ypos, order):
    a, b = dmg_rank[i], r0[i]
    col = "#C0392B" if b < a else ("#2E6DA4" if b > a else "#7F8C8D")
    ax.plot([a, b], [yy, yy], color=col, lw=2 if a != b else 0, zorder=2)
    if a != b:
        ax.annotate("", (b, yy), (b + (0.32 if b < a else -0.32), yy),
                    arrowprops=dict(arrowstyle="-|>", color=col, lw=2))
    ax.scatter([a], [yy], s=58, facecolor="white", edgecolor="#555", zorder=3)
    ax.scatter([b], [yy], s=64, facecolor=col if a != b else "#7F8C8D", edgecolor="black", zorder=4)
ax.set_yticks(ypos); ax.set_yticklabels([zones[i] for i in order], fontsize=10)
ax.set_xticks(range(1, 11)); ax.set_xlabel("Priority rank   (1 = highest priority)", fontsize=10)
ax.set_xlim(0.4, 10.6); ax.grid(axis="x", color="#E5E5E5", lw=0.6, zorder=0)
ax.set_title("From damage-only to integrated CRISP priority", fontsize=12)
from matplotlib.lines import Line2D
ax.legend(handles=[
    Line2D([0],[0], marker="o", color="none", markerfacecolor="white", markeredgecolor="#555", label="Damage-only rank", markersize=8),
    Line2D([0],[0], marker="o", color="none", markerfacecolor="#444", markeredgecolor="black", label="Integrated CRISP rank", markersize=8),
    Line2D([0],[0], color="#C0392B", lw=2, label="Rises in priority (flood/context)"),
    Line2D([0],[0], color="#2E6DA4", lw=2, label="Falls (high adaptive capacity)")],
    loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=8.5, frameon=False)
for s in ax.spines.values(): s.set_color("#888")
plt.tight_layout(rect=(0, 0.06, 1, 1)); fig.savefig(f"{OUT}/Fig_ranking_shift_final.png", dpi=300, bbox_inches="tight"); plt.close(fig)
print("ranking shift saved")

# ---------------- 2. SDG heatmap v3 (grouped table style) ----------------
plt.rcParams["font.family"] = "Liberation Serif"   # Times-like, as in the example
H = ref.copy().set_index("Zone")
nn = lambda c: (H[c]-H[c].min())/(H[c].max()-H[c].min())
fav = pd.DataFrame(index=H.index)
fav["Socio-digital\nCapacity"] = nn("SocioDigital_SDG4_9")
fav["Housing\nVacancy"] = 1-nn("HousingVacancy_SDG11")
fav["Degraded\nLand"] = 1-nn("DegradedLand_SDG15")
fav["Flood\nExposure"] = 1-nn("FloodExposure_SDG11_5")
row_order = ["Centro Urbano","Ravenna Sud","Darsena","Sant'Alberto","Mezzano",
             "Piangipane","Roncalceci","San Pietro in Vincoli","Castiglione","Del Mare"]
fav = fav.loc[row_order]
groups = [("Socio-economic", 0, 1), ("Social", 1, 2), ("Environmental", 2, 4)]
fig = plt.figure(figsize=(9.6, 4.8), dpi=300)
ax = fig.add_axes([0.20, 0.04, 0.62, 0.78])
from matplotlib.colors import LinearSegmentedColormap
exc = LinearSegmentedColormap.from_list("excel3", ["#F8696B", "#FFEB84", "#63BE7B"])
im = ax.imshow(fav.values, cmap=exc, vmin=0, vmax=1, aspect="auto")
for i in range(10):
    for j in range(4):
        ax.text(j, i, f"{fav.values[i,j]:.2f}", ha="center", va="center", fontsize=11)
ax.set_xticks(range(4)); ax.set_xticklabels(fav.columns, fontsize=11)
ax.xaxis.set_ticks_position("top"); ax.tick_params(length=0)
ax.set_yticks(range(10)); ax.set_yticklabels(row_order, fontsize=12)
for sp in ax.spines.values(): sp.set_visible(False)
ax.axhline(-0.5, color="black", lw=2.5); ax.axhline(9.5, color="black", lw=2.5)
ax.axvline(-0.5, color="black", lw=2.5); ax.axvline(3.5, color="black", lw=2.5)
for _, a, b in groups[:-1]:
    ax.axvline(b-0.5, color="black", lw=2.5)
for name, a, b in groups:
    ax.annotate(name, xy=((a+b-1)/2, -0.5), xytext=(0, 34), textcoords="offset points",
                ha="center", va="bottom", fontsize=13)
    ax.plot([a-0.42, b-0.58], [-0.5, -0.5], color="black", lw=2.5,
            transform=ax.transData, clip_on=False, zorder=5)
# stepped legend at right
from matplotlib.colors import BoundaryNorm
cax = fig.add_axes([0.875, 0.18, 0.028, 0.52])
bounds = np.linspace(0, 1, 6)
cmapd = exc.resampled(5)
import matplotlib as mpl
cb = mpl.colorbar.ColorbarBase(cax, cmap=cmapd, norm=BoundaryNorm(bounds, 5),
                               boundaries=bounds, ticks=bounds, spacing="uniform")
cb.ax.set_yticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1"], fontsize=10)
cb.outline.set_edgecolor("black")
cax.text(3.6, 0.5, "Normalized Indicator\nValue (0–1)", rotation=90, va="center", ha="center",
         transform=cax.transAxes, fontsize=11, fontweight="bold")
fig.savefig(f"{OUT}/Fig_SDG_heatmap_v3.png", dpi=300, bbox_inches="tight")
plt.close(fig)
plt.rcParams["font.family"] = "Liberation Sans"
print("heatmap saved")

# ---------------- 3. velocity Monte-Carlo on REFERENCE matrix ----------------
b = pd.read_csv(f"{ROOT}/Uncertainty/_shared_data/buildings_points.csv")
zi = {z:k for k,z in enumerate(zones)}
zidx = b.zone.map(zi).values.astype(int)
VEL = b.VEL_mm_yr.values; Rcl = b.R_class.values.astype(int)
vuln = b.vulnerability.values; dam = b.damage_eur.values
VM = np.zeros((5,5))
for i in range(5):
    for r in range(5):
        m = (b.impact_class.values==i)&(Rcl==r)
        if m.sum(): VM[i,r] = np.median(vuln[m])
value = np.where(vuln>0, np.divide(dam, vuln, out=np.zeros_like(dam), where=vuln>0), np.nan)
for r in range(5):
    med = np.nanmedian(value[(Rcl==r)&np.isfinite(value)]); value[(Rcl==r)&~np.isfinite(value)] = med
value = np.nan_to_num(value, nan=np.nanmedian(value[np.isfinite(value)]))
EDGES = np.array([-7.462,-4.849,-2.994,-1.612]); impact = lambda v: 4-np.digitize(v, EDGES)
rng = np.random.default_rng(7); SIGMA = 1.12; N = 2000
SDG4 = M0[:, :4]
zd0 = np.bincount(zidx, VM[impact(VEL),Rcl]*value, minlength=len(zones))
cl_b = critic_topsis(np.column_stack([SDG4, zd0])); r_b = rank(cl_b)
print("MC baseline matches REFERENCE ranking:", bool((r_b == r0).all()))
SC = np.zeros((N, len(zones))); sp = np.zeros(N)
for k in range(N):
    Vk = VEL + rng.normal(0, SIGMA, VEL.shape)
    zdk = np.bincount(zidx, VM[impact(Vk),Rcl]*value, minlength=len(zones))
    SC[k] = critic_topsis(np.column_stack([SDG4, zdk])); sp[k] = spearmanr(SC[k], cl_b).correlation
R = np.array([rank(SC[k]) for k in range(N)])
top_i = int(np.argmin(r_b))
print(f"MC: Spearman mean {sp.mean():.4f} min {sp.min():.4f}; share rho>=0.99: {(sp>=0.99).mean()*100:.1f}%")
print(f"P({zones[top_i]} stays #1) = {(R[:,top_i]==1).mean()*100:.1f}%")
order = np.argsort(r_b)
fig, ax = plt.subplots(figsize=(8.5, 5), dpi=300)
ax.boxplot([SC[:,i] for i in order], whis=(2.5,97.5), showfliers=False)
ax.set_xticklabels([zones[i] for i in order], rotation=40, ha="right", fontsize=9)
ax.set_ylabel("CRISP score")
ax.set_title(f"CRISP score stability under velocity uncertainty (σ={SIGMA} mm/yr, N={N})", fontsize=11)
plt.tight_layout(); fig.savefig(f"{OUT}/Fig_MC_uncertainty.png", dpi=300); plt.close(fig)
print("MC figure saved")

# ---------------- 4. concordance: new panel (a) + crop old panel (b) ----------------
from PIL import Image
old = Image.open("/tmp/v27src/Fig_validation_concordance.png")
w, h = old.size
right = old.crop((w//2, 0, w, h))
fig, ax = plt.subplots(figsize=(right.width/300*1.0, right.height/300*1.0), dpi=300)
vals = [0.89, 0.82, 0.75, 0.54]
names = ["SAW", "TOPSIS\n(equal w)", "VIKOR", "WASPAS"]
cols = ["#2E6DA4"]*3 + ["#9ED9B5"]
bars = ax.bar(names, vals, color=cols, edgecolor="black", linewidth=0.6, width=0.62)
for bar, v in zip(bars, vals):
    ax.text(bar.get_x()+bar.get_width()/2, v+0.018, f"{v:.2f}", ha="center", fontsize=8.5)
ax.axhline(0.97, color="#C0392B", ls="--", lw=1)
ax.text(2.45, 0.985, "leave-one-out\nmean ρ=0.97", color="#C0392B", fontsize=7.2, ha="left", va="bottom")
ax.set_ylim(0, 1.12); ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
ax.set_ylabel("Spearman ρ vs CRITIC–TOPSIS ranking", fontsize=8)
ax.set_title("(a) Convergent validity across MCDM methods", fontsize=9)
ax.tick_params(labelsize=8)
for s in ["top","right"]: ax.spines[s].set_visible(False)
plt.tight_layout(pad=0.5)
fig.savefig(f"{OUT}/_panelA.png", dpi=300); plt.close(fig)
pa = Image.open(f"{OUT}/_panelA.png")
scale = h / pa.height
pa = pa.resize((int(pa.width*scale), h))
combo = Image.new("RGB", (pa.width + right.width, h), "white")
combo.paste(pa, (0, 0)); combo.paste(right, (pa.width, 0))
combo.save(f"{OUT}/Fig_validation_concordance.png")
os.remove(f"{OUT}/_panelA.png")
print("concordance saved")
