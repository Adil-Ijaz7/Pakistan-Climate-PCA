# Pakistan Climate Analytics — Interactive frontend

## Run the dashboard

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Run `python -m pip install -r requirements-frontend.txt`.
4. Run `python -m streamlit run app.py`.
5. Open the local URL printed in the terminal (usually http://localhost:8501).

The dashboard reads `01_Data/Pakistan_Combined_Climate_Data_2015_2024.csv` and includes year filtering, national rainfall/temperature trends, a seasonal summary, PCA explained variance, PC1/PC2 scores, loadings, correlations, a data explorer, CSV downloads, and raw versus seasonally adjusted PCA.

**Scope:** the combined file contains monthly Pakistan-wide spatial summaries, not province-level or grid-cell observations. The dashboard intentionally does not create province choropleths or claim regional differences.

The original pipeline scripts remain in `Scripts/`. See `IMPROVEMENT_REVIEW.md` for the technical audit and recommended research improvements.
