# -*- coding: utf-8 -*-
"""
Test 8A – Plot HIPIMS gauge water level and velocity time series

Loads HIPIMS gauge output and plots:
  1. water-level time series from output/gauges_wl.txt
  2. velocity-magnitude time series from output/gauges_h/qx/qy.txt

Run AFTER example_main.py has completed.
"""

import os
import numpy as np
import matplotlib.pyplot as plt


# ── Paths ──────────────────────────────────────────────────────────────────
script_dir = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(script_dir, "output")
wl_file = os.path.join(output_dir, "gauges_wl.txt")
h_file = os.path.join(output_dir, "gauges_h.txt")
qx_file = os.path.join(output_dir, "gauges_qx.txt")
qy_file = os.path.join(output_dir, "gauges_qy.txt")

N_GAUGES = 9
GAUGE_TITLES = [f"Test8A-Point {i}" for i in range(1, N_GAUGES + 1)]


# ── Load HIPIMS output ─────────────────────────────────────────────────────
for output_file in (wl_file, h_file, qx_file, qy_file):
    if not os.path.exists(output_file):
        raise FileNotFoundError(
            f"Output file not found: {output_file}\n"
            "Please run example_main.py first."
        )

wl_data = np.loadtxt(wl_file)
wl_data = np.atleast_2d(wl_data)
h_data = np.atleast_2d(np.loadtxt(h_file))
qx_data = np.atleast_2d(np.loadtxt(qx_file))
qy_data = np.atleast_2d(np.loadtxt(qy_file))

time_s = wl_data[:, 0]
time_m = time_s / 60.0
time_vel_m = h_data[:, 0] / 60.0
water_level = wl_data[:, 1:1 + N_GAUGES]
depth = h_data[:, 1:1 + N_GAUGES]
qx = qx_data[:, 1:1 + N_GAUGES]
qy = qy_data[:, 1:1 + N_GAUGES]

# Use speed magnitude |U| = sqrt(qx^2 + qy^2) / h and suppress dry-cell noise.
wet_threshold = 1e-4
velocity = np.divide(
    np.sqrt(qx ** 2 + qy ** 2),
    depth,
    out=np.zeros_like(depth),
    where=depth > wet_threshold,
)


def plot_gauge_grid(time_axis, series, ylabel, title, fig_name, color):
    fig, axes = plt.subplots(5, 2, figsize=(10, 16), sharex=True)
    axes = axes.ravel()

    for i in range(N_GAUGES):
        ax = axes[i]
        y = series[:, i]

        ax.plot(time_axis, y, color=color, lw=1.4)
        ax.set_title(GAUGE_TITLES[i], fontsize=11)
        ax.set_ylabel(ylabel, fontsize=9)
        ax.grid(True, alpha=0.25, linestyle=":")
        ax.tick_params(labelsize=8)
        ax.set_xlim(0.0, 300.0)

        y_valid = y[np.isfinite(y)]
        if y_valid.size > 0:
            y_min = float(y_valid.min())
            y_max = float(y_valid.max())
            if np.isclose(y_min, y_max):
                pad = max(0.01, 0.1 * max(abs(y_max), 0.1))
            else:
                pad = 0.08 * (y_max - y_min)
            ax.set_ylim(max(0.0, y_min - pad), y_max + pad)

    for ax in axes[N_GAUGES:]:
        ax.axis("off")

    for ax in axes[-2:]:
        ax.set_xlabel("Time (minutes)", fontsize=10)

    fig.suptitle(title, fontsize=14)
    plt.tight_layout(rect=[0, 0, 1, 0.97])

    fig_path = os.path.join(script_dir, fig_name)
    plt.savefig(fig_path, dpi=200)
    print(f"Figure saved: {fig_path}")
    plt.show()
    plt.close(fig)

plot_gauge_grid(
    time_m,
    water_level,
    ylabel="Water level (m)",
    title="Test 8A – HIPIMS Water Level at Output Points",
    fig_name="Test8A_wl_timeseries.png",
    color="blue",
)

plot_gauge_grid(
    time_vel_m,
    velocity,
    ylabel="Velocity (m/s)",
    title="Test 8A – HIPIMS Velocity at Output Points",
    fig_name="Test8A_velocity_timeseries.png",
    color="darkorange",
)


# ── Summary ────────────────────────────────────────────────────────────────
print("\n=== Test 8A Peak Water Levels ===")
for i in range(N_GAUGES):
    peak_wl = float(np.nanmax(water_level[:, i]))
    peak_t = float(time_m[np.nanargmax(water_level[:, i])])
    print(f"Point {i + 1}: peak water level = {peak_wl:.4f} m at {peak_t:.2f} min")

print("\n=== Test 8A Peak Velocities ===")
for i in range(N_GAUGES):
    peak_vel = float(np.nanmax(velocity[:, i]))
    peak_t = float(time_m[np.nanargmax(velocity[:, i])])
    print(f"Point {i + 1}: peak velocity = {peak_vel:.4f} m/s at {peak_t:.2f} min")
