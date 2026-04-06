# -*- coding: utf-8 -*-
"""
Test 5 – Compare HIPIMS results vs TuFlow-FV reference
EA 2D Hydraulic Benchmark (Neelz & Pender, 2010)

Loads HIPIMS gauge output from output/gauges_wl.txt and output/gauges_qx/qy.txt,
then plots water level and velocity magnitude time series at 7 gauges alongside
approximate TuFlow-FV values from the benchmark paper (scho0510bsno-e-e.pdf).

TuFlow-FV reference values are approximate peak readings from PDF figures.
Full time-series comparison requires manual digitisation of the PDF graphs.

Run AFTER example_main.py has completed.
"""
#%%
import os
import numpy as np
import matplotlib.pyplot as plt

# ── Paths ──────────────────────────────────────────────────────────────────|
script_dir  = os.path.dirname(os.path.abspath(__file__))
output_dir  = os.path.join(script_dir, 'output')
wl_file     = os.path.join(output_dir, 'gauges_wl.txt')
h_file      = os.path.join(output_dir, 'gauges_h.txt')
qx_file     = os.path.join(output_dir, 'gauges_qx.txt')
qy_file     = os.path.join(output_dir, 'gauges_qy.txt')
z_file      = os.path.join(output_dir, 'gauges_z.txt')

N_GAUGES = 7
GAUGE_LABELS = [
    'G1 (235200, 832400)',
    'G2 (236700, 833800)',
    'G3 (237800, 835200)',
    'G4 (239400, 838000)',
    'G5 (243300, 840300)',
    'G6 (235700, 832500)',
    'G7 (237700, 835500)',
]

# ── Plot windows from benchmark figures (visual read) ──────────────────────
WL_WINDOWS = [
    {'xlim': (0.0, 12.0), 'ylim': (171.0, 177.0)},
    {'xlim': (0.0, 10.0), 'ylim': (162.0, 168.0)},
    {'xlim': (0.0, 20.0), 'ylim': (150.0, 159.0)},
    {'xlim': (0.0, 30.0), 'ylim': (146.0, 153.0)},
    {'xlim': (0.0, 30.0), 'ylim': (144.0, 150.0)},
    {'xlim': (0.0, 8.0),  'ylim': (172.0, 175.5)},
    {'xlim': (0.0, 16.0), 'ylim': (152.5, 158.0)},
]

VEL_WINDOWS = [
    {'xlim': (0.0, 3.0), 'ylim': (0.0, 3.0)},
    {'xlim': (0.0, 8.0), 'ylim': (0.0, 2.5)},
    {'xlim': (0.5, 4.0), 'ylim': (0.0, 3.5)},
    {'xlim': (1.0, 4.5), 'ylim': (0.0, 2.5)},
    {'xlim': (2.0, 8.0), 'ylim': (0.0, 1.6)},
    {'xlim': (0.0, 4.0), 'ylim': (0.0, 3.5)},
    {'xlim': (0.5, 5.0), 'ylim': (0.0, 2.0)},
]

# ── TuFlow-FV approximate reference (from PDF, visual reading) ────────────
# Source: Neelz & Pender (2010), Test 5 results (pp. 41-43)
TUFLOWFV_PEAK_WL  = [177.0, 186.0, 188.0, 192.0, 166.0, 172.0, 179.0]  # m
TUFLOWFV_PEAK_VEL = [2.5,   2.5,   2.5,   2.5,   1.4,   2.7,   2.0]    # m/s

# ── Load HIPIMS output ─────────────────────────────────────────────────────
for f in (h_file, qx_file, qy_file, z_file):
    if not os.path.exists(f):
        raise FileNotFoundError(
            f"Output file not found: {f}\n"
            "Please run example_main.py first."
        )

h_data   = np.loadtxt(h_file)
qx_data  = np.loadtxt(qx_file)
qy_data  = np.loadtxt(qy_file)
z_data   = np.loadtxt(z_file)

wl_data = np.loadtxt(wl_file) if os.path.exists(wl_file) else None

h_time_s = h_data[:, 0]
qx_time_s = qx_data[:, 0]
qy_time_s = qy_data[:, 0]

if not (h_data.shape == qx_data.shape == qy_data.shape):
    raise ValueError(
        "gauges_h.txt, gauges_qx.txt and gauges_qy.txt must have the same shape. "
        "Delete stale files in output/ and rerun example_main.py."
    )

