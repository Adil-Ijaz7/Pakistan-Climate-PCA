
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# -----------------------------------------
# 1. Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

excel_file = BASE_DIR / "Pakistan_PCA_Results_2015_2024.xlsx"

output_dir = BASE_DIR / "03_Visualizations"
output_dir.mkdir(exist_ok=True)

# -----------------------------------------
# 2. Read PCA eigenvalues and eigenvectors
# -----------------------------------------

eigenvalues = pd.read_excel(
    excel_file,
    sheet_name="Eigenvalues"
)

eigenvectors = pd.read_excel(
    excel_file,
    sheet_name="Eigenvectors",
    index_col=0
)

# -----------------------------------------
# 3. Calculate component loadings
# -----------------------------------------

sqrt_eigenvalues = np.sqrt(
    eigenvalues["Eigenvalue"].to_numpy()
)

loadings = eigenvectors.copy()

for i, column in enumerate(loadings.columns):
    loadings[column] = (
        loadings[column] * sqrt_eigenvalues[i]
    )

print("\nPCA LOADINGS")
print("------------")
print(loadings.round(4))

# -----------------------------------------
# 4. Save loadings in Excel
# -----------------------------------------

with pd.ExcelWriter(
    excel_file,
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace"
) as writer:

    loadings.to_excel(
        writer,
        sheet_name="PCA_Loadings"
    )

# -----------------------------------------
# 5. Plot loadings for PC1 and PC2
# -----------------------------------------

plot_data = loadings[["PC1", "PC2"]]

ax = plot_data.plot(
    kind="bar",
    figsize=(11, 6)
)

ax.set_title("PCA Loadings of Climate Variables")
ax.set_xlabel("Climate Variables")
ax.set_ylabel("Component Loading")
ax.axhline(0, linewidth=0.8)
ax.grid(axis="y", alpha=0.3)
ax.legend(title="Components")

plt.xticks(rotation=30, ha="right")
plt.tight_layout()

plt.savefig(
    output_dir / "04_PCA_Loadings.png",
    dpi=300
)

plt.show()

print("\nPCA LOADINGS CALCULATED SUCCESSFULLY")
print("Excel sheet added: PCA_Loadings")
print("Graph saved: 04_PCA_Loadings.png")
