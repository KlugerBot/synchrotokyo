# -*- coding: utf-8 -*-
# =============================================================================
# P-pre  —  Recluster stranded in-ward PUDO lockers
# =============================================================================
# Tokyo CBD parcel-delivery study (wards: Chiyoda 千代田区, Chuo 中央区, Minato 港区).
#
# PROBLEM (see docs/researchbaseidea.md, Part B, P-pre):
#   PUDO lockers that sit PHYSICALLY INSIDE the three study wards but were
#   assigned to outside-CBD demand clusters get flagged
#   `cbd_demand_mapping_active = False` and become unusable. The downstream
#   RL4CO code forbids correcting this (`NO_REASSIGNMENT` policy), so those
#   lockers are stranded.
#
# FIX (this script — a geographic reassignment / reclustering pass):
#   Take every PUDO whose coordinates fall inside Chiyoda / Chuo / Minato and
#   recluster THOSE lockers into fresh in-CBD clusters (xmeans -> FCM). Every
#   in-ward PUDO is therefore guaranteed to land in an active in-CBD cluster;
#   none is left stranded / NO_REASSIGNMENT. The two cluster files are then
#   OVERWRITTEN in place (same filenames the RL4CO code reads):
#       2. PUDOClustersCentersRev.csv
#       2. PUDOClustersGroupingListRev.csv
#
# WHY RECLUSTER RATHER THAN JUST FLIP A FLAG:
#   The old files map each in-ward PUDO to whatever (often out-of-CBD) cluster
#   it was originally joined to. Simply flipping `cbd_demand_mapping_active`
#   would leave those PUDOs pointing at clusters whose demand lives outside the
#   CBD. Re-running the SAME xmeans+FCM pipeline but restricted to the three
#   study wards yields clusters whose members AND centres are all inside the
#   CBD, which is what the simulation needs for active PUDO service.
#
# RUNTIME: Google Colab. Mounts Google Drive, reads/writes under 3.DataForParcels/.
#          This script is NOT meant to run in the sandbox — it needs the Drive
#          mount and the user's private data.
# =============================================================================

# --- Colab setup -------------------------------------------------------------
# Mount Google Drive so the Drive paths below resolve. (Harmless to re-run.)
try:
    from google.colab import drive  # type: ignore
    drive.mount("/content/drive", force_remount=False)
except Exception as _e:  # not on Colab (e.g. local test) — skip the mount
    print(f"[info] Drive mount skipped ({_e!r}); assuming paths already exist.")

# Install deps on Colab if missing (comment out if your runtime already has them).
# !pip -q install pyclustering scikit-fuzzy geopandas shapely pyproj fiona

import warnings
import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

# scikit-fuzzy — fuzzy c-means
import skfuzzy as fuzz

# pyclustering — xmeans to pick the number of clusters k
from pyclustering.cluster.xmeans import xmeans
from pyclustering.cluster.center_initializer import kmeans_plusplus_initializer

# -----------------------------------------------------------------------------
# NumPy >= 2.0 compatibility patch for pyclustering.
# pyclustering still references the removed `np.warnings` alias; re-attach it.
# -----------------------------------------------------------------------------
if not hasattr(np, "warnings"):
    np.warnings = warnings  # type: ignore[attr-defined]

# =============================================================================
# CONFIGURATION  —  fill in (GOOGLE DRIVE MOUNTPOINT) with your Drive path,
# e.g. "/content/drive/MyDrive/<your folders>"
# =============================================================================
MOUNT = ".....(GOOGLE DRIVE MOUNTPOINT)....."  # <-- EDIT THIS

# Input PUDO master (Excel), sheet "PUDO".
excel_path = f"{MOUNT}/3.DataForParcels/0. AllCompoundedData.xlsx"
sheet_name = "PUDO"

# Tokyo 23-ward administrative boundary shapefile (MLIT N03).
# Keep this alongside the data, or point at wherever you unzipped N03.
boundary_shp = f"{MOUNT}/3.DataForParcels/N03-20250101_13.shp"

# OUTPUT — OVERWRITE the exact filenames the RL4CO code already reads.
output_centers = f"{MOUNT}/3.DataForParcels/2. PUDOClustersCentersRev.csv"
output_assign  = f"{MOUNT}/3.DataForParcels/2. PUDOClustersGroupingListRev.csv"

# The three CBD study wards (N03_004 field, Japanese names).
STUDY_WARDS = ["千代田区", "中央区", "港区"]

# --- Clustering hyper-parameters (kept identical to the reference pipeline) ---
random_seed        = 42
fcm_m              = 2.0      # fuzziness exponent
fcm_error          = 1e-5     # convergence tolerance
fcm_maxiter        = 1700     # max FCM iterations
fcm_runs           = 5        # FCM restarts; keep the run with the best FPC
target_cluster_size = 10      # desired avg PUDOs per cluster -> seeds kmax
kmax_base          = 30       # hard ceiling on k for xmeans

