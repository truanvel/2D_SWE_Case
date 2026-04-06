# -*- coding: utf-8 -*-
"""
Test 1 – Flooding a Disconnected Water Body
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Setup:
  Domain  : 700 m × 100 m, sloping topography with central depression
  DEM res : 2 m
  IC      : water depth = max(0, 9.7 - DEM)  (pre-fills depression to WL=9.7 m)
  BC      : left boundary (x≈0) – water level time series (Test1BC.csv)
            all other boundaries – RIGID (closed)
  Manning : n = 0.03 (uniform)
  Duration: 72000 s (20 hours)
  Output  : 60 s intervals; 2 gauges at (400,50) and (600,50)

Run generate_input.py first to produce input/*.tif files.
"""

import os
import sys
import numpy as np

# ── HIPIMS path ────────────────────────────────────────────────────────────
sys.path.append('/home/lunet/cvjw7/Wu/HIPIMS_JX/src')

from hipims.InputHipims import InputHipims
from hipims import flood

# ── Case folder ────────────────────────────────────────────────────────────
CASE_DIR = '/home/lunet/cvjw7/Wu/FM_2Dcase/case/Test1/Test1_dataset_2010'

inputs = InputHipims(
    case_folder   = CASE_DIR,
    dem_path      = 'DEM.tif',
    output_folder = 'output'
)

# ── Model parameters ───────────────────────────────────────────────────────
inputs.set_model_parameters(
    device_id              = 0,
    end_time               = 72000,       # 20 hours in seconds
    second_order           = False,
    output_interval        = 3600.0,        # raster output every 60 s
    gauge_output_interval  = 60.0,        # gauge output every 60 s
    projected_coordinate   = False        # DEM already in metres (local coords)
)

# ── Initial conditions ─────────────────────────────────────────────────────
# depth.tif: max(0, 9.7 – DEM) pre-fills the depression to WL = 9.7 m
inputs.set_initial_condition(
    h0   = 'depth.tif',
    hU0x = 0.0,
    hU0y = 0.0
)

# ── Rainfall (none) ────────────────────────────────────────────────────────
inputs.set_rainfall(rain_mask=0, rain_source=0)

# ── Boundary conditions ────────────────────────────────────────────────────
# Left boundary (west edge, x ≈ 0):  prescribed water level from Test1BC.csv
# Test1BC.csv: time in MINUTES → convert to seconds
# Time(min): 0, 5, 60, 660, 720, 1200
# WL   (m) : 9.7, 9.7, 10.35, 10.35, 9.7, 9.7
wl_data = np.array([
    [    0.0,  9.70],   # t=0 min
    [  300.0,  9.70],   # t=5 min
    [ 3600.0, 10.35],   # t=60 min
    [39600.0, 10.35],   # t=660 min
    [43200.0,  9.70],   # t=720 min
    [72000.0,  9.70],   # t=1200 min
])

# Left boundary extent: covers the full left (west) edge of the DEM raster
# DEM: xllcorner=-20, yllcorner=-20, cellsize=2, 371 cols × 71 rows
# Active domain ≈ x=[0,700], y=[0,100]; DEM raster extends to [-20,722]×[-20,122]
bc_left = {
    'extent': [-20.0, 1.0, -20.0, 122.0],   # [xmin, xmax, ymin, ymax]
    'type'  : 'WL_GIVEN',
    'source': wl_data
}

inputs.set_boundary_condition(
    bound_list       = [bc_left],
    outline_boundary = 'RIGID'   # all other edges are closed walls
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
# From Test1output.csv: Point 1 (400,50), Point 2 (600,50)
gauges = np.array([
    [400.0, 50.0],   # Gauge 1
    [600.0, 50.0],   # Gauge 2
])
inputs.set_gauges_position(gauges)

# ── Run ────────────────────────────────────────────────────────────────────
print(inputs)
flood.run(inputs)
