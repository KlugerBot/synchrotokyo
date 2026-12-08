# -*- coding: utf-8 -*-
# =============================================================================
# P-pre (CBD rebuild)  —  three-ward clustering + OD rebuild, then P0
# =============================================================================
# Tokyo CBD parcel-delivery study (wards: Chiyoda 千代田区, Chuo 中央区, Minato 港区).
#
# Based on docs/1. CodeTruckScenarioREV1.ipynb (the sample code):
#   Cell 13 "PUDO CLUSTERING (DESTINATION)"   -> Section 3 below
#   Cell 16 "OFFICE CLUSTERING" (CENTRAL arm) -> Section 4 below
#   Cell 40 "EACH COMPANY OD PAIRS"           -> Sections 5-8 below
#
# Changes from the sample, and only these:
#   1. Paths point at Google Drive, using the same layout RL4COCode.txt reads
#      (ROOT = /content/drive/MyDrive/PhDStage1Colab, data in "3. DataForParcels").
#   2. Offices and PUDOs are clipped to the THREE CBD wards, not all 23 wards.
#      Offices therefore only need the sample's CENTRAL branch; there is no OUTER.
#   3. The OD is scaled to the P0 figures (daily: Yamato 496,326 / Sagawa
#      271,589 / JP Post 234,020 = 1,001,935) instead of the Tokyo-wide totals.
#   4. Safety checks the sample did not need at 23-ward scale:
#      - a cluster centre that falls outside the three wards (e.g. in the bay)
#        is moved to its closest member point, so RL4CO's cbd_filter_od keeps
#        every OD;
#      - clusters that FCM leaves empty are dropped and IDs renumbered 0..k-1;
#      - existing Drive files are backed up before they are overwritten.
#
# Outputs (same filenames and columns RL4COCode.txt already reads):
#   3. DataForParcels/2. OfficeClustersCentersRev.csv
#   3. DataForParcels/2. OfficeClustersGroupingListRev.csv
#   3. DataForParcels/2. PUDOClustersCentersRev.csv
#   3. DataForParcels/2. PUDOClustersGroupingListRev.csv
#   3. DataForParcels/3. ODWithPopulationDensityRev.csv
#   3. DataForParcels/3. ODWithPopulationDensityRev{Yamato,Sagawa,JPPost}.csv
#
# After running: re-run RL4CO Setup -> Step 1 (the PUDO grouping list is a
# Step 1 input) -> Step 2A (P0). Step 2A should then report 0 excluded ODs and
# retained parcels of 496,326 / 271,589 / 234,020 per day.
#
# RUNTIME: Google Colab with Drive mounted. Not runnable without your data.
# =============================================================================

# %% ---------------------------------------------------------------------------
# 0. Colab setup
# -----------------------------------------------------------------------------
try:
    from google.colab import drive  # type: ignore
    drive.mount("/content/drive", force_remount=False)  # same mountpoint as RL4CO
except Exception as _e:  # not on Colab: assume the paths already exist
    print(f"[INFO] Drive mount skipped ({_e!r}); assuming paths already exist.")

# !pip -q install pyclustering scikit-fuzzy geopandas shapely openpyxl

import math
import random
import shutil
import warnings
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point
from pyclustering.cluster.xmeans import xmeans, kmeans_plusplus_initializer
import skfuzzy as fuzz

# Same patch as the sample: pyclustering still calls np.warnings (removed in NumPy 2).
if not hasattr(np, "warnings"):
    np.warnings = warnings
    print("[PATCH] Attached python 'warnings' module to 'numpy.warnings' for pyclustering.")

# %% ---------------------------------------------------------------------------
# 1. CONFIG
# -----------------------------------------------------------------------------
DRIVE_MOUNTPOINT = Path("/content/drive")                     # RL4COCode.txt line 91
ROOT = DRIVE_MOUNTPOINT / "MyDrive" / "PhDStage1Colab"        # project root on Drive
DATA_DIR = ROOT / "3. DataForParcels"                         # RL4CO DATA_DIR
BOUNDARY_PATH = ROOT / "0. TokyoBoundary" / "N03-20250101_13.shp"  # RL4CO boundary file

ALL_DATA_FILENAME = "0. AllCompoundedData.xlsx"   # sample's excel_path filename
ALL_DATA_PATH = None                              # set explicitly if auto-search fails