np.random.seed(random_seed)

# Column names in the PUDO sheet. Adjust if your sheet uses different headers.
# The script auto-detects common lon/lat spellings below, but set these if the
# auto-detection picks the wrong columns.
PUDO_ID_COL  = None          # e.g. "PUDO_ID"; None -> use the row index
LON_CANDIDATES = ["lon", "lng", "longitude", "Longitude", "経度", "X", "x"]
LAT_CANDIDATES = ["lat", "latitude", "Latitude", "緯度", "Y", "y"]


# =============================================================================
# HELPERS
# =============================================================================
def _find_col(df, candidates, kind):
    """Return the first column in `df` matching any candidate (case-insensitive)."""
    lower = {c.lower(): c for c in df.columns}
    for cand in candidates:
        if cand in df.columns:
            return cand
        if cand.lower() in lower:
            return lower[cand.lower()]
    raise KeyError(
        f"Could not find a {kind} column. Tried {candidates}. "
        f"Columns present: {list(df.columns)}"
    )


def pick_k_with_xmeans(points_norm, kmax):
    """Use xmeans (k-means++ seeding) to choose the number of clusters k."""
    # Seed with 2 centres and let xmeans grow up to kmax.
    initial = kmeans_plusplus_initializer(
        points_norm, 2, random_state=random_seed
    ).initialize()
    xm = xmeans(points_norm, initial_centers=initial, kmax=kmax, ccore=True)
    xm.process()
    clusters = xm.get_clusters()
    k = max(1, len(clusters))
    return k


def run_fcm(points_norm, k):
    """Run FCM `fcm_runs` times; keep the partition with the highest FPC."""
    best = None  # (fpc, centers_norm, u)
    for r in range(fcm_runs):
        seed_r = random_seed + r
        cntr, u, _u0, _d, _jm, _p, fpc = fuzz.cluster.cmeans(
            data=points_norm.T,       # skfuzzy wants features x samples
            c=k,
            m=fcm_m,
            error=fcm_error,
            maxiter=fcm_maxiter,
            seed=seed_r,
        )
        if best is None or fpc > best[0]:
            best = (fpc, cntr, u)
    return best  # (fpc, centers_norm, membership u [k x n])


# =============================================================================
# 1) LOAD THE TOKYO 23-WARD BOUNDARY AND KEEP ONLY THE THREE STUDY WARDS
# =============================================================================
print("[1/6] Loading ward boundaries ...")
wards = gpd.read_file(boundary_shp)
# N03_004 = municipality/ward name. Dissolve polygons per ward then subset.
wards = wards[wards["N03_004"].isin(STUDY_WARDS)].copy()
if wards.empty:
    raise RuntimeError(
        f"No study-ward polygons found in {boundary_shp} under field N03_004. "
        f"Wanted {STUDY_WARDS}."
    )
# Dissolve multi-part ward polygons into one geometry per ward.
wards = wards.dissolve(by="N03_004", as_index=False)[["N03_004", "geometry"]]
if wards.crs is None:
    wards = wards.set_crs("EPSG:4326")
else:
    wards = wards.to_crs("EPSG:4326")
print(f"      study wards present: {sorted(wards['N03_004'].tolist())}")

# =============================================================================
# 2) LOAD THE PUDO MASTER
# =============================================================================
print("[2/6] Loading PUDO master ...")
pudo = pd.read_excel(excel_path, sheet_name=sheet_name)
pudo = pudo.reset_index(drop=True)

lon_col = _find_col(pudo, LON_CANDIDATES, "longitude")
lat_col = _find_col(pudo, LAT_CANDIDATES, "latitude")
print(f"      using lon='{lon_col}', lat='{lat_col}'  ({len(pudo)} PUDO rows)")

# Stable identifier for each PUDO so assignments are traceable.
if PUDO_ID_COL and PUDO_ID_COL in pudo.columns:
    pudo["PUDO_ID"] = pudo[PUDO_ID_COL].astype(str)
else:
    pudo["PUDO_ID"] = pudo.index.astype(str)

# Drop rows without coordinates.
pudo = pudo.dropna(subset=[lon_col, lat_col]).copy()