if not (np.allclose(h_time_s, qx_time_s) and np.allclose(h_time_s, qy_time_s)):
    raise ValueError(
        "gauges_h.txt, gauges_qx.txt and gauges_qy.txt must share the same timestamps. "
        "Delete stale files in output/ and rerun example_main.py."
    )

if z_data.shape[1] < 1 + N_GAUGES:
    raise ValueError(
        "gauges_z.txt does not contain all gauge elevations. "
        "Delete stale files in output/ and rerun example_main.py."
    )

bed_z = z_data[0, 1:1+N_GAUGES]
time_h = h_time_s / 3600.0

# Keep water level consistent with the current h/qx/qy run.
wl = h_data[:, 1:1+N_GAUGES] + bed_z
h  = h_data[:, 1:1+N_GAUGES]
qx = qx_data[:, 1:1+N_GAUGES]
qy = qy_data[:, 1:1+N_GAUGES]

if wl_data is not None:
    wl_time_s = wl_data[:, 0]
    if wl_data.shape[0] != h_data.shape[0] or not np.allclose(wl_time_s, h_time_s):
        print(
            "Warning: gauges_wl.txt is from a different run. "
            "Water level is reconstructed as h + z from the current main output."
        )
    else:
        wl_current = wl_data[:, 1:1+N_GAUGES]
        if not np.allclose(wl_current, wl, atol=1e-6, rtol=1e-6):
            print(
                "Warning: gauges_wl.txt does not match gauges_h.txt + gauges_z.txt. "
                "Using reconstructed water level from the current main output."
            )

# Velocity magnitude: |U| = sqrt(qx²+qy²)/h  (avoid div-by-zero)
eps = 1e-6
vel = np.sqrt(qx**2 + qy**2) / np.maximum(h, eps)

# ── Plot: 7 rows × 2 cols (WL | velocity) ─────────────────────────────────
fig, axes = plt.subplots(N_GAUGES, 2, figsize=(14, 18))
fig.suptitle('Test 5 – Valley Flooding\n'
             'HIPIMS vs TuFlow-FV (Neelz & Pender, 2010)', fontsize=13)

for i in range(N_GAUGES):
    # Water level
    ax_wl = axes[i, 0]
    ax_wl.plot(time_h, wl[:, i], color='steelblue', lw=1.3, label='HIPIMS')
    ax_wl.set_ylabel('WL (m)', fontsize=8)
    ax_wl.set_xlabel('Time (h)', fontsize=8)
    ax_wl.set_title(f'{GAUGE_LABELS[i]} – Water Level', fontsize=8)
    ax_wl.set_xlim(*WL_WINDOWS[i]['xlim'])
    ax_wl.set_ylim(*WL_WINDOWS[i]['ylim'])
    ax_wl.legend(fontsize=7)
    ax_wl.grid(True, alpha=0.3)

    # Velocity magnitude
    ax_v = axes[i, 1]
    ax_v.plot(time_h, vel[:, i], color='darkorange', lw=1.3, label='HIPIMS')
    ax_v.set_ylabel('|U| (m/s)', fontsize=8)
    ax_v.set_xlabel('Time (h)', fontsize=8)
    ax_v.set_title(f'{GAUGE_LABELS[i]} – Velocity', fontsize=8)
    ax_v.set_xlim(*VEL_WINDOWS[i]['xlim'])
    ax_v.set_ylim(*VEL_WINDOWS[i]['ylim'])
    ax_v.legend(fontsize=7)
    ax_v.grid(True, alpha=0.3)

plt.tight_layout()
fig_path = os.path.join(script_dir, 'Test5_comparison.png')
plt.savefig(fig_path, dpi=150)
print(f"Figure saved: {fig_path}")
plt.show()

# ── Summary statistics ─────────────────────────────────────────────────────
print("\n=== Test 5 Summary – Peak Water Levels & Velocities ===")
print(f"{'Gauge':<28} {'HIPIMS WL pk':>12} {'TuFV WL pk':>12} "
      f"{'HIPIMS Vel pk':>14} {'TuFV Vel pk':>12}")
print('-' * 82)
for i in range(N_GAUGES):
    wl_pk  = wl[:, i].max()
    vel_pk = vel[:, i].max()
    print(f"{GAUGE_LABELS[i]:<28} {wl_pk:>10.2f} m  {TUFLOWFV_PEAK_WL[i]:>10.1f} m  "
          f"{vel_pk:>12.2f} m/s  {TUFLOWFV_PEAK_VEL[i]:>10.1f} m/s")
print("(TuFlow-FV values approximate, read from PDF figures)")
