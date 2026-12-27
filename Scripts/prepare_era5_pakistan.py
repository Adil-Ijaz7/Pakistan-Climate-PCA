
import xarray as xr
import geopandas as gpd
import pandas as pd
import numpy as np
from shapely import contains_xy
from pathlib import Path

# ------------------------------------------------
# 1. Locate project files
# ------------------------------------------------

project = Path(__file__).resolve().parent.parent
data_folder = project / "01_Data"

nc_files = list(data_folder.glob("*.nc"))

if len(nc_files) != 1:
    raise ValueError(
        f"Expected exactly one .nc file in 01_Data, found {len(nc_files)}"
    )

era5_file = nc_files[0]
boundary_file = data_folder / "pakistan_boundary.geojson"

print("ERA5 file:", era5_file.name)

# ------------------------------------------------
# 2. Load ERA5 and Pakistan boundary
# ------------------------------------------------

ds = xr.open_dataset(era5_file)
pakistan = gpd.read_file(boundary_file)

# Identify coordinate names
time_name = "valid_time" if "valid_time" in ds.coords else "time"
lat_name = "latitude"
lon_name = "longitude"

# Check required variables
variables = ["t2m", "d2m", "sp", "u10", "v10"]

for var in variables:
    if var not in ds.data_vars:
        raise ValueError(f"ERA5 variable missing: {var}")

# ------------------------------------------------
# 3. Select 2015 to 2024
# ------------------------------------------------

ds = ds.sel({
    time_name: slice("2015-01-01", "2024-12-31")
})

print("\nNumber of monthly observations:", ds.sizes[time_name])

if ds.sizes[time_name] != 120:
    raise ValueError(
        "Expected 120 monthly observations. Check ERA5 dates."
    )

# ------------------------------------------------
# 4. Create Pakistan geographic mask
# ------------------------------------------------

geometry = pakistan.geometry.union_all()

lon2d, lat2d = np.meshgrid(
    ds[lon_name].values,
    ds[lat_name].values
)

mask = contains_xy(geometry, lon2d, lat2d)

print("Grid cells inside Pakistan:", int(mask.sum()))

if mask.sum() == 0:
    raise ValueError("No ERA5 grid cells found inside Pakistan.")

mask_da = xr.DataArray(
    mask,
    coords={
        lat_name: ds[lat_name],
        lon_name: ds[lon_name]
    },
    dims=[lat_name, lon_name]
)

# ------------------------------------------------
# 5. Calculate weighted Pakistan-wide averages
# ------------------------------------------------

# Cosine latitude weights approximate grid-cell area
weights = np.cos(np.deg2rad(ds[lat_name]))
results = {}

for var in variables:
    data = ds[var].where(mask_da)

    monthly_average = data.weighted(weights).mean(
        dim=[lat_name, lon_name]
    )

    results[var] = monthly_average.values

# ------------------------------------------------
# 6. Create output table
# ------------------------------------------------

df = pd.DataFrame({
    "date": pd.to_datetime(ds[time_name].values),
    "temperature_C": results["t2m"] - 273.15,
    "dewpoint_C": results["d2m"] - 273.15,
    "pressure_hPa": results["sp"] / 100,
    "wind_u10_ms": results["u10"],
    "wind_v10_ms": results["v10"]
})

# ------------------------------------------------
# 7. Save output
# ------------------------------------------------

output_file = data_folder / "ERA5_Pakistan_Monthly_2015_2024.csv"

df.to_csv(output_file, index=False)

print("\nSUCCESS!")
print("Output saved:", output_file)
print("\nFirst five rows:")
print(df.head())

print("\nFinal dataset shape:", df.shape)

ds.close()
