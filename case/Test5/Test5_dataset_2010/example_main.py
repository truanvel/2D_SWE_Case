# -*- coding: utf-8 -*-
"""
Test 5 – Valley Flooding
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Setup:
  Domain  : ~19 km² valley (real UTM coordinates)
  DEM res : 50 m (resampled from 10 m source in generate_input.py)
  IC      : dry (h = 0 everywhere)
  BC      : upstream inflow boundary (diagonal segment, ~260 m long)
            Q_GIVEN from Test5BC.csv (peak 3000 m³/s)
            all other boundaries – RIGID
  Manning : n = 0.04 (uniform)
  Duration: 108000 s (30 hours)
  Output  : 60 s intervals; 7 gauges in UTM coordinates

Upstream boundary polyline bounding box:
  x=[232596.796875, 232782.953125], y=[830293.5, 830479.5]

Gauge positions are read directly from Test5output.csv.

Run generate_input.py first to produce input/*.tif files.
"""

import sys
import numpy as np
from pathlib import Path

# ── HIPIMS path ────────────────────────────────────────────────────────────
sys.path.append('/home/lunet/cvjw7/Wu/HIPIMS_JX/src')

from hipims.InputHipims import InputHipims
from hipims import flood

# ── Case folder ────────────────────────────────────────────────────────────
CASE_DIR = Path('/home/lunet/cvjw7/Wu/FM_2Dcase/case/Test5/Test5_dataset_2010')


bc_table = np.genfromtxt(CASE_DIR / 'Test5BC.csv',
                         delimiter=',',
                         skip_header=1,
                         dtype=np.float64)
q_data = np.column_stack((bc_table[:, 0] * 60.0, bc_table[:, 1]))
q_data[:, 1] /= np.sqrt(2.0)

gauge_table = np.genfromtxt(CASE_DIR / 'Test5output.csv',
                            delimiter=',',
                            skip_header=1,
                            dtype=np.float64)
gauges = gauge_table[:, 1:3]

inputs = InputHipims(
    case_folder   = str(CASE_DIR),
    dem_path      = 'DEM.tif',
    output_folder = 'output'
)

# ── Model parameters ───────────────────────────────────────────────────────
inputs.set_model_parameters(
    device_id              = 0,
    end_time               = 108000,      # 30 hours in seconds
    second_order           = False,         # second-order accuracy  
    output_interval        = 3600.0,      # raster output every 3600 s
    gauge_output_interval  = 60.0,        # gauge output every 60 s
    projected_coordinate   = False        # UTM – already in metres
)

# ── Initial conditions (dry) ───────────────────────────────────────────────
inputs.set_initial_condition(h0=0.0, hU0x=0.0, hU0y=0.0)

# ── Rainfall (none) ────────────────────────────────────────────────────────
inputs.set_rainfall(rain_mask=0, rain_source=0)

# ── Boundary conditions ────────────────────────────────────────────────────
# Upstream inflow: use the benchmark hydrograph directly.
# Test5BC.csv: time in MINUTES → convert to seconds

bc_inflow = {
    'extent': [232596.796875, 232782.953125, 830293.5, 830479.5],
    'type': 'Q_GIVEN',
    'source': q_data
}

inputs.set_boundary_condition(
    bound_list       = [bc_inflow],
    outline_boundary = 'RIGID'
)

# ── Landuse / Manning ──────────────────────────────────────────────────────
inputs.set_landuse(landuse_mask=0)
inputs.set_manning(manning=0.04)

# ── Infiltration / sewer (none) ────────────────────────────────────────────
inputs.set_infiltration(
    cumulative_depth      = 0.0,
    hydraulic_conductivity= 0.0,
    capillary_head        = 0.0,
    water_content_diff    = 0.0
)
inputs.set_sewer_sink(sewer_rate=0)

# ── Gauge positions ────────────────────────────────────────────────────────
# Load the 7 benchmark gauge coordinates directly from Test5output.csv
inputs.set_gauges_position(gauges)

# ── Run ────────────────────────────────────────────────────────────────────
print(inputs)
flood.run(inputs)
