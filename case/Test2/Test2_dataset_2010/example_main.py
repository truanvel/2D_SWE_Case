# -*- coding: utf-8 -*-
"""
Test 2 – Filling of Floodplain Depressions
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Setup:
  Domain  : 2000 m × 2000 m, 4×4 depression grid (sinusoidal topography)
  DEM res : 2 m  (~1,000,000 nodes)
  IC      : dry (h = 0 everywhere)
  BC      : west boundary 100 m segment (y = 1900–2000) – Q_GIVEN inflow
            from Test2_BC.csv (peak 20 m³/s); all other boundaries – RIGID
  Manning : n = 0.03 (uniform)
  Duration: 172800 s (48 hours)
  Output  : 300 s intervals; 16 gauges at depression centres

Run generate_input.py and resample_input_to_20m.py first to produce input/*.tif files.
"""

import os
import sys
import numpy as np
import rasterio

# ── HIPIMS path ────────────────────────────────────────────────────────────
sys.path.append('/home/lunet/cvjw7/Wu/HIPIMS_JX/src')

from hipims.InputHipims import InputHipims
from hipims import flood

# ── Case folder ────────────────────────────────────────────────────────────
CASE_DIR = '/home/lunet/cvjw7/Wu/FM_2Dcase/case/Test2/Test2_dataset_2010'

inputs = InputHipims(
    case_folder   = CASE_DIR,
    dem_path      = 'DEM.tif',
    output_folder = 'output'
)

# ── Model parameters ───────────────────────────────────────────────────────
inputs.set_model_parameters(
    device_id              = 0,
    end_time               = 172800,      # 48 hours in seconds
    second_order           = False,
    output_interval        = 3600.0,       # raster output every 300 s
    gauge_output_interval  = 300.0,       # gauge output every 300 s
    projected_coordinate   = False        # local coordinate system (metres)
)

# ── Initial conditions (dry) ───────────────────────────────────────────────
inputs.set_initial_condition(h0=0.0, hU0x=0.0, hU0y=0.0)

# ── Rainfall (none) ────────────────────────────────────────────────────────
inputs.set_rainfall(rain_mask=0, rain_source=0)

# ── Boundary conditions ────────────────────────────────────────────────────
# Inflow along the west boundary, y = 1900–2000 m (100 m segment from NW corner)
# Confirmed from Test2BC_polyline.shp: x ≈ 0, y = 1900 to 2000
# Test2_BC.csv: time in MINUTES → convert to seconds
# Time(min): 0, 5, 10, 86, 91, 2880
# Q (m³/s) : 0, 0, 20, 20,  0,   0
q_data = np.array([
    [     0.0,  0.0],   # t=0 min
    [   300.0,  0.0],   # t=5 min
    [   600.0, 20.0],   # t=10 min
    [  5160.0, 20.0],   # t=86 min
    [  5460.0,  0.0],   # t=91 min
    [172800.0,  0.0],   # t=2880 min
])

# Keep the inflow on the official west-edge segment of the active area.
# The extent is widened by one grid cell into the domain so HIPIMS tags the
# first valid column on the masked west boundary for either 2 m or 20 m DEMs.
with rasterio.open(inputs.case_info['DEM_path']) as dem_src:
    dx = float(abs(dem_src.res[0]))

bc_eps = 1.0e-3
bc_inflow = {
    'extent': [-bc_eps, dx + bc_eps, 1900.0 - bc_eps, 2000.0 + bc_eps],
    'type'  : 'Q_GIVEN',
    'source': q_data
}

inputs.set_boundary_condition(
    bound_list       = [bc_inflow],
    outline_boundary = 'RIGID'
)

# ── Landuse / Manning ──────────────────────────────────────────────────────
inputs.set_landuse(landuse_mask=0)
inputs.set_manning(manning=0.03)

# ── Infiltration / sewer (none) ────────────────────────────────────────────
inputs.set_infiltration(
    cumulative_depth      = 0.0,
    hydraulic_conductivity= 0.0,
    capillary_head        = 0.0,
    water_content_diff    = 0.0
)
inputs.set_sewer_sink(sewer_rate=0)

# ── Gauge positions ────────────────────────────────────────────────────────
# From Test2output.csv: 16 points at depression centres (4×4 grid)
# X = 250, 750, 1250, 1750 ; Y = 250, 750, 1250, 1750
gauges = np.array([
    [ 250.0,  250.0],   # Pt  1
    [ 250.0,  750.0],   # Pt  2
    [ 250.0, 1250.0],   # Pt  3
    [ 250.0, 1750.0],   # Pt  4
    [ 750.0,  250.0],   # Pt  5
    [ 750.0,  750.0],   # Pt  6
    [ 750.0, 1250.0],   # Pt  7
    [ 750.0, 1750.0],   # Pt  8
    [1250.0,  250.0],   # Pt  9
    [1250.0,  750.0],   # Pt 10
    [1250.0, 1250.0],   # Pt 11
    [1250.0, 1750.0],   # Pt 12
    [1750.0,  250.0],   # Pt 13
    [1750.0,  750.0],   # Pt 14
    [1750.0, 1250.0],   # Pt 15
    [1750.0, 1750.0],   # Pt 16
])
inputs.set_gauges_position(gauges)

# ── Run ────────────────────────────────────────────────────────────────────
print(inputs)
flood.run(inputs)
