# EDS_TUPM-26-4171_Zaragoza: Engineering Data Analytics Web Application

**Topic ID:** ENV-05 Heavy Metal Proxies (Pillar 1 Environmental Engineering, Concept 05)
**Course:** Computer Programming 1, TUP Manila | **Student:** Zaragoza, TUPM-26-4171

## Dataset
- Source: Boral, S., Sen, I. S., Tripathi, A., Sharma, B., Dhar, S. (2020). *Table 1: Sampling locations, date, season, physico-chemical parameters and dissolved trace element concentrations of river water samples, Ganga basin.* PANGAEA. https://doi.org/10.1594/PANGAEA.921892
- License: CC BY 4.0 (attribution required). Original file included at `data/raw/Ganga_Tab1.tab` (tab-delimited with a PANGAEA metadata header, read directly by the app).
- Variables: dissolved As (ug/L); pH (pH units); EC (uS/cm); Temp (deg C); Season (group); Site (animation frames); Date/Time; Sect (river section).
- Unique filter: Sect == "D/S" (downstream samples), because pH/EC/Temp were measured only at downstream and time-series sites. 243 raw rows -> 58 after filter -> 55 after cleaning.
- Re-download: open the DOI above, "Download dataset as tab-delimited text" (UTF-8), save as `data/raw/Ganga_Tab1.tab`.

## Retained from Activity 10
Flask structure, `models.py` (User), `forms.py` (Flask-WTF), Flask-Login sessions, password hashing, SQLite via
Flask-SQLAlchemy, Jinja2 template inheritance (`base.html`), protected-page pattern (student list -> research dashboard).

## New in the final project
Animated Sign In / Sign Up / Sign Out pages; password-confirmation and duplicate-account validation; POST+CSRF logout;
`analysis/` package (load, standardize, filter, clean, NumPy statistics, plots, animations); protected dashboard,
data view and output downloads; error handling for file, column, empty-subset and insufficient-data cases.

## Setup (Windows PowerShell)
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then edit .env and set SECRET_KEY (see below)
```
Generate a secret key: `py -c "import secrets; print(secrets.token_hex(32))"` and paste it after `SECRET_KEY=` in `.env`.
`.env` is git-ignored. If it is missing the app still runs with a temporary key (sessions reset on restart).

## Database initialization
Automatic. On first launch `instance/app.db` is created **empty** (no accounts are included).

## Run
```powershell
py app.py
```
Open http://127.0.0.1:5000/

## Create an account
Open **Sign up**, enter an email, a password (8+ characters with a letter and a number), confirm it, then **Sign in**.

## Regenerate the analysis
Sign in, open **Dashboard**, click **Run analysis / Refresh results**. Or from a terminal: `py main.py`.
Outputs: `outputs/static/` (4 PNG graphs), `outputs/animations/` (2 HTML animations), `outputs/tables/` (JSON/CSV),
`data/cleaned/cleaned_data.csv`. Output files are served only to signed-in users.

## Visualization playback
The dashboard embeds both animations. Use **Play** and **Pause** under each plot (Matplotlib `to_jshtml`, no plugins).

## Data placement
Put the approved CSV at the path in `analysis/config.py` (`data_path`). If the license forbids redistribution, keep it
out of Git and document the exact download and subset steps here.

## Known limitations
- Associations only; no causal or predictive claims, no model training.
- Results describe the filtered sample only. Statistical outliers are flagged, not removed.
- Animation 1 is chronological only when the dataset has a valid date column (otherwise labeled row order).
- SQLite and a single-process dev server are for demonstration, not production.

## Acknowledgements
Application foundation: TUP ECE *Activity 10: Building Web Applications with Flask* (Madrigal). Libraries: Flask, Flask-WTF,
Flask-SQLAlchemy, Flask-Login, pandas, NumPy, Matplotlib.