# Output filenames: identical to what the sample writes and RL4CO reads.
OFFICE_CENTERS_OUT = DATA_DIR / "2. OfficeClustersCentersRev.csv"
OFFICE_ASSIGN_OUT  = DATA_DIR / "2. OfficeClustersGroupingListRev.csv"
PUDO_CENTERS_OUT   = DATA_DIR / "2. PUDOClustersCentersRev.csv"
PUDO_ASSIGN_OUT    = DATA_DIR / "2. PUDOClustersGroupingListRev.csv"
OD_OUT             = DATA_DIR / "3. ODWithPopulationDensityRev.csv"
YAMATO_OUT         = DATA_DIR / "3. ODWithPopulationDensityRevYamato.csv"
SAGAWA_OUT         = DATA_DIR / "3. ODWithPopulationDensityRevSagawa.csv"
JPPOST_OUT         = DATA_DIR / "3. ODWithPopulationDensityRevJPPost.csv"

# The three CBD wards, same list and order as RL4CO TOKYO_3WARDS_NAMES.
CBD_WARDS = ["千代田区", "港区", "中央区"]
WARD_COL_SHP = "N03_004"            # ward-name column in the N03 shapefile

# Sheets and columns, as in the sample.
OFFICE_SHEET = "Offices"
PUDO_SHEET = "PUDO"
addr_col = "Address"
ward_col_xl = "Ward"
pop_sheet_name = "TokyoPref"        # destination (PUDO) weight
pop_dens_col_xl = "PopulationDensity"
work_sheet_name = "TokyoPrefWork"   # origin (office) weight
work_dens_col_xl = "PopulationDensity"

OFFC_PREFIX = "OFFC_"               # office node prefix (sample + RL4CO clean_cluster)
HH_PREFIX = "HH_"                   # PUDO node prefix (sample + RL4CO clean_cluster)

# Clustering parameters, unchanged from the sample.
random_seed = 42
fcm_m = 2.0                 # fuzziness
fcm_error = 1e-5
fcm_maxiter = 1700
fcm_runs = 5                # FCM restarts; keep best FPC
target_cluster_size = 10    # PUDO: avg points per cluster (cell 13)
kmax_base = 30              # PUDO: X-means base max-k (cell 13)
kmax_central_base = 30      # Office: X-means max-k, CENTRAL arm (cell 16)
k_min_central = 5           # Office: minimum CENTRAL clusters (cell 16)

# P0 parcel demand (docs/researchbaseidea.md Part A), DAILY figures.
DAYS_PER_YEAR = 365.0
DAILY_TARGET = {"yamato": 496_326, "sagawa": 271_589, "jppost": 234_020}
DAILY_TOTAL = sum(DAILY_TARGET.values())                       # 1,001,935
ANNUAL_TARGET = {k: v * DAYS_PER_YEAR for k, v in DAILY_TARGET.items()}
TOTAL_CBD_PARCELS = DAILY_TOTAL * DAYS_PER_YEAR                # annual, like the sample
YAMATO_SHARE = DAILY_TARGET["yamato"] / DAILY_TOTAL
SAGAWA_SHARE = DAILY_TARGET["sagawa"] / DAILY_TOTAL
JPOST_SHARE = DAILY_TARGET["jppost"] / DAILY_TOTAL

BACKUP_EXISTING = True      # copy current Drive files aside before overwriting

np.random.seed(random_seed)
random.seed(random_seed)

print(f"[INFO] CBD daily parcels (P0): {DAILY_TOTAL:,} | annual: {TOTAL_CBD_PARCELS:,.0f}")
print(f"[INFO] Shares  Yamato {YAMATO_SHARE:.4f} | Sagawa {SAGAWA_SHARE:.4f} | JP Post {JPOST_SHARE:.4f}")


def resolve_all_data_path():
    """Find 0. AllCompoundedData.xlsx on Drive (DATA_DIR, then ROOT, then a search)."""
    if ALL_DATA_PATH is not None:
        path = Path(ALL_DATA_PATH)
        if not path.is_file():
            raise FileNotFoundError(f"ALL_DATA_PATH does not exist: {path}")
        return path
    for candidate in (DATA_DIR / ALL_DATA_FILENAME, ROOT / ALL_DATA_FILENAME):
        if candidate.is_file():
            return candidate
    found = sorted(ROOT.rglob(ALL_DATA_FILENAME))
    if len(found) == 1:
        return found[0]
    raise FileNotFoundError(
        f"Could not resolve '{ALL_DATA_FILENAME}' under {ROOT} (matches: {found}). "
        "Set ALL_DATA_PATH explicitly."
    )


