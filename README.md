# Types of incidents by neighbourhood (AFC)

Data Analysis course, SE3C, academic year 2026-2027.
Author: DJEUKUI TANKOUA Ruydard Rolston (N° 22). Instructor: M. Kapnang Rufus.

## Problem
Local authorities and security services need to know **which types of incidents are
over-represented in which neighbourhoods**, to decide where to focus prevention and
resources. This project applies Correspondence Analysis (AFC) to a table
*neighbourhoods x incident types*. A web application takes the incident counts of a
**new neighbourhood** and predicts its position on the factorial map and its most
over-represented incident types, with the standardised residuals as the explanation.

## Data (simulated)
`data/incidents.csv`: 12 neighbourhoods of Yaounde x 6 incident types (theft, burglary,
assault, road accident, fire, vandalism), grand total 1562.

**The data are SIMULATED** (`src/simulate_data.py`, random seed 42). Neighbourhood names are
real but the counts are not official statistics. Generating assumptions and the data
dictionary are in [`data/README.md`](data/README.md).

## Method
1. Contingency table with margins, row and column profiles.
2. Chi-square test of independence and Cramér's V.
3. Eigenvalues and inertia via SVD (total inertia = χ²/n), choice of axes
   (eigenvalue above the mean eigenvalue).
4. Coordinates, contributions and quality of representation (cos²); map of rows and columns.
5. **Prediction**: a new neighbourhood is converted to a profile and projected with the
   transition formula `F = profile · G / √λ`. The application returns its coordinates, the most
   over-represented incident types (standardised residuals, threshold ±1.96) and the closest
   known neighbourhoods.

## Installation and run
```bash
git clone https://github.com/RuydardRolston/da-project-22-djeukui.git
cd da-project-22-djeukui
python -m venv .venv
source .venv/Scripts/activate        # Windows Git Bash  (Linux/Mac: source .venv/bin/activate)
python -m pip install -r requirements.txt

python src/simulate_data.py          # (optional) regenerate the data
python src/analysis.py               # analysis, figures, saved model
python src/validation.py             # validation report
python -m pytest                     # tests of data, analysis, prediction
python backend/manage.py test incidents_api   # tests of the REST API
python backend/manage.py runserver   # Django REST API + client page on http://127.0.0.1:8000/
```
An alternative Streamlit interface is also available: `python -m streamlit run app/streamlit_app.py`.
The saved model `models/ca_model.joblib` is loaded by the application; it is not recomputed
at each request.

## REST API (Django REST Framework)
| Endpoint | Description |
|---|---|
| `GET /api/health/` | `{"status": "ok"}` |
| `GET /api/info/` | Description of the model and of the expected fields |
| `GET /api/map/` | Coordinates used to draw the factorial map |
| `POST /api/predict/` | JSON body with one number per incident type; returns the prediction |

```bash
curl -X POST http://127.0.0.1:8000/api/predict/ -H "Content-Type: application/json" \
  -d '{"Theft":30,"Burglary":10,"Assault":15,"Road accident":55,"Fire":6,"Vandalism":9}'
```
The model is loaded once from `models/ca_model.joblib` by `backend/incidents_api/services.py`
(it calls `src/predict.py`). Wrong input (missing, negative, text, boolean, unknown field, all zeros,
body that is not JSON) returns HTTP 400 with a clear JSON message.
The page at `http://127.0.0.1:8000/` is a small client of this API.

## Example of use
Open the client page (http://127.0.0.1:8000/), enter for example
`Theft 30, Burglary 10, Assault 15, Road accident 55, Fire 6, Vandalism 9` and click **Predict**.
Result: *Road accident* is over-represented (residual +5.83); the new neighbourhood is drawn on
the map next to Nkolbisson, Mendong and Mvan.

![Factorial map](reports/figures/ca_map.png)

*(Add a screenshot of the application here: `reports/figures/app_screenshot.png`.)*

Input checks: negative numbers, missing values, text, all-zero input and unknown incident
types all give a clear error message and never crash the application.

## Results
- χ² = 568.55 (dof = 55, p < 0.001), Cramér's V = 0.27: neighbourhoods and incident types are linked.
- Axis 1 (40.6%): road accidents (Mvan, Mendong, Nkolbisson) versus the other incidents.
- Axis 2 (32.4%): fire (Melen, Ekounou, Essos) versus burglary (Bastos, Nlongkak).
- Axis 3 (23.4%): theft (Mokolo, Briqueterie) versus burglary and fire.
- Validation: 12/12 known neighbourhoods land on their own position; in leave-one-out, the
  most over-represented incident is correct 12/12 and the nearest neighbourhood 11/12
  ([`reports/validation_report.md`](reports/validation_report.md)).
- Full interpretation: [`reports/report.md`](reports/report.md).

## Limits
- Simulated data: conclusions describe the model, not the real city.
- Only 12 neighbourhoods and 6 incident types; a new neighbourhood very different from these
  (or with fewer than 30 incidents) is positioned with low reliability. The application warns about it.
- Standardised residuals depend on the total: if percentages are entered, the total is 100.

## Repository structure
```
data/        incidents.csv and data dictionary (data/README.md)
src/         simulate_data.py, preparation.py, analysis.py, predict.py, validation.py
backend/     Django project (config/) and REST API app (incidents_api/)
app/         streamlit_app.py (alternative interface)
models/      ca_model.joblib (saved parameters)
tests/       test_project.py (pytest)
reports/     report.md, validation_report.md, figures/, tables/
```
