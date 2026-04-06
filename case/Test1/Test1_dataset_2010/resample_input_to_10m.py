#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create a 10 m version of the Test1 input rasters from the existing 2 m files.

The source rasters have 2 m resolution and dimensions that are not divisible by
5 (371 x 71). To keep an exact 5x5 aggregation without extending the domain,
this script trims the incomplete 2 m strip on the east and south edges before
writing the 10 m rasters.

Outputs:
  ./input_10m/DEM.tif
  ./input_10m/depth.tif
  ./input_10m/hux.tif
  ./input_10m/huy.tif
  ./input_10m/outline.*
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

import numpy as np
import rasterio
from affine import Affine


CASE_DIR = Path(__file__).resolve().parent
SRC_DIR = CASE_DIR / "input"
DST_DIR = CASE_DIR / "input_10m"
TARGET_RES = 10.0
RASTER_NAMES = ("DEM.tif", "depth.tif", "hux.tif", "huy.tif")
VECTOR_GLOBS = ("outline.*",)


def aggregate_mean(data: np.ma.MaskedArray, factor: int) -> np.ma.MaskedArray:
    out_height = data.shape[0] // factor
    out_width = data.shape[1] // factor
    trimmed = data[: out_height * factor, : out_width * factor]
    reshaped = trimmed.reshape(out_height, factor, out_width, factor)
    return reshaped.mean(axis=(1, 3))


def main() -> None:
    DST_DIR.mkdir(exist_ok=True)

    with rasterio.open(SRC_DIR / RASTER_NAMES[0]) as ref:
        src_res_x, src_res_y = ref.res
        if not math.isclose(src_res_x, src_res_y):
            raise ValueError(f"Source pixels are not square: {ref.res}")
        if not math.isclose(TARGET_RES / src_res_x, round(TARGET_RES / src_res_x)):
            raise ValueError(
                f"Target resolution {TARGET_RES} is not an integer multiple of source resolution {src_res_x}"
            )

        factor = int(round(TARGET_RES / src_res_x))
        out_width = ref.width // factor
        out_height = ref.height // factor
        trimmed_cols = ref.width - out_width * factor
        trimmed_rows = ref.height - out_height * factor
        target_transform = ref.transform * Affine.scale(factor, factor)
        reference_meta = {
            "width": ref.width,
            "height": ref.height,
            "transform": ref.transform,
            "crs": ref.crs,
        }

    print(f"Source resolution : {src_res_x} m")
    print(f"Target resolution : {TARGET_RES} m")
    print(f"Aggregation factor: {factor} x {factor}")
    print(f"Output shape      : {out_height} rows x {out_width} cols")
    if trimmed_cols or trimmed_rows:
        print(
            "Trimmed source edge strips:"
            f" east={trimmed_cols * src_res_x:g} m, south={trimmed_rows * src_res_y:g} m"
        )

    for name in RASTER_NAMES:
        src_path = SRC_DIR / name
        dst_path = DST_DIR / name

        with rasterio.open(src_path) as src:
            current_meta = {
                "width": src.width,
                "height": src.height,
                "transform": src.transform,
                "crs": src.crs,
            }
            if current_meta != reference_meta:
                raise ValueError(f"{src_path.name} does not match the DEM grid.")

            data = src.read(1, masked=True)
            aggregated = aggregate_mean(data, factor)

            meta = src.meta.copy()
            meta.update(
                height=out_height,
                width=out_width,
                transform=target_transform,
                compress="lzw",
            )

            if src.nodata is None:
                filled = np.asarray(aggregated, dtype=src.dtypes[0])
            else:
                filled = aggregated.filled(src.nodata).astype(src.dtypes[0], copy=False)

            with rasterio.open(dst_path, "w", **meta) as dst:
                dst.write(filled, 1)

        print(f"Saved: {dst_path}")

    for pattern in VECTOR_GLOBS:
        for src_path in SRC_DIR.glob(pattern):
            if src_path.is_file():
                dst_path = DST_DIR / src_path.name
                shutil.copy2(src_path, dst_path)
                print(f"Copied: {dst_path}")

    print("10 m input dataset created successfully.")


if __name__ == "__main__":
    main()
