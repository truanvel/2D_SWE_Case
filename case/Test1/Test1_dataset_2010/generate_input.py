# -*- coding: utf-8 -*-
"""
Test 1 – Flooding a Disconnected Water Body
Generate HIPIMS input .tif files from source .asc data.

Output files in ./input/:
  DEM.tif      – bed elevation at 2m resolution (unchanged from source)
  depth.tif    – initial water depth: max(0, 9.7 - DEM) fills depression to WL=9.7m
  hux.tif      – initial x-momentum (zero)
  huy.tif      – initial y-momentum (zero)

Run once before example_main.py.
"""

import os
import numpy as np
import rasterio
from rasterio.transform import from_bounds

script_dir = os.path.dirname(os.path.abspath(__file__))
input_dir  = os.path.join(script_dir, 'input')
os.makedirs(input_dir, exist_ok=True)

src_dem = os.path.join(script_dir, 'test1DEM.asc')

# ------------------------------------------------------------------
# Read source DEM
# ------------------------------------------------------------------
with rasterio.open(src_dem) as src:
    dem_data = src.read(1).astype(np.float32)
    meta     = src.meta.copy()
    nodata   = src.nodata

print(f"DEM shape : {dem_data.shape}")
print(f"DEM bounds: {rasterio.open(src_dem).bounds}")
print(f"nodata    : {nodata}")

# Update meta for GeoTIFF output
meta.update(driver='GTiff', dtype='float64', compress='lzw')

# ------------------------------------------------------------------
# DEM.tif  (bed elevation)
# ------------------------------------------------------------------
out_dem = os.path.join(input_dir, 'DEM.tif')
with rasterio.open(out_dem, 'w', **meta) as dst:
    dst.write(dem_data, 1)
print(f"Saved: {out_dem}")

# ------------------------------------------------------------------
# depth.tif  (initial water depth)
# Initial WL = 9.7 m; cells where DEM < 9.7 m are pre-filled.
# nodata cells are set to 0 (outside active domain, ignored by HIPIMS).
# ------------------------------------------------------------------
INITIAL_WL = 9.7

valid_mask = (dem_data != nodata) if nodata is not None else np.ones_like(dem_data, dtype=bool)
depth_data = np.where(valid_mask, np.maximum(0.0, INITIAL_WL - dem_data), 0.0).astype(np.float32)

meta_ic = meta.copy()
meta_ic.update(nodata=None)   # IC files have no nodata; 0 outside domain is fine

out_depth = os.path.join(input_dir, 'depth.tif')
with rasterio.open(out_depth, 'w', **meta_ic) as dst:
    dst.write(depth_data, 1)
print(f"Saved: {out_depth}  (max depth = {depth_data.max():.3f} m)")

# ------------------------------------------------------------------
# hux.tif / huy.tif  (initial momentum – zero)
# ------------------------------------------------------------------
zeros = np.zeros_like(depth_data)

out_hux = os.path.join(input_dir, 'hux.tif')
with rasterio.open(out_hux, 'w', **meta_ic) as dst:
    dst.write(zeros, 1)
print(f"Saved: {out_hux}")

out_huy = os.path.join(input_dir, 'huy.tif')
with rasterio.open(out_huy, 'w', **meta_ic) as dst:
    dst.write(zeros, 1)
print(f"Saved: {out_huy}")

print("\nTest1 input files generated successfully.")
