
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# -----------------------------------------
# 1. Project paths
# -----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

excel_file = BASE_DIR / "Pakistan_PCA_Results_2015_2024.xlsx"

output_dir = BASE_DIR / "03_Visualizations"
output_dir.mkdir(exist_ok=True)

if not excel_file.exists():
    raise FileNotFoundError(f"PCA Excel file not found: {excel_file}")

# -----------------------------------------
# 2. Load PCA results
# -----------------------------------------

eigenvalues = pd.read_excel(
    excel_file,
    sheet_name="Eigenvalues"
)

scores = pd.read_excel(
    excel_file,
    sheet_name="PC_Scores"
)

loadings = pd.read_excel(
    excel_file,
    sheet_name="PCA_Loadings",
    index_col=0
)

scores["date"] = pd.to_datetime(scores["date"])

# -----------------------------------------
# 3. Scree plot
# -----------------------------------------

plt.figure(figsize=(9, 5))

plt.plot(
    eigenvalues["Principal_Component"],
    eigenvalues["Eigenvalue"],
    marker="o",
    linewidth=2
)

plt.title("Scree Plot of Climate Variables")
plt.xlabel("Principal Components")
plt.ylabel("Eigenvalue")
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    output_dir / "01_Scree_Plot.png",
    dpi=300
)

plt.close()

# -----------------------------------------
# 4. Cumulative explained variance
# -----------------------------------------

plt.figure(figsize=(9, 5))

plt.plot(
    eigenvalues["Principal_Component"],
    eigenvalues["Cumulative_Variance_Percent"],
    marker="o",
    linewidth=2
)

plt.axhline(
    y=90,
    linestyle="--",
    label="90% variance"
)

plt.title("Cumulative Explained Variance")
plt.xlabel("Principal Components")
plt.ylabel("Cumulative Variance (%)")
plt.ylim(0, 105)
plt.grid(True, alpha=0.3)
plt.legend()

plt.tight_layout()

plt.savefig(
    output_dir / "02_Cumulative_Variance.png",
    dpi=300
)

plt.close()

# -----------------------------------------
# 5. PC1 vs PC2 scatter plot
# -----------------------------------------

plt.figure(figsize=(9, 6))

scatter = plt.scatter(
    scores["PC1"],
    scores["PC2"],
    c=scores["date"].dt.year,
    cmap="viridis",
    alpha=0.8
)

plt.colorbar(
    scatter,
    label="Year"
)

plt.title("Monthly Climate Observations: PC1 vs PC2")
plt.xlabel("Principal Component 1")
plt.ylabel("Principal Component 2")
plt.grid(True, alpha=0.3)

plt.tight_layout()

plt.savefig(
    output_dir / "03_PC1_PC2_Scatter.png",
    dpi=300
)

plt.close()

# -----------------------------------------
# 6. PCA Loadings heatmap
# -----------------------------------------

plt.figure(figsize=(11, 6))

plt.imshow(
    loadings.to_numpy(),
    cmap="RdBu_r",
    aspect="auto",
    vmin=-1,
    vmax=1
)

plt.colorbar(
    label="PCA Loading"
)

plt.xticks(
    range(len(loadings.columns)),
    loadings.columns
)

plt.yticks(
    range(len(loadings.index)),
    loadings.index
)

plt.title("PCA Loadings Heatmap")
plt.xlabel("Principal Components")
plt.ylabel("Climate Variables")

# Display numerical loading values

for i in range(len(loadings.index)):
    for j in range(len(loadings.columns)):
        plt.text(
            j,
            i,
            f"{loadings.iloc[i, j]:.2f}",
            ha="center",
            va="center",
            fontsize=8
        )

plt.tight_layout()

plt.savefig(
    output_dir / "04_PCA_Loadings.png",
    dpi=300
)

plt.close()

# -----------------------------------------
# 7. Completion message
# -----------------------------------------

print("\nPCA VISUALIZATIONS CREATED SUCCESSFULLY")
print("---------------------------------------")

print("Output folder:", output_dir)

print("\nGenerated graphs:")

print("1. 01_Scree_Plot.png")
print("2. 02_Cumulative_Variance.png")
print("3. 03_PC1_PC2_Scatter.png")
print("4. 04_PCA_Loadings.png")
