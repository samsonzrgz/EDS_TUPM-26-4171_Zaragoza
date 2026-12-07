# Step-by-Step Guide: ENV-05 Final Project (target: about 2 hours)

Your Topic ID: **ENV-05 Heavy Metal Proxies** (TUPM-26-4**1**71 -> Pillar 1; Zaragoza -> Z -> Concept 05)

## Phase 0 (5 min): Run the demo so you know it works
1. Unzip the project to `C:\Users\<you>\Documents\EDS_TUPM-26-4171_Zaragoza` and open the folder in VS Code.
2. Terminal (PowerShell):
```powershell
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
py -c "import secrets; print(secrets.token_hex(32))"
```
3. Paste the printed key after `SECRET_KEY=` in `.env`.
4. `py app.py`, open http://127.0.0.1:5000, click Sign up, create an account, Sign in, click **Run analysis**.
   You'll see the DEMO banner: that data is synthetic and exists only so you can test. **Never submit demo results.**
   (I could not run the Flask layer in my environment, so if any error appears, copy the full traceback to me and I'll fix it.)

## Phase 1 (DONE for you): Dataset = Ganga River PANGAEA Table 1, already configured
The dataset file, `analysis/config.py` and the verification message are already filled in. Skip to Phase 2 step 3 (run `py main.py`).

## (Old text) Phase 1: Get and verify a real dataset
1. Search Kaggle / Mendeley Data / Zenodo / data.gov for: `groundwater heavy metals`, `water quality lead cadmium arsenic`,
   `river water metals pH conductivity`. Do NOT use "Water Potability" (it has no measured metals).
2. Open the CSV and check it has: one or more measured metal columns (with units), pH and/or conductivity/TDS, a group column
   (site, source type, period), ideally a date column, and a few hundred rows. Check the license.
3. Fill in `docs/DATASET_VERIFICATION_MESSAGE.md` and send it to Engr. Madrigal. While waiting, continue with Phase 2.
4. If other students share ENV-05, make your subset unique with a meaningful filter (site, period, source type).

## Phase 2 (15 min): Plug your dataset into the project
1. Save the CSV as `data/raw/water_metals.csv` (or change `data_path`). Delete the demo CSV first.
2. Edit **only** `analysis/config.py`:
   - `dataset_source`, `dataset_license`, `is_demo_data: False`
   - `metal`, `metal_label`, `metal_unit`  (e.g. `"Pb"`, `"Lead (Pb)"`, `"mg/L"`)
   - `indicators`: `{"pH": "pH units", "EC": "uS/cm"}` (first one is the primary; use exact CSV column names)
   - `group_col` (two groups to compare), `animation_group_col` (frames of animation 2, e.g. Site), `time_col` (or `None`)
   - `filters` and `filter_description` (your unique, approved filter). Operators: `in`, `not in`, `==`, `!=`, `>=`, `<=`, `between`
   - `valid_ranges` / `nonnegative` (physically invalid values to exclude; list your actual column names)
3. Run `py main.py`. Read any error message: it names the missing column or empty filter. Fix config, rerun until it prints `OK`.
4. Start the app, Run analysis again, and confirm all 4 graphs, both animations, tables and interpretations appear.
5. Check the numbers make engineering sense (units, group sizes, n after cleaning). Edit `valid_ranges` if your data uses different limits.

## Phase 3 (15 min): Test every graded behavior (this is the demo script too)
| Test | Expected |
|---|---|
| Open /dashboard while signed out | Redirect to Sign in with a message |
| Open /outputs/static/fig1_histogram.png signed out | Redirect to Sign in |
| Sign up with mismatched passwords | Readable error |
| Sign up with an existing email | "already registered" error |
| Sign up properly | Success message, goes to Sign in |
| Sign in with a wrong password | "Invalid email or password." |
| Sign in correctly | Dashboard opens |
| Run analysis | Success message, tables/graphs update |
| Rename the CSV temporarily, Run analysis | Readable "dataset not found" message (no crash page) |
| Play and Pause both animations | Works inside the dashboard |
| Sign out | Animated "You're signed out" page with Sign in link |
| Press Back / open /dashboard after sign-out | Requires sign-in again |
Take screenshots of: sign up, sign in, dashboard (top, graphs, animation), data page, sign out. Hide emails/passwords/secret key.

## Phase 4 (30-40 min): Paper
1. Open `docs/PAPER_TEMPLATE.md`. Download the official IEEE Word template (two-column) from the IEEE website.
2. Copy numbers from the dashboard / `outputs/tables/results.json`. Do not retype from memory.
3. Find 5+ real academic papers (Google Scholar) for the literature review; add dataset and software citations. Verify each reference exists.
4. Insert the 4 graphs, a multi-panel figure of animation frames (screenshot a few frames from each animation), app screenshots, a pipeline diagram.
5. Use `timing` in results.json for the processing time (say: dataset size, your machine, scope = load to export).
6. Check 6-10 pages and the 150-250-word abstract. Export PDF: `Zaragoza_TUPM-26-4171_IEEE_Paper.pdf`.

## Phase 5 (15 min): GitHub and submission
```powershell
git init
git add .
git commit -m "Activity 10 foundation + ENV-05 research pipeline"
```
1. Create a **public** GitHub repo named `EDS_TUPM-26-4171_Zaragoza` (use the exact naming format your instructor wants:
   `EDS_[StudentNumber]_[Surname]`; confirm whether the "TUPM-" prefix is included).
2. Then:
```powershell
git branch -M main
git remote add origin https://github.com/<your-username>/EDS_TUPM-26-4171_Zaragoza.git
git push -u origin main
```
3. Make several meaningful commits (the guide expects development history), e.g. after Phase 2, after testing, after README edits.
4. Confirm `.env`, `venv/`, and `instance/` are NOT in the repo (`.gitignore` handles it).
5. Finish the README placeholders (dataset URL, license, variables, filter).
6. Make the ZIP `EDS_TUPM-26-4171_Zaragoza.zip` of the project **without** `venv/`, `.env`, `instance/`. Include `data/` (if the license allows), `outputs/`, `requirements.txt`, README.
7. Submit to LMS: the paper PDF, the ZIP, the GitHub URL.

## Final checklist
- [ ] Real approved dataset; `is_demo_data` is False; no demo CSV left
- [ ] 3+ static graphs and 2 animations show in the app and exist in `outputs/`
- [ ] Paper numbers match the dashboard; same filter and definitions
- [ ] Sign up, sign in, sign out, protected URLs tested
- [ ] Fresh-environment test: new folder, new venv, `pip install -r requirements.txt`, `py app.py` works
- [ ] README complete; no secrets; public repo link works

## Troubleshooting
- `ModuleNotFoundError`: activate the venv, then `pip install -r requirements.txt`.
- "Required column(s) missing": a name in `config.py` doesn't match the CSV header exactly (case-sensitive).
- "The filter left no rows": check filter values against actual CSV values (spelling, date format).
- Animation iframe blank: rerun analysis; check `outputs/animations/` has two HTML files.
- 400 Bad Request / "form expired": reload the page and resubmit (CSRF token timed out).
- Dataset has no metal columns: pick another dataset; ENV-05 requires measured metal values.

## Demo talking points
Retained from Activity 10 (Flask structure, models, forms, login, templates); new (analysis package, dashboard, animated auth, CSRF logout);
show one function in `analysis/stats.py` and explain ddof, skewness and IQR; show a cleaning-summary row count; explain why results are associations only.
