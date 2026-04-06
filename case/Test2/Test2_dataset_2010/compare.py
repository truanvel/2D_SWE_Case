# -*- coding: utf-8 -*-
"""
Test 2 – Compare HIPIMS results vs TuFlow-FV reference
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Loads HIPIMS gauge output from output/gauges_wl.txt and plots water level
time series at all depression-centre gauges alongside approximate TuFlow-FV
values from the benchmark paper (scho0510bsno-e-e.pdf).

TuFlow-FV reference values are approximate peak/final readings from PDF figures.
Full time-series comparison requires manual digitisation of the PDF graphs.

Run AFTER example_main.py has completed.
"""

import os
import math
import numpy as np
import matplotlib.pyplot as plt

# ── Paths ──────────────────────────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, 'output')
wl_file    = os.path.join(output_dir, 'gauges_wl.txt')

N_GAUGES = 16
SELECTED_GAUGES = tuple(range(1, 16))
N_COLS = 3
GAUGE_LABELS = [f'Pt {i+1} ({int(x)},{int(y)})' for i, (x, y) in enumerate([
    (250, 250), (250, 750), (250,1250), (250,1750),
    (750, 250), (750, 750), (750,1250), (750,1750),
    (1250,250), (1250,750), (1250,1250),(1250,1750),
    (1750,250), (1750,750), (1750,1250),(1750,1750),
])]

# ── TuFlow-FV approximate reference (from PDF, visual reading) ────────────
# Source: Neelz & Pender (2010), Test 2 results (pp. 15-20)
# Only a subset of gauges were shown in the paper; others are marked None.
# NOTE: gauge index here matches Test2output.csv ordering (Pt1..Pt16).
TUFLOWFV_PEAK_WL = {
    1:  8.60,   # Pt1 (250, 250)
    2:  8.90,   # Pt2 (250, 750)
    3:  9.35,   # Pt3 (250,1250)
    4:  9.80,   # Pt4 (250,1750)
    5:  None,
    6:  8.65,   # Pt6 (750, 750)
    7:  9.05,   # Pt7 (750,1250)
    8:  9.35,   # Pt8 (750,1750)
    9:  None,
    10: None,
    11: None,
    12: None,
    13: None,
    14: None,
    15: None,   # Pt15/16 remained dry in all models
    16: None,
}

# ── Load HIPIMS output ─────────────────────────────────────────────────────
if not os.path.exists(wl_file):
    raise FileNotFoundError(
        f"Output file not found: {wl_file}\n"
        "Please run example_main.py first."
    )

data   = np.loadtxt(wl_file)
time_s = data[:, 0]
time_h = time_s / 3600.0
wl     = data[:, 1:1+N_GAUGES]

# ── Plot: Pt 1–15 only, 3 columns per row ──────────────────────────────────
n_rows = math.ceil(len(SELECTED_GAUGES) / N_COLS)
fig, axes = plt.subplots(
    n_rows,
    N_COLS,
    figsize=(18, 19),
    sharex=True,
)
fig.suptitle('Test 2 – Filling of Floodplain Depressions\n'
             'HIPIMS vs TuFlow-FV (Neelz & Pender, 2010)', fontsize=16)

for ax, pt in zip(np.atleast_1d(axes).ravel(), SELECTED_GAUGES):
    idx = pt - 1
    ax.plot(time_h, wl[:, idx], color='steelblue', lw=1.8, label='HIPIMS')

    ax.set_title(GAUGE_LABELS[idx], fontsize=14)
    ax.grid(True, alpha=0.3)
    ax.tick_params(labelsize=14)
    ax.set_xlabel('Time (h)', fontsize=17)
    ax.set_xlim(0.0, 48.0)
    ax.set_ylabel('WL (m)', fontsize=17)
    ax.legend(fontsize=11, loc='best')

plt.tight_layout(rect=(0.0, 0.0, 1.0, 0.92))
fig_path = os.path.join(script_dir, 'Test2_comparison.png')
plt.savefig(fig_path, dpi=220)
print(f"Figure saved: {fig_path}")
plt.show()

# ── Summary statistics ─────────────────────────────────────────────────────
print("\n=== Test 2 Summary – Peak Water Levels ===")
print(f"{'Gauge':<20} {'HIPIMS peak':>12} {'TuFlow-FV':>12}")
print('-' * 46)
for i in range(N_GAUGES):
    pt    = i + 1
    peak  = wl[:, i].max()
    ref   = TUFLOWFV_PEAK_WL.get(pt)
    ref_s = f'{ref:.3f} m (approx)' if ref is not None else 'N/A'
    print(f"{GAUGE_LABELS[i]:<20} {peak:>10.3f} m  {ref_s:>14}")
