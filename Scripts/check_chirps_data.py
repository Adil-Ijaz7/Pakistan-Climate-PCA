
import pandas as pd
from pathlib import Path

# Project folder
project = Path(__file__).resolve().parent.parent
data_folder = project / "01_Data"

# Load CHIRPS CSV
file_path = data_folder / "Pakistan_CHIRPS_Monthly_Rainfall_2015_2024.csv"

df = pd.read_csv(file_path)

print("CHIRPS DATA INSPECTION")
print("-" * 45)

print("\nColumn names:")
print(df.columns.tolist())

print("\nDataset shape:")
print(df.shape)

print("\nFirst 10 rows:")
print(df.head(10).to_string(index=False))

print("\nData types:")
print(df.dtypes)

print("\nRainfall statistics:")
print(df["rainfall_mm"].describe())

print("\nMissing values:")
print(df.isnull().sum())

print("\nYear range:")
print(df["year"].min(), "to", df["year"].max())

print("\nUnique months:")
print(sorted(df["month"].astype(str).unique()))

print("\nTotal zero rainfall values:")
print((df["rainfall_mm"] == 0).sum())