for required in (DATA_DIR, BOUNDARY_PATH):
    if not Path(required).exists():
        raise FileNotFoundError(f"Required Drive path not found: {required}")
excel_path = resolve_all_data_path()
print(f"[INFO] Source workbook: {excel_path}")


# %% ---------------------------------------------------------------------------
# 2. Back up existing outputs, load the three-ward boundary
# -----------------------------------------------------------------------------
OUTPUT_FILES = [OFFICE_CENTERS_OUT, OFFICE_ASSIGN_OUT, PUDO_CENTERS_OUT, PUDO_ASSIGN_OUT,
                OD_OUT, YAMATO_OUT, SAGAWA_OUT, JPPOST_OUT]

if BACKUP_EXISTING:
    existing = [p for p in OUTPUT_FILES if p.is_file()]
    if existing:
        backup_dir = DATA_DIR / f"_backup_before_cbd_rebuild_{datetime.now():%Y%m%d_%H%M%S}"
        backup_dir.mkdir(parents=True, exist_ok=False)
        for p in existing:
            shutil.copy2(p, backup_dir / p.name)          # keeps the Tokyo-wide originals
        print(f"[BACKUP] {len(existing)} existing files copied to {backup_dir}")

gdf = gpd.read_file(BOUNDARY_PATH)
gdf_cbd = gdf[gdf[WARD_COL_SHP].isin(CBD_WARDS)].copy()  # three wards only
if gdf_cbd.crs is not None and gdf_cbd.crs.to_epsg() != 4326:
    gdf_cbd = gdf_cbd.to_crs(epsg=4326)
missing_wards = sorted(set(CBD_WARDS) - set(gdf_cbd[WARD_COL_SHP]))
if missing_wards:
    raise ValueError(f"[ERROR] Boundary file lacks CBD wards: {missing_wards}")
gdf_cbd = gdf_cbd[[WARD_COL_SHP, "geometry"]].reset_index(drop=True)
print(f"[INFO] Boundary polygons for CBD wards: {len(gdf_cbd)}")


def clip_to_cbd(df_points, label):
    """Same clip as the sample (sjoin 'within'), but against the three CBD wards."""
    df_points = df_points.copy()
    df_points["Latitude"] = pd.to_numeric(df_points["Latitude"], errors="coerce")
    df_points["Longitude"] = pd.to_numeric(df_points["Longitude"], errors="coerce")
    df_points = df_points.dropna(subset=["Latitude", "Longitude"]).reset_index(drop=True)
    print(f"[INFO] Loaded {len(df_points)} {label} points (before CBD clip).")
    pts = gpd.GeoDataFrame(
        df_points,
        geometry=[Point(xy) for xy in zip(df_points["Longitude"], df_points["Latitude"])],
        crs="EPSG:4326",
    )
    inside = gpd.sjoin(pts, gdf_cbd, how="inner", predicate="within")
    out = pd.DataFrame(inside.drop(columns="geometry")).reset_index(drop=True)
    out = out.rename(columns={WARD_COL_SHP: "WardName"})  # as in sample cell 13
    print(f"[INFO] {label} in CBD wards (after clip): {len(out)}")
    print(out["WardName"].value_counts().to_string())
    if len(out) < 2:
        raise ValueError(f"[ERROR] Need at least 2 {label} points in the CBD for clustering.")
    return out


def ward_of_point(lon, lat):
    """Return the CBD ward containing (lon, lat), or '' if outside all three."""
    hits = gdf_cbd[gdf_cbd.contains(Point(lon, lat))]
    return hits[WARD_COL_SHP].iloc[0] if len(hits) else ""


def run_fcm(X_norm, k, seed_base=0):
    """FCM with fixed k, best of fcm_runs by FPC (sample cells 13/16)."""
    best_fpc, best_cntr_norm, best_u = -np.inf, None, None
    data = X_norm.T  # (features, samples)
    for run in range(fcm_runs):
        cntr, u, u0, d, jm, p, fpc = fuzz.cluster.cmeans(
            data=data, c=k, m=fcm_m, error=fcm_error, maxiter=fcm_maxiter,
            init=None, seed=seed_base + run,
        )
        print(f"[INFO]   FCM run {run+1}/{fcm_runs} (k={k}) → FPC = {fpc:.6f}")
        if fpc > best_fpc:
            best_fpc, best_cntr_norm, best_u = fpc, cntr.copy(), u.copy()
    print(f"[INFO] Best FCM FPC (k={k}) = {best_fpc:.6f}")
    return best_cntr_norm, best_u


