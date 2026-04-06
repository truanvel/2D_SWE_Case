# -*- coding: utf-8 -*-
"""
Test 2 – Filling of Floodplain Depressions
Generate HIPIMS input .tif files from source .asc data.

Output files in ./input_2m/:
  DEM.tif   – bed elevation at 2 m resolution, masked to Test2ActiveArea_region
  depth.tif – initial water depth (dry: all zeros in active area)
  hux.tif   – initial x-momentum (zero in active area)
  huy.tif   – initial y-momentum (zero in active area)
  outline.* – active-area shapefile copied as the model outline

Run once before resample_input_to_20m.py / example_main.py.
"""

import os
import shutil
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.features import geometry_mask

CASE_DIR = Path(os.path.dirname(os.path.abspath(__file__)))
INPUT_DIR = CASE_DIR / "input_2m"
SRC_DEM = CASE_DIR / "test2DEM.asc"
ACTIVE_AREA_PATH = CASE_DIR / "Test2ActiveArea_region.shp"
OUTLINE_SOURCE_STEM = CASE_DIR / "Test2ActiveArea_region"
OUTLINE_TARGET_STEM = INPUT_DIR / "outline"
SHAPEFILE_SUFFIXES = (".shp", ".shx", ".dbf", ".prj", ".cpg")


def sync_outline_files() -> None:
    INPUT_DIR.mkdir(exist_ok=True)

    for suffix in SHAPEFILE_SUFFIXES:
        dst = OUTLINE_TARGET_STEM.with_suffix(suffix)
        if dst.exists():
            dst.unlink()

        src = OUTLINE_SOURCE_STEM.with_suffix(suffix)
        if src.exists():
            shutil.copy2(src, dst)


# ------------------------------------------------------------------
# Read source DEM
# ------------------------------------------------------------------
INPUT_DIR.mkdir(exist_ok=True)
active_area = gpd.read_file(ACTIVE_AREA_PATH)

with rasterio.open(SRC_DEM) as src:
    dem_data = src.read(1).astype(np.float32)
    meta = src.meta.copy()
    active_mask = geometry_mask(
        active_area.geometry,
        transform=src.transform,
        invert=True,
        out_shape=(src.height, src.width),
    )

print(f"DEM shape : {dem_data.shape}")
print(f"DEM bounds: {rasterio.open(SRC_DEM).bounds}")
print(f"Active area bounds: {tuple(active_area.total_bounds)}")

# Update meta for GeoTIFF output
nodata = meta.get("nodata")
if nodata is None:
    nodata = -9999.0

meta.update(driver="GTiff", dtype="float32", compress="lzw", nodata=float(nodata))
dem_data[~active_mask] = nodata

# ------------------------------------------------------------------
# DEM.tif
# ------------------------------------------------------------------
out_dem = INPUT_DIR / "DEM.tif"
with rasterio.open(out_dem, "w", **meta) as dst:
    dst.write(dem_data, 1)
print(f"Saved: {out_dem}")

# ------------------------------------------------------------------
# IC files: dry initial condition
# ------------------------------------------------------------------
meta_ic = meta.copy()
zeros = np.zeros_like(dem_data, dtype=np.float32)
zeros[~active_mask] = nodata

for fname in ("depth.tif", "hux.tif", "huy.tif"):
    out_path = INPUT_DIR / fname
    with rasterio.open(out_path, "w", **meta_ic) as dst:
        dst.write(zeros, 1)
    print(f"Saved: {out_path}")

sync_outline_files()
print("\nTest2 input files generated successfully.")
