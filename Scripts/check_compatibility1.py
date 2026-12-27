
import xarray as xr
import pandas as pd
from pathlib import Path

# 1. Locate project folders
project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "01_Data"

# 2. Load CHIRPS dataset
csv_file = list(data_dir.glob("*CHIRPS*.csv"))[0]
chirps = pd.read_csv(csv_file)

# 3. Load ERA5 dataset
nc_file = list(data_dir.glob("*.nc"))[0]
era5 = xr.open_dataset(nc_file)

# 4. Display ERA5 variable details
print("\nERA5 VARIABLE DETAILS")

for var in era5.data_vars:
    print("\nVariable:", var)
    print("Units:", era5[var].attrs.get("units"))
    print("Description:", era5[var].attrs.get("long_name"))

# 5. Display ERA5 grid information
print("\nERA5 GRID INFORMATION")

print("Latitude:",
      era5.latitude.min().values,
      "to",
      era5.latitude.max().values)

print("Longitude:",
      era5.longitude.min().values,
      "to",
      era5.longitude.max().values)

# 6. Display CHIRPS rainfall information
print("\nCHIRPS RAINFALL COLUMN")

print(chirps["rainfall_mm"].head(10))

# 7. Display dataset dimensions
print("\nERA5 DIMENSIONS:")
print(era5.sizes)

print("\nCHIRPS DIMENSIONS:")
print(chirps.shape)

# 8. Display time ranges
print("\nERA5 TIME RANGE:")
print(era5.valid_time.min().values)
print(era5.valid_time.max().values)

print("\nCHIRPS TIME RANGE:")
print(chirps["year"].min(),
      chirps["year"].max())
