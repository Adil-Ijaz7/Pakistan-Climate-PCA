# Pakistan Climate PCA (2015–2024)

Principal Component Analysis (PCA) pipeline and interactive Streamlit dashboard exploring 120 monthly Pakistan-wide climate observations from **January 2015 to December 2024**, combining **CHIRPS** rainfall with **ERA5-Land** meteorological variables.

## Quick Start — Interactive Dashboard

1. Install Python 3.10 or newer.
2. Install frontend dependencies:
   ```bash
   python -m pip install -r requirements-frontend.txt
   ```
3. Run the Streamlit app:
   ```bash
   python -m streamlit run app.py
   ```
4. Open the local URL printed in the terminal (usually `http://localhost:8501`).

### Dashboard Features (`app.py`)
- Year range filtering and national rainfall/temperature trends
- Seasonal summary and monthly climate explorer with CSV downloads
- PCA explained variance (scree & cumulative), PC1/PC2 score scatter, loading heatmap, and variable correlations
- Side-by-side comparison of **raw monthly PCA** vs. **seasonally adjusted anomaly PCA**

## Verified Baseline PCA Results

Calculated from `01_Data/Pakistan_Combined_Climate_Data_2015_2024.csv` (120 months × 6 standardized variables) via `Scripts/perform_pca.py`:

| Component | Eigenvalue | Explained Variance | Cumulative Variance |
| --- | ---: | ---: | ---: |
| PC1 | 4.4472 | 74.1201% | 74.1201% |
| PC2 | 1.0753 | 17.9217% | 92.0417% |
| PC3 | 0.2699 | 4.4988% | 96.5406% |
| PC4 | 0.1231 | 2.0519% | 98.5925% |
| PC5 | 0.0614 | 1.0230% | 99.6154% |
| PC6 | 0.0231 | 0.3846% | 100.0000% |

## Visualizations

| Scree Plot | Cumulative Explained Variance |
| :---: | :---: |
| ![Scree Plot](03_Visualizations/01_Scree_Plot.png) | ![Cumulative Variance](03_Visualizations/02_Cumulative_Variance.png) |

| PC1 vs PC2 Scatter | PCA Loadings |
| :---: | :---: |
| ![PC1 vs PC2 Scatter](03_Visualizations/03_PC1_PC2_Scatter.png) | ![PCA Loadings](03_Visualizations/04_PCA_Loadings.png) |

## Pipeline Scripts (`Scripts/`)

- `prepare_era5_pakistan.py` — Extracts and cosine-latitude-weights ERA5-Land variables (`t2m`, `d2m`, `sp`, `u10`, `v10`) within `01_Data/pakistan_boundary.geojson` *(requires the raw ERA5 `.nc` file in `01_Data/`, excluded from Git via `.gitignore`)*.
- `combine_datasets.py` — Merges monthly CHIRPS rainfall and ERA5-Land CSVs into `01_Data/Pakistan_Combined_Climate_Data_2015_2024.csv`.
- `perform_pca.py` — Standardizes variables, runs eigen-decomposition, and writes `Pakistan_PCA_Results_2015_2024.xlsx`.
- `calculate_pca_loadings.py` — Computes and inspects PCA variable loadings.
- `create_pca_visualizations.py` — Generates static charts in `03_Visualizations/`.

## Project Structure

```text
├── app.py                                       # Interactive Streamlit dashboard
├── requirements-frontend.txt                    # Dashboard dependencies
├── IMPROVEMENT_REVIEW.md                        # Technical audit & research notes
├── Pakistan_PCA_Results_2015_2024.xlsx          # Exported PCA tables
├── Pakistan_Climate_PCA_Final_Report.pdf        # Final report (PDF)
├── 01_Data/
│   ├── Pakistan_Combined_Climate_Data_2015_2024.csv
│   ├── ERA5_Pakistan_Monthly_2015_2024.csv
│   ├── Pakistan_CHIRPS_Monthly_Sum_2015_2024.csv
│   └── pakistan_boundary.geojson
├── 03_Visualizations/                           # Static PCA plots
└── Scripts/                                     # Data prep, PCA & plotting scripts
```

## Scope & Limitations

- The combined dataset contains **national monthly summaries**, not province-level or grid-cell observations.
- Raw monthly PCA captures strong annual seasonality alongside interannual variability; use the dashboard's **seasonally adjusted anomaly PCA** view to inspect non-seasonal patterns.
- See `IMPROVEMENT_REVIEW.md` for full methodological notes and recommendations.