def finalise_clusters(df_points, centers_lonlat, labels, label):
    """Drop empty clusters, renumber 0..k-1, keep every centre inside the CBD wards."""
    df_points = df_points.copy()
    used = sorted(set(int(x) for x in labels))
    if len(used) < len(centers_lonlat):
        print(f"[WARN] [{label}] {len(centers_lonlat) - len(used)} empty FCM clusters dropped.")
    remap = {old: new for new, old in enumerate(used)}
    df_points["ClusterID"] = [remap[int(x)] for x in labels]

    rows = []
    for old in used:
        lon, lat = centers_lonlat[old]
        new = remap[old]
        if not ward_of_point(lon, lat):
            # Centre outside the three wards: snap to the closest member point.
            members = df_points[df_points["ClusterID"] == new]
            d2 = (members["Longitude"] - lon) ** 2 + (members["Latitude"] - lat) ** 2
            nearest = members.loc[d2.idxmin()]
            print(f"[WARN] [{label}] cluster {new} centre ({lat:.6f}, {lon:.6f}) is outside "
                  f"the CBD wards; moved to member ({nearest['Latitude']:.6f}, {nearest['Longitude']:.6f}).")
            lon, lat = float(nearest["Longitude"]), float(nearest["Latitude"])
        rows.append({"Longitude": lon, "Latitude": lat, "ClusterID": new})
    centers_df = pd.DataFrame(rows, columns=["Longitude", "Latitude", "ClusterID"])  # sample column order
    centers_df["CentreWard"] = [ward_of_point(x, y) for x, y in zip(centers_df.Longitude, centers_df.Latitude)]
    if centers_df["CentreWard"].eq("").any():
        raise ValueError(f"[ERROR] [{label}] a cluster centre is still outside the CBD wards.")
    return df_points, centers_df


# %% ---------------------------------------------------------------------------
# 3. PUDO CLUSTERING (DESTINATION) — sample cell 13, three wards
# -----------------------------------------------------------------------------
np.random.seed(random_seed)
df_pudo = clip_to_cbd(pd.read_excel(excel_path, sheet_name=PUDO_SHEET), "PUDO")
n_samples = len(df_pudo)

X = df_pudo[["Longitude", "Latitude"]].values
X_mean = X.mean(axis=0)
X_std = X.std(axis=0)
X_std[X_std == 0] = 1.0
X_norm = (X - X_mean) / X_std

k_desired = int(np.ceil(n_samples / target_cluster_size))   # ~10 PUDOs per cluster
k_desired = max(2, k_desired)
k_desired = min(k_desired, n_samples)
k_init = min(k_desired, max(2, n_samples))
kmax = max(kmax_base, k_desired * 2)
print(f"[INFO] PUDO count: {n_samples}, target ~{target_cluster_size} per cluster → k_desired = {k_desired}")
print(f"[INFO] Using X-means init k = {k_init}, kmax = {kmax}")

initial_centers = kmeans_plusplus_initializer(X_norm, k_init).initialize()
xm = xmeans(X_norm.tolist(), initial_centers, kmax=kmax)
xm.process()
k_x = len(xm.get_centers())
print(f"[INFO] X-means found k_x = {k_x} clusters.")

k_final = min(max(k_x, k_desired), n_samples)
print(f"[INFO] Final k used for FCM = {k_final}")
cntr_norm, u = run_fcm(X_norm, k_final, seed_base=random_seed)
pudo_centers_raw = cntr_norm * X_std + X_mean                # back to lon/lat
pudo_labels = np.argmax(u, axis=0)                           # hard labels

pudo_assign, pudo_centers = finalise_clusters(df_pudo, pudo_centers_raw, pudo_labels, "PUDO")
pudo_centers[["Longitude", "Latitude", "ClusterID"]].to_csv(PUDO_CENTERS_OUT, index=False, encoding="utf-8-sig")
pudo_assign.to_csv(PUDO_ASSIGN_OUT, index=False, encoding="utf-8-sig")
print(f"[DONE] PUDO cluster centers saved → {PUDO_CENTERS_OUT} ({len(pudo_centers)} clusters)")
print(f"[DONE] PUDO assignments saved → {PUDO_ASSIGN_OUT} ({len(pudo_assign)} PUDOs)")


