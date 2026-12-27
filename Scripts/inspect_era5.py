import xarray as xr
import os
from pathlib import Path

# Project directory
project_dir = Path(__file__).resolve().parent.parent

# Dataset directory
data_dir = project_dir / "01_Data"

# Find NetCDF files
nc_files = list(data_dir.glob("*.nc"))

print("AVAILABLE NETCDF FILES:")
for file in nc_files:
    print(file.name)

# Open dataset
if nc_files:
    ds = xr.open_dataset(nc_files[0])
    print("\nDATASET INFORMATION")
    print(ds)

    print("\nVARIABLE NAMES")
    print(list(ds.data_vars))

    print("\nDIMENSIONS")
    print(ds.dims)

    print("\nCOORDINATES")
    print(ds.coords)
else:
    print("No .nc files found in 01_Data folder.")