#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Create a 20 m version of the Test2 input rasters from the masked 2 m files.

The source rasters have 2 m resolution and dimensions that are not divisible by
10. To keep an exact 10x10 aggregation without extending the domain, this
script aligns the coarse grid with the official active-area boundary and trims
the residual edge strip from the source grid before writing the 20 m rasters.

Outputs:
  ./input/DEM.tif
  ./input/depth.tif
  ./input/hux.tif
  ./input/huy.tif
  ./input/outline.*
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from affine import Affine


CASE_DIR = Path(__file__).resolve().parent
SRC_DIR = CASE_DIR / "input_2m"
DST_DIR = CASE_DIR / "input"
TARGET_RES = 20.0
RASTER_NAMES = ("DEM.tif", "depth.tif", "hux.tif", "huy.tif")
VECTOR_GLOBS = ("outline.*",)


def aggregate_mean(
    data: np.ma.MaskedArray,
    factor: int,
    row_offset: int,
    col_offset: int,
    out_height: int,
    out_width: int,
) -> np.ma.MaskedArray:
    trimmed = data[
        row_offset : row_offset + out_height * factor,
        col_offset : col_offset + out_width * factor,
    ]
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
        outline = gpd.read_file(SRC_DIR / "outline.shp")
        active_minx, _active_miny, _active_maxx, active_maxy = outline.total_bounds

        active_col_offset = int(round((active_minx - ref.bounds.left) / src_res_x))
        active_row_offset = int(round((ref.bounds.top - active_maxy) / src_res_y))
        col_offset = active_col_offset % factor
        row_offset = active_row_offset % factor

        out_width = (ref.width - col_offset) // factor
        out_height = (ref.height - row_offset) // factor
        trimmed_cols = ref.width - col_offset - out_width * factor
        trimmed_rows = ref.height - row_offset - out_height * factor
        target_transform = (
            ref.transform
            * Affine.translation(col_offset, row_offset)
            * Affine.scale(factor, factor)
        )
        reference_meta = {
            "width": ref.width,
            "height": ref.height,
            "transform": ref.transform,
            "crs": ref.crs,
        }

    print(f"Source resolution : {src_res_x} m")
    print(f"Target resolution : {TARGET_RES} m")
    print(f"Aggregation factor: {factor} x {factor}")
    print(f"Alignment offsets : row={row_offset}, col={col_offset}")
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
            aggregated = aggregate_mean(
                data,
                factor,
                row_offset,
                col_offset,
                out_height,
                out_width,
            )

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

    for existing in DST_DIR.glob("outline.*"):
        existing.unlink()

    for pattern in VECTOR_GLOBS:
        for src_path in SRC_DIR.glob(pattern):
            if src_path.is_file():
                dst_path = DST_DIR / src_path.name
                shutil.copy2(src_path, dst_path)
                print(f"Copied: {dst_path}")

    print("20 m input dataset created successfully.")


if __name__ == "__main__":
    main()