# %% ---------------------------------------------------------------------------
# 4. OFFICE CLUSTERING — sample cell 16, CENTRAL arm only (three wards)
# -----------------------------------------------------------------------------
np.random.seed(random_seed)
df_office = clip_to_cbd(pd.read_excel(excel_path, sheet_name=OFFICE_SHEET), "Office")
if addr_col not in df_office.columns:
    raise ValueError(f"[ERROR] '{addr_col}' column not found in {OFFICE_SHEET} sheet.")
df_office[addr_col] = df_office[addr_col].astype(str)

Xc = df_office[["Longitude", "Latitude"]].values
Xc_mean = Xc.mean(axis=0)
Xc_std = Xc.std(axis=0)
Xc_std[Xc_std == 0] = 1.0
Xc_norm = (Xc - Xc_mean) / Xc_std

print("[INFO] Running X-means on CBD offices…")
initial_centers_c = kmeans_plusplus_initializer(Xc_norm, 2).initialize()
xm_c = xmeans(Xc_norm.tolist(), initial_centers_c, kmax=kmax_central_base)
xm_c.process()
k_x_central = len(xm_c.get_centers())
print(f"[INFO] X-means (central) found k_x_central = {k_x_central} clusters.")

k_central = min(max(k_x_central, k_min_central), len(df_office))   # enforce minimum k
print(f"[INFO] Final k_central used for FCM = {k_central}")
cntr_norm_c, u_c = run_fcm(Xc_norm, k_central, seed_base=random_seed)
office_centers_raw = cntr_norm_c * Xc_std + Xc_mean
office_labels = np.argmax(u_c, axis=0)

office_assign, office_centers = finalise_clusters(df_office, office_centers_raw, office_labels, "OFFICE")
office_centers[["Longitude", "Latitude", "ClusterID"]].to_csv(OFFICE_CENTERS_OUT, index=False, encoding="utf-8-sig")
office_assign.to_csv(OFFICE_ASSIGN_OUT, index=False, encoding="utf-8-sig")
print(f"[DONE] Office cluster centers saved → {OFFICE_CENTERS_OUT} ({len(office_centers)} clusters)")
print(f"[DONE] Office assignments saved → {OFFICE_ASSIGN_OUT} ({len(office_assign)} offices)")


# %% ---------------------------------------------------------------------------
# 5. Density weights — sample cell 40 helpers
# -----------------------------------------------------------------------------
def detect_ward_from_address(addr: str):
    addr = str(addr)
    for w in CBD_WARDS:
        if w in addr:
            return w
    return None


def load_and_normalize_density(path, sheet, ward_col, dens_col):
    """Min-max normalise over the whole sheet (all wards), exactly as the sample."""
    df = pd.read_excel(path, sheet_name=sheet)
    if ward_col not in df.columns or dens_col not in df.columns:
        raise ValueError(f"[ERROR] '{ward_col}' or '{dens_col}' not found in sheet '{sheet}'.")
    out = df[[ward_col, dens_col]].copy()
    out[dens_col] = pd.to_numeric(out[dens_col], errors="coerce")
    out = out.dropna(subset=[ward_col, dens_col])
    vmin, vmax = out[dens_col].min(), out[dens_col].max()
    if pd.isna(vmin) or pd.isna(vmax):
        raise ValueError(f"[ERROR] Invalid density range in '{sheet}' (min/max are NaN).")
    if vmax == vmin:
        out["DensityNorm"] = 0.0
    else:
        out["DensityNorm"] = ((out[dens_col] - vmin) / (vmax - vmin)).clip(0.0, 1.0)
    return dict(zip(out[ward_col], out["DensityNorm"])), vmin, vmax, out


