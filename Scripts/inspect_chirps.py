
import pandas as pd
from pathlib import Path

# Locate project directory
project_dir = Path(__file__).resolve().parent.parent

# Locate data folder
data_dir = project_dir / "01_Data"

# Find CHIRPS CSV file
chirps_files = list(data_dir.glob("*CHIRPS*.csv"))

if not chirps_files:
    print("CHIRPS CSV file not found.")

else:
    file_path = chirps_files[0]

    # Load CHIRPS dataset
    df = pd.read_csv(file_path)

    print("\nCHIRPS DATASET INFORMATION")
    print(df.info())

    print("\nFIRST 5 ROWS")
    print(df.head())

    print("\nCOLUMN NAMES")
    print(df.columns.tolist())

    print("\nDATA DIMENSIONS")
    print(df.shape)

    print("\nMISSING VALUES")
    print(df.isnull().sum())

    print("\nSTATISTICAL SUMMARY")
    print(df.describe(include="all"))
