
import pandas as pd
from pathlib import Path

# ---------------------------------------
# 1. Project paths
# ---------------------------------------

project = Path(__file__).resolve().parent.parent
data_folder = project / "01_Data"

chirps_file = data_folder / "Pakistan_CHIRPS_Monthly_Sum_2015_2024.csv"
era5_file = data_folder / "ERA5_Pakistan_Monthly_2015_2024.csv"

# ---------------------------------------
# 2. Check whether files exist
# ---------------------------------------

if not chirps_file.exists():
    raise FileNotFoundError(f"CHIRPS file not found: {chirps_file}")

if not era5_file.exists():
    raise FileNotFoundError(f"ERA5 file not found: {era5_file}")

# ---------------------------------------
# 3. Load both datasets
# ---------------------------------------

chirps = pd.read_csv(chirps_file)
era5 = pd.read_csv(era5_file)

# ---------------------------------------
# 4. Prepare CHIRPS dates and rainfall
# ---------------------------------------

chirps["date"] = pd.to_datetime(chirps["date"])

# Rename the new CHIRPS rainfall column
# to the standard name used in our project.

if "rainfall_mm_per_month" in chirps.columns:
    chirps = chirps.rename(
        columns={"rainfall_mm_per_month": "rainfall_mm"}
    )

if "rainfall_mm" not in chirps.columns:
    raise ValueError("CHIRPS rainfall column not found.")

# ---------------------------------------
# 5. Prepare ERA5 dates
# ---------------------------------------

era5["date"] = pd.to_datetime(era5["date"])

# ---------------------------------------
# 6. Check duplicate dates
# ---------------------------------------

if chirps["date"].duplicated().any():
    raise ValueError("Duplicate dates found in CHIRPS.")

if era5["date"].duplicated().any():
    raise ValueError("Duplicate dates found in ERA5.")

# ---------------------------------------
# 7. Select required variables
# ---------------------------------------

chirps = chirps[
    [
        "date",
        "rainfall_mm"
    ]
]

era5 = era5[
    [
        "date",
        "temperature_C",
        "dewpoint_C",
        "pressure_hPa",
        "wind_u10_ms",
        "wind_v10_ms"
    ]
]

# ---------------------------------------
# 8. Merge datasets by date
# ---------------------------------------

combined = pd.merge(
    chirps,
    era5,
    on="date",
    how="inner",
    validate="one_to_one"
)

combined = combined.sort_values(
    "date"
).reset_index(drop=True)

# ---------------------------------------
# 9. Validate combined dataset
# ---------------------------------------

print("COMBINED DATASET")
print("-" * 45)

print("\nDataset shape:", combined.shape)

print("\nDate range:")
print(
    combined["date"].min(),
    "to",
    combined["date"].max()
)

print("\nMissing values:")
print(combined.isnull().sum())

print("\nFirst five observations:")
print(combined.head().to_string(index=False))

if len(combined) != 120:
    raise ValueError(
        f"Expected 120 observations, but found {len(combined)}."
    )

if combined.isnull().any().any():
    raise ValueError("Missing values found after merging.")

# ---------------------------------------
# 10. Save combined dataset
# ---------------------------------------

output_file = (
    data_folder / "Pakistan_Combined_Climate_Data_2015_2024.csv"
)

combined.to_csv(output_file, index=False)

print("\nSUCCESS!")
print("Saved to:", output_file)
