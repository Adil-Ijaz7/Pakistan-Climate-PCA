
import geopandas as gpd
from pathlib import Path

# Project paths
project_folder = Path(__file__).resolve().parent.parent
boundary_file = project_folder / "01_Data" / "pakistan_boundary.geojson"

# Load Pakistan boundary
pakistan = gpd.read_file(boundary_file)

print("Boundary file loaded successfully!")
print("\nNumber of features:", len(pakistan))
print("\nAvailable columns:")
print(pakistan.columns.tolist())

print("\nGeographic information:")
print("CRS:", pakistan.crs)
print("Geometry types:", pakistan.geometry.geom_type.unique())

print("\nBoundary details:")
print(pakistan[["geometry"]].head())

print("\nTotal boundary area (in square degrees):")
print(pakistan.to_crs("EPSG:4326").geometry.area.sum())
