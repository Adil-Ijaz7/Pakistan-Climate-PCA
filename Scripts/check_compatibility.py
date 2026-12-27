
import xarray as xr
import pandas as pd
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
data_dir = project_dir / "01_Data"

# Load CHIRPS
csv_file = list(data_dir.glob("*CHIRPS*.csv"))[0]
chirps = pd.read_csv(csv_file)

chirps["date"] = pd.to_datetime(
    chirps["year"].astype(str) + "-" +
    chirps["month"].astype(str) + "-01"
)

print("CHIRPS DATE RANGE:")
print(chirps["date"].min(), "to", chirps["date"].max())

print("\nCHIRPS DUPLICATE DATES:")
print(chirps["date"].duplicated().sum())

print("\nCHIRPS RAINFALL STATISTICS:")
print(chirps["rainfall_mm"].describe())

print("\nCHIRPS GEOMETRY:")
print(chirps[".geo"].iloc[0])

# Load ERA5
nc_file = list(data_dir.glob("*.nc"))[0]
era5 = xr.open_dataset(nc_file)

print("\nERA5 DATE RANGE:")
print(era5.valid_time.min().values)
print(era5.valid_time.max().values)

print("\nERA5 NUMBER OF TIME STEPS:")
print(era5.sizes["valid_time"])

print("\nFIRST 15 ERA5 DATES:")
print(era5.valid_time.values[:15])

print("\nERA5 VARIABLE NAMES:")
print(list(era5.data_vars))

