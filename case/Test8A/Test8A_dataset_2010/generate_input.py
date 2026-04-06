# -*- coding: utf-8 -*-
"""
Test 8A – Rainfall and Point Source Surface Flow in Urban Areas
Generate HIPIMS input .tif files from source .asc data.

The source DEM is at 0.5 m resolution; the benchmark specifies 2 m model
resolution, so the DEM is resampled (average) to 2 m.
The road/pavement raster is also resampled (nearest-neighbour) to 2 m and
converted to a land-use classification (road=1, other=0).

Output files in ./input/:
  DEM.tif      – bed elevation at 2 m resolution (resampled from 0.5 m source)
  landuse.tif  – land-use classification: 1=road/pavement, 0=other
  depth.tif    – initial water depth (dry: all zeros)
  hux.tif      – initial x-momentum (zero)
  huy.tif      – initial y-momentum (zero)

Run once before example_main.py.
"""

import os
import numpy as np
import rasterio
from rasterio.enums import Resampling

script_dir = os.path.dirname(os.path.abspath(__file__))
input_dir  = os.path.join(script_dir, 'input')
os.makedirs(input_dir, exist_ok=True)

src_dem   = os.path.join(script_dir, 'Test8DEM.asc')
src_road  = os.path.join(script_dir, 'Test8RoadPavement.asc')
TARGET_RES = 2.0   # metres – benchmark-specified model resolution

# ------------------------------------------------------------------
# Helper: resample a raster to TARGET_RES
# ------------------------------------------------------------------
def resample_raster(src_path, resampling_method):
    from rasterio.transform import from_bounds
    with rasterio.open(src_path) as src:
        native_res = src.transform[0]
        scale      = native_res / TARGET_RES
        new_h      = max(1, int(src.height * scale))
        new_w      = max(1, int(src.width  * scale))

        print(f"  {os.path.basename(src_path)}: {src.width}×{src.height}"
              f" at {native_res:.2f} m → {new_w}×{new_h} at {TARGET_RES:.1f} m")

        data = src.read(1, out_shape=(new_h, new_w),
                        resampling=resampling_method).astype(np.float32)

        new_transform = from_bounds(
            src.bounds.left, src.bounds.bottom,
            src.bounds.right, src.bounds.top,
            new_w, new_h
        )
        meta = src.meta.copy()
        meta.update(
            driver='GTiff', dtype='float32', compress='lzw',
            height=new_h, width=new_w, transform=new_transform,
            nodata=src.nodata
        )
    return data, meta

# ------------------------------------------------------------------
# DEM.tif at 2 m
# ------------------------------------------------------------------
print("Resampling DEM...")
dem_data, dem_meta = resample_raster(src_dem, Resampling.average)

out_dem = os.path.join(input_dir, 'DEM.tif')
with rasterio.open(out_dem, 'w', **dem_meta) as dst:
    dst.write(dem_data, 1)
print(f"Saved: {out_dem}")

# ------------------------------------------------------------------
# landuse.tif at 2 m  (road=1, other=0)
# Test8RoadPavement.asc: non-nodata cells with value > 0 are road/pavement
# ------------------------------------------------------------------
print("Resampling road/pavement raster...")
road_data, road_meta = resample_raster(src_road, Resampling.nearest)

road_nodata = road_meta.get('nodata')
if road_nodata is not None:
    is_road = ((road_data != road_nodata) & (road_data > 0)).astype(np.float32)
else:
    is_road = (road_data > 0).astype(np.float32)

lu_meta = road_meta.copy()
lu_meta.update(nodata=None)

out_lu = os.path.join(input_dir, 'landuse.tif')
with rasterio.open(out_lu, 'w', **lu_meta) as dst:
    dst.write(is_road, 1)
road_frac = is_road.mean() * 100
print(f"Saved: {out_lu}  ({road_frac:.1f}% road/pavement cells)")

# ------------------------------------------------------------------
# IC files: dry initial condition at 2 m resolution
# ------------------------------------------------------------------
meta_ic = dem_meta.copy()
meta_ic.update(nodata=None)
zeros = np.zeros_like(dem_data)

for fname in ('depth.tif', 'hux.tif', 'huy.tif'):
    out_path = os.path.join(input_dir, fname)
    with rasterio.open(out_path, 'w', **meta_ic) as dst:
        dst.write(zeros, 1)
    print(f"Saved: {out_path}")

print("\nTest8A input files generated successfully.")
