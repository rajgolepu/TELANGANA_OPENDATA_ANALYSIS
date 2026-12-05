# Telangana Open Data | Weather Analytics

An independent data science portfolio project using public weather observations from the Telangana State Development Planning Society. The bundled CSV is named `ts_weatherdata_2023-25.csv`; the notebooks determine actual date coverage from the file.

## Analysis workflow

- [Data collection](weather_analysis_notebooks/webscrape.ipynb): original historical scraping notebook.
- [Data quality and cleaning](weather_analysis_notebooks/data_exploration_and_cleaning.ipynb): schema normalization, duplicate detection, missing values and measurement validation.
- [Exploratory analysis](weather_analysis_notebooks/EDA.ipynb): reporting coverage, district comparisons, seasonality, rainfall and temperature trends.
- [Forecasting experiment](weather_analysis_notebooks/Modeling.ipynb): next-day maximum temperature benchmark, comparing persistence and random forest using chronological validation and a held-out test set.

Shared cleaning and aggregation functions are in [weather_analysis.py](weather_analysis.py).

## Reproduce locally

```bash
git clone https://github.com/rajgolepu/TELANGANA_OPENDATA_ANALYSIS.git
cd TELANGANA_OPENDATA_ANALYSIS
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab
```

Run cleaning, EDA and modeling notebooks in that order. Generated CSV summaries and forecast metrics are written to the ignored `outputs/` directory. The original data collection notebook is historical and is not required to reproduce analysis from the bundled CSV.

## Methodology and limitations

Daily summaries weight reporting mandals equally within districts, then districts equally within the state. They are not area-weighted estimates. Missing observations are not treated as zero, and incomplete months are flagged. Forecast features use only data available at the forecast origin, with chronological holdout and persistence comparison.

The new analysis code is committed without executed results; run the notebooks to obtain actual metrics and figures. No accuracy claim is made. The forecast is an educational historical experiment, not an operational weather advisory.

Data source: [Telangana Open Data](https://data.telangana.gov.in/).

Code license: MIT (see LICENSE); source data remains subject to its original provider's terms.
