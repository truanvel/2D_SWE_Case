# -*- coding: utf-8 -*-
"""
Test 5 – Valley Flooding
Generate HIPIMS input .tif files from source .asc data.

The source DEM is at 10 m resolution; the benchmark specifies 50 m model
resolution, so the DEM is resampled (average) to 50 m.

Output files in ./input/:
  DEM.tif   – bed elevation at 50 m resolution (resampled from 10 m source)
  depth.tif – initial water depth (dry: all zeros)
  hux.tif   – initial x-momentum (zero)
  huy.tif   – initial y-momentum (zero)

Run once before example_main.py.
"""

import os
import numpy as np
import geopandas as gpd
import rasterio
from rasterio.enums import Resampling
from rasterio.features import geometry_mask

script_dir = os.path.dirname(os.path.abspath(__file__))
input_dir  = os.path.join(script_dir, 'input')
os.makedirs(input_dir, exist_ok=True)

src_dem      = os.path.join(script_dir, 'Test5DEM.asc')
active_area  = os.path.join(script_dir, 'Test5ActiveArea_region.shp')
TARGET_RES   = 50.0   # metres – benchmark-specified model resolution

# ------------------------------------------------------------------
# Read source DEM and resample to 50 m
# ------------------------------------------------------------------
with rasterio.open(src_dem) as src:
    native_res = src.transform[0]          # pixel width (10 m)
    scale      = native_res / TARGET_RES   # 10/50 = 0.2
    new_height = max(1, int(src.height * scale))
    new_width  = max(1, int(src.width  * scale))

    print(f"Source DEM : {src.width}×{src.height} at {native_res:.1f} m")
    print(f"Target DEM : {new_width}×{new_height} at {TARGET_RES:.1f} m")

    dem_data = src.read(
        1,
        out_shape=(new_height, new_width),
        resampling=Resampling.average
    ).astype(np.float32)

    # Build new transform for the resampled raster
    from rasterio.transform import from_bounds
    new_transform = from_bounds(
        src.bounds.left, src.bounds.bottom,
        src.bounds.right, src.bounds.top,
        new_width, new_height
    )

    meta = src.meta.copy()
    meta.update(
        driver    = 'GTiff',
        dtype     = 'float32',
        compress  = 'lzw',
        height    = new_height,
        width     = new_width,
        transform = new_transform,
        nodata    = src.nodata
    )

# ------------------------------------------------------------------
# Apply benchmark active-area mask so inflow is on the computational edge
# ------------------------------------------------------------------
active_geometries = list(gpd.read_file(active_area).geometry)

outside_active = geometry_mask(
    active_geometries,
    transform=meta['transform'],
    invert=False,
    out_shape=dem_data.shape
)
dem_data[outside_active] = meta['nodata']

# ------------------------------------------------------------------
# DEM.tif at 50 m
# ------------------------------------------------------------------
out_dem = os.path.join(input_dir, 'DEM.tif')
with rasterio.open(out_dem, 'w', **meta) as dst:
    dst.write(dem_data, 1)
print(f"Saved: {out_dem}")

# ------------------------------------------------------------------
# IC files: dry initial condition at 50 m resolution
# ------------------------------------------------------------------
meta_ic = meta.copy()
meta_ic.update(nodata=None)
zeros = np.zeros_like(dem_data)

for fname in ('depth.tif', 'hux.tif', 'huy.tif'):
    out_path = os.path.join(input_dir, fname)
    with rasterio.open(out_path, 'w', **meta_ic) as dst:
        dst.write(zeros, 1)
    print(f"Saved: {out_path}")

print("\nTest5 input files generated successfully.")
print(f"DEM stats: min={dem_data[dem_data!=meta['nodata']].min():.1f} m  "
      f"max={dem_data[dem_data!=meta['nodata']].max():.1f} m")
