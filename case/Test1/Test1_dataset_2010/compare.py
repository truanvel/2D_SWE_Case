# -*- coding: utf-8 -*-
"""
Test 1 – Compare HIPIMS results vs TuFlow-FV reference
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Loads HIPIMS gauge output from output/gauges_wl.txt and plots water level
time series at 2 gauges alongside approximate TuFlow-FV values from the
benchmark paper (scho0510bsno-e-e.pdf).

TuFlow-FV reference values are approximate peak/final readings from PDF figures.
For a full time-series comparison, digitise the PDF graphs manually.

Run AFTER example_main.py has completed.
"""

import os
import numpy as np
import matplotlib.pyplot as plt

# ── Paths ──────────────────────────────────────────────────────────────────
script_dir   = os.path.dirname(os.path.abspath(__file__))
output_dir   = os.path.join(script_dir, 'output')
wl_file      = os.path.join(output_dir, 'gauges_wl.txt')
h_file       = os.path.join(output_dir, 'gauges_h.txt')

GAUGE_NAMES  = ['Gauge 1 (400, 50)', 'Gauge 2 (600, 50)']
N_GAUGES     = 2

# ── TuFlow-FV approximate reference (from PDF, visual reading) ────────────
# Source: Neelz & Pender (2010), Figs. Test1 results (pp. 11-14)
# Values are approximate; full time-series not available in tabular form.
TUFLOWFV_REF = {
    'Gauge 1': {'peak_wl': 10.35, 'final_wl': 10.25},
    'Gauge 2': {'peak_wl': 10.35, 'final_wl': 10.25},
}

# ── Load HIPIMS output ─────────────────────────────────────────────────────
if not os.path.exists(wl_file):
    raise FileNotFoundError(
        f"Output file not found: {wl_file}\n"
        "Please run example_main.py first."
    )

data = np.loadtxt(wl_file)
# Columns: [time(s), wl_gauge1, wl_gauge2, ...]
time_s  = data[:, 0]
time_h  = time_s / 3600.0   # convert to hours for plot

wl = data[:, 1:1+N_GAUGES]  # water level at each gauge

# ── Plot ───────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(1, N_GAUGES, figsize=(13, 5), sharey=True)
fig.suptitle('Test 1 – Flooding a Disconnected Water Body\n'
             'HIPIMS vs TuFlow-FV (Neelz & Pender, 2010)', fontsize=13)

hipims_color = 'blue'
aux_color = 'black'

for i, ax in enumerate(axes):
    key = f'Gauge {i+1}'
    ref = TUFLOWFV_REF[key]

    # HIPIMS time series
    ax.plot(time_h, wl[:, i], color=hipims_color, lw=1.5, label='HIPIMS')

    # TuFlow-FV reference lines
    ax.axhline(ref['peak_wl'],  color=aux_color, ls='--', lw=1.2,
               label=f"TuFlow-FV peak ≈ {ref['peak_wl']:.2f} m")
    ax.axhline(ref['final_wl'], color=aux_color, ls=':',  lw=1.2,
               label=f"TuFlow-FV final ≈ {ref['final_wl']:.2f} m")

    ax.set_xlabel('Time (h)')
    ax.set_ylabel('Water level (m)')
    ax.set_title(GAUGE_NAMES[i])
    ax.legend(fontsize=8)
    ax.grid(True, color=aux_color, alpha=0.2)
    ax.set_xlim([0, time_h[-1]])

plt.tight_layout()
fig_path = os.path.join(script_dir, 'Test1_comparison.png')
plt.savefig(fig_path, dpi=150)
print(f"Figure saved: {fig_path}")
plt.show()

# ── Summary statistics ─────────────────────────────────────────────────────
print("\n=== Test 1 Summary ===")
for i in range(N_GAUGES):
    peak  = wl[:, i].max()
    final = wl[-1, i]
    key   = f'Gauge {i+1}'
    ref   = TUFLOWFV_REF[key]
    print(f"{GAUGE_NAMES[i]}:")
    print(f"  HIPIMS  – peak WL: {peak:.3f} m  |  final WL: {final:.3f} m")
    print(f"  TuFlowFV– peak WL: {ref['peak_wl']:.3f} m  |  final WL: {ref['final_wl']:.3f} m "
          f"(approximate, from PDF)")
