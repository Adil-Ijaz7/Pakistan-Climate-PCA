# Technical and research review — Pakistan Rainfall PCA Project

## Overall assessment

The project has a coherent introductory PCA workflow. It combines a 120-month Pakistan-wide climate series (January 2015–December 2024), standardizes six variables using sample standard deviations, forms the sample covariance matrix, and performs eigen-decomposition. The reported two-component result is reproducible from the supplied combined CSV.

## Verified PCA result

Recalculation from `01_Data/Pakistan_Combined_Climate_Data_2015_2024.csv` using the same sample-standard-deviation standardization and `numpy.linalg.eigh` approach as `Scripts/perform_pca.py` gives:

| Component | Eigenvalue | Explained variance | Cumulative variance |
|---|---:|---:|---:|
| PC1 | 4.4472 | 74.1201% | 74.1201% |
| PC2 | 1.0753 | 17.9217% | 92.0417% |
| PC3 | 0.2699 | 4.4988% | 96.5406% |
| PC4 | 0.1231 | 2.0519% | 98.5925% |
| PC5 | 0.0614 | 1.0230% | 99.6154% |
| PC6 | 0.0231 | 0.3846% | 100.0000% |

**PC1 + PC2 = 92.0417%; the reported 92.04% is correct for the supplied combined CSV.**

## What is working well

1. CHIRPS and ERA5-Land monthly series are merged on a parsed monthly date.
2. The merge script checks duplicate dates, row count, and missing values.
3. PCA standardizes variables, forms the sample covariance matrix, sorts eigenvalues descending, and calculates scores from ordered eigenvectors.
4. The loading formula `eigenvectors * sqrt(eigenvalues)` is appropriate for this standardized PCA setup.
5. The Excel workbook preserves original/standardized data, covariance, eigenvalues, eigenvectors, scores, and loadings.
6. The report appropriately says PCA is exploratory and does not establish causation or forecast weather.

## Important issues and improvements

### 1. The data are national monthly averages, not spatial observations
The combined CSV has 120 rows and six climate variables. Each row is one month, and each variable is already summarized across Pakistan. Therefore, this PCA cannot compare provinces or identify grid-cell climate regimes. A province-level map cannot be justified from this CSV. Keep the current national-level analysis as the baseline; build a separate province-by-month or grid-cell dataset if regional analysis is required.

### 2. Seasonality may dominate PCA
The original PCA is performed on raw monthly values without removing the annual seasonal cycle. The recurring seasonal cycle can contribute substantially to leading components. Report both (a) raw monthly PCA, which includes seasonal and interannual variation, and (b) seasonally adjusted anomaly PCA, where each calendar month's mean is subtracted variable-by-variable before standardization. Compare variance ratios and loading patterns; do not silently replace the original result.

### 3. Spatial averaging differs between CHIRPS and ERA5-Land
The updated report says CHIRPS monthly pixel totals are averaged spatially without area weighting, while ERA5-Land uses cosine-latitude weights on selected grid-cell centres. These are not identical spatial aggregation methods. Prefer a consistent area-weighted approach for both, ideally accounting for fractional overlap of boundary cells. Until then, retain this limitation prominently.

### 4. CHIRPS extraction script is missing
The ZIP contains the derived CHIRPS monthly CSV but not the script that converts daily CHIRPS data into monthly pixel totals and spatially averages them. Add that script, source asset identifiers, date range, boundary version, aggregation procedure, and units for full reproducibility.

### 5. ERA5 boundary selection is approximate
`prepare_era5_pakistan.py` selects grid-cell centres using `contains_xy` and weights them by cosine latitude. This is a reasonable student-project approximation but does not account for partial grid-cell overlap at the boundary. Confirm and document the GeoJSON CRS as EPSG:4326 and record the number of included cells.

### 6. Surface pressure needs careful interpretation
The variable is ERA5-Land surface pressure converted from Pa to hPa. It is not mean sea-level pressure. A national mean is affected by Pakistan's terrain elevation; avoid interpreting it as a direct measure of synoptic pressure systems without additional analysis.

### 7. Wind components are not wind speed
U10 and V10 are signed eastward and northward vector components. Their spatial averages can cancel opposing winds. If mean local wind speed is required, calculate `sqrt(u10**2 + v10**2)` at grid-cell level before spatial averaging. This is a different derived variable; do not calculate magnitude only after averaging national U and V if the objective is mean local wind speed.

### 8. Report versions must be synchronized
The PDF report says the CHIRPS aggregation unit needs confirmation, while the updated DOCX states monthly accumulated rainfall in mm/month and describes the processing. Choose one final report and make abstract, variable table, limitations, conclusion, and appendix consistent. Keep the spatial-weighting limitation even after confirming the rainfall unit.

### 9. Reproducibility and code organization
The ZIP has no clear project README or dependency file. `check_chirps_data.py` references a CHIRPS filename that is not present in the ZIP. Add a README with exact run order, dependency files for the analysis pipeline and frontend, source-data provenance, date continuity checks, and package versions. Move exploratory diagnostics to an archive folder or label them clearly.

## Current PCA interpretation

The current supplied CSV gives these first-two-component loadings (rounded):

| Variable | PC1 | PC2 |
|---|---:|---:|
| Rainfall | -0.5737 | -0.7593 |
| Temperature | -0.9467 | 0.1895 |
| Dewpoint | -0.9429 | -0.2164 |
| Surface pressure | 0.9796 | -0.0258 |
| Eastward wind U10 | -0.6819 | 0.6444 |
| Northward wind V10 | -0.9531 | -0.0047 |

PC1 contrasts surface pressure with the other strongly loaded variables, especially temperature, dewpoint, and V10. PC2 is primarily a contrast involving rainfall and U10. The sign of an entire PC is arbitrary; flipping all loadings and scores for a component does not change the solution. Interpret relative signs and magnitudes, not absolute sign alone.

## Priority order

1. Keep and document the verified baseline PCA.
2. Add seasonally adjusted PCA and compare it with raw PCA.
3. Add the missing CHIRPS extraction/provenance script.
4. Make CHIRPS and ERA5 spatial averaging methods more consistent.
5. Only then attempt province/grid-cell spatial analysis.
6. Use `app.py` as the interactive frontend.

## Frontend added

`app.py` is a Streamlit dashboard with year filtering, rainfall and temperature trends, seasonal summary, explained variance, PC1/PC2 scatter, loading heatmap, correlation heatmap, data explorer, CSV downloads, and raw versus seasonally adjusted PCA. It is an exploration layer and does not modify the source dataset or claim that national-average data supports province-level mapping.
