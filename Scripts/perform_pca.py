
import pandas as pd
import numpy as np
from pathlib import Path

# -------------------------------------------------
# 1. Project paths
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

input_file = (
    BASE_DIR / "01_Data" /
    "Pakistan_Combined_Climate_Data_2015_2024.csv"
)

output_file = (
    BASE_DIR / "Pakistan_PCA_Results_2015_2024.xlsx"
)

# -------------------------------------------------
# 2. Load combined dataset
# -------------------------------------------------

if not input_file.exists():
    raise FileNotFoundError(f"Dataset not found: {input_file}")

df = pd.read_csv(input_file)

variables = [
    "rainfall_mm",
    "temperature_C",
    "dewpoint_C",
    "pressure_hPa",
    "wind_u10_ms",
    "wind_v10_ms"
]

X = df[variables].copy()

if X.isnull().any().any():
    raise ValueError("Missing values found in climate variables.")

if not np.isfinite(X.to_numpy()).all():
    raise ValueError("Non-finite values found in climate variables.")

if (X.std(ddof=1) == 0).any():
    raise ValueError("A variable has zero standard deviation.")

print("\nDATASET INFORMATION")
print("-------------------")
print("Dataset shape:", df.shape)
print("Number of observations:", len(X))
print("Number of variables:", len(variables))

# -------------------------------------------------
# 3. Standardize the variables
# -------------------------------------------------

means = X.mean()
stds = X.std(ddof=1)

Z = (X - means) / stds

print("\nSTANDARDIZATION COMPLETED")

# -------------------------------------------------
# 4. Calculate covariance matrix
# -------------------------------------------------

cov_matrix = Z.cov()

print("\nCOVARIANCE MATRIX")
print("-----------------")
print(cov_matrix.round(4))

# -------------------------------------------------
# 5. Calculate eigenvalues and eigenvectors
# -------------------------------------------------

eigenvalues, eigenvectors = np.linalg.eigh(
    cov_matrix.to_numpy()
)

# Sort eigenvalues from largest to smallest

order = np.argsort(eigenvalues)[::-1]

eigenvalues = eigenvalues[order]
eigenvectors = eigenvectors[:, order]

# Check for significant negative eigenvalues

if np.any(eigenvalues < -1e-10):
    raise ValueError("Unexpected negative eigenvalues.")

# Remove negligible negative values caused by
# floating-point numerical precision.

eigenvalues = np.clip(eigenvalues, 0, None)

# -------------------------------------------------
# 6. Explained variance
# -------------------------------------------------

explained_variance_ratio = (
    eigenvalues / eigenvalues.sum()
)

cumulative_variance = np.cumsum(
    explained_variance_ratio
)

components = [
    f"PC{i+1}" for i in range(len(eigenvalues))
]

eigenvalue_table = pd.DataFrame({
    "Principal_Component": components,
    "Eigenvalue": eigenvalues,
    "Explained_Variance_Percent":
        explained_variance_ratio * 100,
    "Cumulative_Variance_Percent":
        cumulative_variance * 100
})

print("\nEIGENVALUES AND EXPLAINED VARIANCE")
print("----------------------------------")
print(eigenvalue_table.round(4).to_string(index=False))

# -------------------------------------------------
# 7. Eigenvector table
# -------------------------------------------------

eigenvector_table = pd.DataFrame(
    eigenvectors,
    index=variables,
    columns=components
)

print("\nEIGENVECTORS")
print("------------")
print(eigenvector_table.round(4))

# -------------------------------------------------
# 8. Calculate principal component scores
# -------------------------------------------------

pc_scores = pd.DataFrame(
    Z.to_numpy() @ eigenvectors,
    columns=components
)

pc_scores.insert(0, "date", df["date"])

# -------------------------------------------------
# 9. Calculate PCA loadings
# -------------------------------------------------

# Correlations between standardized variables
# and principal component scores.

loadings = eigenvectors * np.sqrt(eigenvalues)

loading_table = pd.DataFrame(
    loadings,
    index=variables,
    columns=components
)

print("\nPCA LOADINGS")
print("------------")
print(loading_table.round(4))

# -------------------------------------------------
# 10. Save all results to Excel
# -------------------------------------------------

with pd.ExcelWriter(
    output_file,
    engine="openpyxl"
) as writer:

    df.to_excel(
        writer,
        sheet_name="Original_Data",
        index=False
    )

    Z.to_excel(
        writer,
        sheet_name="Standardized_Data",
        index=False
    )

    cov_matrix.to_excel(
        writer,
        sheet_name="Covariance_Matrix"
    )

    eigenvalue_table.to_excel(
        writer,
        sheet_name="Eigenvalues",
        index=False
    )

    eigenvector_table.to_excel(
        writer,
        sheet_name="Eigenvectors"
    )

    pc_scores.to_excel(
        writer,
        sheet_name="PC_Scores",
        index=False
    )

    loading_table.to_excel(
        writer,
        sheet_name="PCA_Loadings"
    )

# -------------------------------------------------
# 11. Completion message
# -------------------------------------------------

print("\nPCA ANALYSIS COMPLETED SUCCESSFULLY")
print("-----------------------------------")
print("Excel results saved at:")
print(output_file)

print("\nTotal explained variance:")
print(round(explained_variance_ratio.sum() * 100, 4), "%")