# =============================================================================
# 3) SPATIAL JOIN — KEEP ONLY PUDOs PHYSICALLY INSIDE THE THREE STUDY WARDS
#    This is the P-pre selection: the "stranded in-ward" lockers.
# =============================================================================
print("[3/6] Selecting PUDOs inside the three study wards ...")
pudo_gdf = gpd.GeoDataFrame(
    pudo,
    geometry=[Point(xy) for xy in zip(pudo[lon_col], pudo[lat_col])],
    crs="EPSG:4326",
)
inside = gpd.sjoin(pudo_gdf, wards, how="inner", predicate="within")
# sjoin adds the ward name column from `wards` (N03_004) and index_right.
inside = inside.rename(columns={"N03_004": "ward"}).drop(columns=["index_right"])
inside = inside.drop_duplicates(subset=["PUDO_ID"]).reset_index(drop=True)

n_inside = len(inside)
if n_inside == 0:
    raise RuntimeError(
        "No PUDOs fell inside the three study wards — check coordinates / CRS."
    )
print(f"      {n_inside} in-ward PUDOs to recluster "
      f"(these are the ones that were stranded / NO_REASSIGNMENT).")

# =============================================================================
# 4) CLUSTER THE IN-WARD PUDOs  (xmeans picks k, FCM assigns)
# =============================================================================
print("[4/6] Clustering in-ward PUDOs (xmeans -> FCM) ...")
pts = inside[[lon_col, lat_col]].to_numpy(dtype=float)

# Normalize lon/lat to comparable scales before clustering.
mean = pts.mean(axis=0)
std = pts.std(axis=0)
std[std == 0] = 1.0
pts_norm = (pts - mean) / std

# kmax: aim for ~target_cluster_size PUDOs per cluster, capped by kmax_base.
kmax = int(min(kmax_base, max(2, round(n_inside / target_cluster_size))))
k = pick_k_with_xmeans(pts_norm, kmax)
k = max(1, min(k, n_inside))
print(f"      kmax={kmax} -> xmeans chose k={k}")

if k == 1:
    # Degenerate: one cluster holds everything.
    labels = np.zeros(n_inside, dtype=int)
    centers_norm = pts_norm.mean(axis=0, keepdims=True)
    best_fpc = 1.0
else:
    best_fpc, centers_norm, u = run_fcm(pts_norm, k)
    labels = np.argmax(u, axis=0)   # hard assignment: highest membership wins
print(f"      FCM best FPC = {best_fpc:.4f}")

# De-normalize centres back to lon/lat.
centers_lonlat = centers_norm * std + mean

# =============================================================================
# 5) BUILD OUTPUT TABLES
#    Every in-ward PUDO now has an active in-CBD cluster id -> no strandings.
# =============================================================================
print("[5/6] Building output tables ...")

# Cluster id scheme: contiguous 0..k-1. Prefix makes CBD clusters recognisable
# downstream and avoids colliding with any pre-existing (outside-CBD) ids.
def cluster_label(i):
    return f"CBD_{int(i)}"

inside["ClusterID"] = [cluster_label(l) for l in labels]
# Re-affirm the policy fix: these PUDOs are now active and reassignable.
inside["cbd_demand_mapping_active"] = True
inside["reassignment_policy"] = "RECLUSTERED_INCBD"   # was NO_REASSIGNMENT

# --- 5a. Centres table ---
centers_df = pd.DataFrame({
    "ClusterID": [cluster_label(i) for i in range(centers_lonlat.shape[0])],
    "Longitude": centers_lonlat[:, 0],
    "Latitude":  centers_lonlat[:, 1],
})
# Member count per cluster (useful sanity column).
counts = inside["ClusterID"].value_counts().to_dict()
centers_df["MemberCount"] = centers_df["ClusterID"].map(counts).fillna(0).astype(int)

# --- 5b. Grouping / assignment list ---
assign_cols = ["PUDO_ID", "ClusterID", "ward",
               lon_col, lat_col,
               "cbd_demand_mapping_active", "reassignment_policy"]
assign_df = inside[assign_cols].rename(
    columns={lon_col: "Longitude", lat_col: "Latitude"}
).sort_values(["ClusterID", "PUDO_ID"]).reset_index(drop=True)

# =============================================================================
# 6) OVERWRITE THE CLUSTER FILES (utf-8-sig so Excel reads Japanese correctly)
# =============================================================================
print("[6/6] Writing cluster files (overwriting existing) ...")
centers_df.to_csv(output_centers, index=False, encoding="utf-8-sig")
assign_df.to_csv(output_assign,  index=False, encoding="utf-8-sig")

print("\n=== P-pre reclustering complete ===")
print(f"  in-ward PUDOs reclustered : {n_inside}")
print(f"  clusters created (k)      : {k}")
print(f"  centres written           : {output_centers}")
print(f"  assignments written       : {output_assign}")
print(f"  stranded / NO_REASSIGNMENT : 0  (all in-ward PUDOs now active in-CBD)")
# Per-ward breakdown so you can confirm all three wards are covered.
print("\n  per-ward PUDO counts:")
print(assign_df["ward"].value_counts().to_string())
