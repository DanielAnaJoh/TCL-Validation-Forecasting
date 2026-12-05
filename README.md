# Forecasting metro station validations in Lyon

**DS-PAP — Data Science: Principles and Applications (2026–2027)**  
**Group:** Daniel Ananou-Johansson, Malo Blond, Morgane Jouannic, Emma Lafage

## Project overview

This project analyses ticket validations on Lyon's TCL public transport network and investigates whether hourly metro-station demand can be forecast at two horizons:

- **D+1 (day-ahead):** predict each hour of the following day using calendar information and previously observed validations.
- **H+1 (hour-ahead):** predict the next hour using the same information plus demand observed during the most recently completed hour.

We compare simple historical reference methods with linear regression and random forest regression. K-means clustering is used to identify station demand profiles and examine whether forecast accuracy differs across groups of stations.

The main forecasting study covers **40 metro stations** and focuses on **regular working days**, excluding school and public holidays, selected special events, identified missing-data days and the COVID-19 disruption period. The analysis uses hourly intervals starting between 05:00 and 23:00.

## Repository structure

```text
.
├── README.md
├── requirements.txt
├── notebooks/
│   └── projet_TCL_validations.ipynb
├── src/
│   └── tcl_utils.py
└── report/
    └── DSPAP.pdf
```

- **`notebooks/projet_TCL_validations.ipynb`** contains the data preparation, exploratory analysis, forecasting experiments, clustering, figures and interpretations.
- **`src/tcl_utils.py`** provides reusable functions for evaluation metrics, historical baselines and day-level bootstrap analysis. The notebook is self-contained and does not require this module to run.
- **`report/DSPAP.pdf`** presents the research question, methodology, results and limitations.
- **`requirements.txt`** lists the principal Python dependencies.

## Data

The project uses the **TCL ticket validation dataset distributed for the course**, covering 1 November 2019 to 30 March 2020. The source files provide 15-minute validation counts for metro, tramway and bus, together with station/stop reference tables. The analyses focus on metro stations, while the initial exploration also compares transport modes.

The data files are not included in this repository. To run the notebook, place the course-supplied files in the following structure at the **repository root**:

```text
public_transport/
└── validation_individuelle/
    ├── subway_indiv_15min/
    │   └── subway_indiv_15min.csv
    ├── tramway_indiv_15min/
    │   └── tramway_indiv_15min.csv
    ├── bus_indiv_15min/
    │   └── bus_indiv_15min.csv
    ├── ref_subway.csv
    └── ref_tram_bus.csv
```

The metro CSV and reference files are necessary for the main analysis. The bus and tramway CSVs are used in the initial comparison of transport modes. The original filenames should be preserved.

## Requirements and execution

Python **3.11** is recommended. From the repository root, create a virtual environment and install the dependencies:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Then install the dependencies and launch JupyterLab:

```bash
python -m pip install -r requirements.txt
jupyter lab
```

Open `notebooks/projet_TCL_validations.ipynb` and select **Kernel → Restart Kernel and Run All Cells**. The notebook checks for the data directory relative to the repository root or the `notebooks/` folder. Random seeds are fixed where applicable to support reproducibility.

## Methods and evaluation

The original 15-minute validation counts are aggregated to station-hour observations. Potential collection gaps are distinguished from hours with no recorded validations. For the main forecasting experiment, we create historical features using comparable days and previously observed demand, and divide observations chronologically into training, validation and test periods.

The methods considered are:

- **Historical baselines:** previous comparable day, previous comparable week, a mean of four recent comparable weekdays, and an hour-ahead adjustment based on the previous hour.
- **Supervised regression:** ordinary least-squares linear regression and random forest regression, with model settings assessed on a validation period.
- **Station clustering:** K-means on normalized hourly profiles, with silhouette and stability analyses.

Forecasts are evaluated using **MAE, RMSE, WAPE and signed bias**. A bootstrap that resamples entire days is used to assess the variability of differences in forecasting accuracy. Results are also examined by hour, station and station cluster. Additional experiments investigate performance outside regular working-day conditions.

## Main findings

On the February 2020 test period, the historical average of recent comparable weekdays achieved a **6.80% WAPE** for day-ahead forecasts. More complex models did not clearly improve on this baseline at the D+1 horizon. For H+1, the random forest achieved a **6.37% WAPE**, compared with **6.80%** for the historical baseline. The K-means analysis identified three interpretable hourly-demand profiles, with some differences in forecasting accuracy across station groups.

These results describe the study's test period and should not be assumed to generalize to other seasons or exceptional operating conditions. In particular, hour-ahead forecasting assumes that validation totals from the most recently completed hour are available at prediction time.

## Limitations

The dataset covers only five months, records validations rather than complete origin–destination journeys, and does not include weather, disruptions or event information. The main models are trained on regular working days; performance is less reliable during exceptional periods, notably the COVID-19 disruption. The independent test period is also relatively short.
