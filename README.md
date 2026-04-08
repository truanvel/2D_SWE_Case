# 2D Shallow Water Equation Benchmark Cases Using HiPIMS

Four benchmark cases from the **Environment Agency (EA) 2D Hydraulic Benchmark** (Neelz & Pender, 2010), solved with the GPU-accelerated shallow water solver [HiPIMS](https://github.com/HEMLab/hipims_tutorial).

The software was developed by [HEMLab](https://github.com/HEMLab), led by [Professor Qiuhua Liang](https://www.lboro.ac.uk/departments/abce/staff/qiuhua-liang/). The benchmark data originates from the UK Environment Agency. This repository is provided for research and educational purposes. For questions, please contact [j.wu@lboro.ac.uk](mailto:j.wu@lboro.ac.uk) or [unesco.imrr@mailbox.lboro.ac.uk](mailto:unesco.imrr@mailbox.lboro.ac.uk).

## Cases

| Case              | Description                        | Domain          | Resolution | Duration | Gauges |
| ----------------- | ---------------------------------- | --------------- | ---------- | -------- | ------ |
| **Test 1**  | Flooding a disconnected water body | 700 m x 100 m   | 2 m        | 20 h     | 2      |
| **Test 2**  | Filling of floodplain depressions  | 2000 m x 2000 m | 20 m       | 48 h     | 16     |
| **Test 5**  | Valley flooding (real topography)  | ~19 km²        | 50 m       | 30 h     | 7      |
| **Test 8A** | Urban rainfall + point source      | ~0.4 km²       | 2 m        | 5 h      | 9      |

## Repository Structure

```
=case/
├── Test1/Test1_dataset_2010/
│   ├── Test1.ipynb            # Interactive notebook
│   ├── input/                 # DEM, initial depth, outline shapefiles
│   ├── Test1BC.csv            # Boundary condition time series
│   └── Test1output.csv        # Gauge coordinates
│
├── Test2/Test2_dataset_2010/
│   ├── Test2.ipynb
│   ├── input/
│   ├── Test2_BC.csv
│   └── Test2output.csv
│
├── Test5/Test5_dataset_2010/
│   ├── Test5.ipynb
│   ├── input/
│   ├── Test5BC.csv
│   └── Test5output.csv
│
├── Test8A/Test8A_dataset_2010/
│   ├── Test8A.ipynb
│   ├── input/
│   ├── Test8A-rainfall.csv
│   ├── Test8A-point-inflow.csv
│   ├── Test8A-inflow-location.csv
│   └── Test8Output.csv
│
└── EA2D_Benchmark_All_Cases.pdf   # Original benchmark report
```


## Quick Start

### Prerequisites

- Python 3.10+
- NVIDIA GPU with CUDA support

### Python Dependencies

```
numpy
matplotlib
rasterio
```

### Run

Open any `Test*.ipynb` notebook and execute all cells. Each notebook:

1. Loads the DEM and boundary data
2. Configures the HiPIMS solver
3. Runs the simulation on GPU
4. Visualises results (water depth maps, gauge time series)

## Case Details

### Test 1 — Flooding a Disconnected Water Body

A sloping channel with a central depression, pre-filled to water level 9.7 m. A time-varying water level boundary on the west edge drives flow into the depression. Tests the solver's ability to handle disconnected water bodies and wetting/drying.

### Test 2 — Filling of Floodplain Depressions

A 4x4 grid of sinusoidal depressions on a flat domain. A 20 m³/s inflow enters from a 100 m segment on the west boundary. Tests progressive filling of multiple depressions and flow over sills.

### Test 5 — Valley Flooding

Real topography from a UK valley (~19 km²). A peak inflow of 3000 m³/s enters through a diagonal upstream boundary. The discharge is split by sqrt(2) to account for the 45-degree inflow direction. Tests the solver on real terrain with complex flow paths.

### Test 8A — Urban Rainfall and Point Source

Urban area in Glasgow with mixed land cover (roads n=0.02, other n=0.05). Two flood sources: uniform rainfall (400 mm/h for 3 minutes) and a point source inflow (peak ~5 m³/s). All boundaries closed. Tests urban drainage with spatially variable roughness.

## Reference

Neelz, S. & Pender, G. (2010). *Benchmarking of 2D Hydraulic Modelling Packages*. Environment Agency, Bristol, UK. SC080035/SR2.

## License

This project is licensed under the MIT License.