def compute_weights(df, label, norm_dict):
    """Weight = 0.5 + 0.5 * normalised density of the point's ward (sample)."""
    df = df.copy()
    df[addr_col] = df[addr_col].astype(str)
    df["WardDetected"] = df[addr_col].apply(detect_ward_from_address)
    # Every point is already inside a CBD ward, so use the spatial ward when the
    # address has no ward name (the sample fell back to Weight=1.0 here).
    n_fill = int(df["WardDetected"].isna().sum())
    if n_fill:
        print(f"[WARN] [{label}] {n_fill} rows had no ward in Address; using spatial WardName.")
        df["WardDetected"] = df["WardDetected"].fillna(df["WardName"])

    def _get_weight(ward):
        dens_norm = norm_dict.get(ward, np.nan)
        return np.nan if pd.isna(dens_norm) else 0.5 + 0.5 * dens_norm   # [0,1] → [0.5,1]

    df["Weight_raw"] = df["WardDetected"].apply(_get_weight)
    n_missing = int(df["Weight_raw"].isna().sum())
    if n_missing:
        print(f"[WARN] [{label}] {n_missing} rows missing density weight; using Weight=1.0")
    df["Weight"] = df["Weight_raw"].fillna(1.0)
    return df


for name, df_chk in [("OFFICE", office_assign), ("PUDO", pudo_assign)]:
    if addr_col not in df_chk.columns:
        raise ValueError(f"[ERROR] '{addr_col}' not found in {name} assignment table.")

ward_to_pop_norm, pop_min, pop_max, _ = load_and_normalize_density(
    excel_path, pop_sheet_name, ward_col_xl, pop_dens_col_xl)
ward_to_work_norm, work_min, work_max, _ = load_and_normalize_density(
    excel_path, work_sheet_name, ward_col_xl, work_dens_col_xl)
print(f"[INFO] Population density normalization: min={pop_min}, max={pop_max}")
print(f"[INFO] Worker density normalization: min={work_min}, max={work_max}")

office_w = compute_weights(office_assign, "OFFICE (WORKER)", ward_to_work_norm)
pudo_w = compute_weights(pudo_assign, "PUDO (POP)", ward_to_pop_norm)


# %% ---------------------------------------------------------------------------
# 6. Cluster masses and OD commodities — sample cell 40, steps 4-5
# -----------------------------------------------------------------------------
cluster_mass_office = (office_w.groupby("ClusterID")["Weight"].sum().reset_index()
                       .rename(columns={"Weight": "ClusterMassOffice"}))
cluster_mass_pudo = (pudo_w.groupby("ClusterID")["Weight"].sum().reset_index()
                     .rename(columns={"Weight": "ClusterMassPUDO"}))
print(f"[INFO] #origin clusters (office): {len(cluster_mass_office)}")
print(f"[INFO] #dest clusters   (PUDO)  : {len(cluster_mass_pudo)}")

nodes_office = cluster_mass_office.rename(columns={"ClusterID": "cluster_id", "ClusterMassOffice": "mass"})
nodes_office["node_type"] = "office"
nodes_office["node_id"] = OFFC_PREFIX + nodes_office["cluster_id"].astype(str)
nodes_pudo = cluster_mass_pudo.rename(columns={"ClusterID": "cluster_id", "ClusterMassPUDO": "mass"})
nodes_pudo["node_type"] = "pudo"
nodes_pudo["node_id"] = HH_PREFIX + nodes_pudo["cluster_id"].astype(str)
nodes_all = pd.concat([nodes_office[["node_id", "node_type", "mass"]],
                       nodes_pudo[["node_id", "node_type", "mass"]]], ignore_index=True)
print(f"[INFO] Total OD nodes (office + HH): {len(nodes_all)}")

rows = []
k_id = 0
node_id = nodes_all["node_id"].values
node_type = nodes_all["node_type"].values
mass = nodes_all["mass"].values.astype(float)
N = len(nodes_all)
for i in range(N):
    for j in range(N):
        if (node_id[i] == node_id[j]) and (node_type[i] == node_type[j]):
            continue                                   # skip self-pairs only (sample)
        d_ij = mass[i] * mass[j]                       # gravity-free mass product (sample)
        if d_ij <= 0:
            continue
        rows.append({"k_id": k_id, "origin_cluster": node_id[i], "origin_type": node_type[i],
                     "destination_cluster": node_id[j], "destination_type": node_type[j],
                     "demand": float(d_ij)})
        k_id += 1
od_df = pd.DataFrame(rows)
print(f"[INFO] Built {len(od_df)} OD commodities (rows in K).")


# %% ---------------------------------------------------------------------------
# 7. Scale to P0 parcel volume (annual), then daily — sample cell 40, steps 6-7
# -----------------------------------------------------------------------------
D_raw = float(od_df["demand"].sum())
if D_raw <= 0:
    raise ValueError("[ERROR] Sum of synthetic 'demand' <= 0, cannot scale.")
theta = TOTAL_CBD_PARCELS / D_raw
print(f"[INFO] Sum of synthetic demand D_raw = {D_raw:.4f}")
print(f"[INFO] Scaling factor theta = {theta:.10f}")

od_df["parcels_total"] = od_df["demand"] * theta
od_df["parcels_yamato"] = od_df["parcels_total"] * YAMATO_SHARE
od_df["parcels_sagawa"] = od_df["parcels_total"] * SAGAWA_SHARE
od_df["parcels_jppost"] = od_df["parcels_total"] * JPOST_SHARE
od_df["daily_parcels_total"] = od_df["parcels_total"] / DAYS_PER_YEAR
od_df["daily_parcels_yamato"] = od_df["parcels_yamato"] / DAYS_PER_YEAR
od_df["daily_parcels_sagawa"] = od_df["parcels_sagawa"] / DAYS_PER_YEAR
od_df["daily_parcels_jppost"] = od_df["parcels_jppost"] / DAYS_PER_YEAR

checks = {"daily_parcels_total": DAILY_TOTAL, "daily_parcels_yamato": DAILY_TARGET["yamato"],
          "daily_parcels_sagawa": DAILY_TARGET["sagawa"], "daily_parcels_jppost": DAILY_TARGET["jppost"]}
print("[INFO] Daily totals vs P0 targets:")
for col, target in checks.items():
    got = float(od_df[col].sum())
    print(f"  {col:22s} {got:>14,.2f}  target {target:>10,}")
    if not np.isclose(got, target, rtol=0, atol=0.01):
        raise ValueError(f"[ERROR] {col} = {got:,.4f} does not match P0 target {target:,}")

# Per-ward split (not forced; reported so it can be compared with Part A).
centre_ward = {OFFC_PREFIX + str(c): w for c, w in zip(office_centers.ClusterID, office_centers.CentreWard)}
centre_ward.update({HH_PREFIX + str(c): w for c, w in zip(pudo_centers.ClusterID, pudo_centers.CentreWard)})
od_df["_origin_ward"] = od_df["origin_cluster"].map(centre_ward)
od_df["_destination_ward"] = od_df["destination_cluster"].map(centre_ward)
print("[INFO] Daily parcels by ORIGIN ward:")
print(od_df.groupby("_origin_ward")["daily_parcels_total"].sum().round(0).to_string())
print("[INFO] Daily parcels by DESTINATION ward:")
print(od_df.groupby("_destination_ward")["daily_parcels_total"].sum().round(0).to_string())
od_df = od_df.drop(columns=["_origin_ward", "_destination_ward"])


# %% ---------------------------------------------------------------------------
# 8. Save combined OD (RL4CO reads this) + per-company files — sample cell 40, 8-9
# -----------------------------------------------------------------------------
KEEP_COLS = [
    "k_id", "origin_cluster", "origin_type", "destination_cluster", "destination_type",
    "demand", "parcels_total", "parcels_yamato", "parcels_sagawa", "parcels_jppost",
    "daily_parcels_total", "daily_parcels_yamato", "daily_parcels_sagawa", "daily_parcels_jppost",
]
od_df[KEEP_COLS].to_csv(OD_OUT, index=False, encoding="utf-8-sig")
print(f"[DONE] Combined OD saved → {OD_OUT}")


def save_company_same_format(df, out_path, company):
    df_c = df.copy()
    df_c["parcels_total"] = df_c[f"parcels_{company}"]              # totals overwritten
    df_c["daily_parcels_total"] = df_c[f"daily_parcels_{company}"]
    df_c[KEEP_COLS].to_csv(out_path, index=False, encoding="utf-8-sig")
    print(f"[DONE] {company} OD saved → {out_path} "
          f"(daily total {df_c['daily_parcels_total'].sum():,.2f})")


save_company_same_format(od_df, YAMATO_OUT, "yamato")
save_company_same_format(od_df, SAGAWA_OUT, "sagawa")
save_company_same_format(od_df, JPPOST_OUT, "jppost")

print("\n[NEXT] Re-run RL4CO: Setup → Step 1 → Step 2A (P0).")
print("       Expect Step 2A: excluded ODs = 0; retained daily parcels "
      f"{DAILY_TARGET['yamato']:,} / {DAILY_TARGET['sagawa']:,} / {DAILY_TARGET['jppost']:,}.")
