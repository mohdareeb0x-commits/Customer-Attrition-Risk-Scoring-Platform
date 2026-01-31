# ML-Powered Customer Attrition Risk Scoring Platform

A web application for predicting customer churn (attrition) risk using trained XGBoost models. Supports single-customer form predictions and batch CSV uploads with validation, summary statistics, and downloadable results.

**Developer:** Mohd Areeb

---

## Overview

This platform provides **ML-powered customer churn risk scoring** for banking/customer analytics. Users can:

- **Form Prediction** — Enter a single customer’s features and get churn probability plus a risk level (Low / Medium / High).
- **Batch Upload** — Upload a CSV with many customers, validate columns and values, run predictions, and download a CSV with `ChurnProbability` and `RiskLevel` added.
- **Documentation** — In-app API reference, request schemas, and model details.

Two model versions are available: **v1** (XGBRFClassifier) and **v2** (XGBClassifier), both trained on the Churn Modelling dataset and exposed via a FastAPI backend with Jinja2-rendered HTML frontend.

---

## Features

- **Single prediction** — JSON API and web form for one customer.
- **Batch prediction** — CSV upload with server-side validation (columns, value ranges).
- **Risk levels** — Low (probability ≤ 0.4), Medium (0.4–0.6), High (> 0.6).
- **Summary stats** — Total records, high/medium/low risk counts, churn rate after batch run.
- **Download results** — Batch output CSV with original columns plus `ChurnProbability` and `RiskLevel`.
- **Docs page** — Overview of endpoints, request/response formats, and model info.

---

## Tech Stack

| Layer       | Technology                                |
|-------------|-------------------------------------------|
| Backend     | FastAPI, Python 3.12+                     |
| ML          | XGBoost, scikit-learn, joblib             |
| Data        | pandas, NumPy                             |
| Frontend    | Jinja2 templates, Bootstrap 5, vanilla JS |
| Server      | Uvicorn                                   |
| Package mgmt| uv / pyproject.toml                       |

---

## Project Structure

```
sample/
├── app/
│   └── app.py              # FastAPI app, form + batch predict & validation endpoints
├── router/
│   └── routes.py           # Page routes: /, /form, /batch, /documentation
├── schemas/
│   └── schema.py           # Pydantic model for form prediction request
├── validation/
│   └── validator.py        # CSV column and value validation
├── models/
│   ├── model_v1.pkl        # XGBRFClassifier (v1)
│   └── model_v2.pkl        # XGBClassifier (v2)
├── templates/
│   ├── index.html          # Home
│   ├── form.html           # Form prediction page
│   ├── batch.html          # Batch upload page
│   ├── docs.html           # Documentation page
│   └── index/
│       ├── css/styles.css
│       └── js/
│           ├── scripts.js
│           ├── form.js     # Form prediction UI
│           ├── newres.js   # Batch upload flow (validate → download → detail)
│           ├── response.js # Docs page script
│           └── batch.js
├── main.py                 # Entry: uvicorn run
├── pyproject.toml           # Dependencies (FastAPI, joblib, pandas, xgboost, etc.)
├── uv.lock                  # Lock file (if using uv)
├── BankChurn.ipynb          # Notebook for training and saving models
├── temporary.csv            # Used at runtime for batch summary
└── README.md                # This file
```

---

## Installation

### Using uv (recommended)

```bash
# From project root
uv sync
```

### Using pip

```bash
pip install -e .
# or from pyproject.toml dependencies:
# pip install "fastapi[standard]>=0.128.0" joblib pandas scikit-learn uvicorn xgboost
```

Ensure **Python 3.12+** and that the `models/` directory contains `model_v1.pkl` and `model_v2.pkl` (produced from `BankChurn.ipynb` or your training pipeline).

---

## How to Run

From the project root(Recommended):

```bash
python main.py
```

Or with uvicorn directly:

```bash
uvicorn app.app:app --host 0.0.0.0 --port 8000 --reload
```

Then open:

- **Home:** http://localhost:8000/
- **Form prediction:** http://localhost:8000/form
- **Batch upload:** http://localhost:8000/batch
- **Documentation:** http://localhost:8000/documentation

---

## API Endpoints

| Method | Endpoint                  | Description |
|--------|---------------------------|-------------|
| GET    | `/`                       | Home page   |
| GET    | `/form`                   | Form prediction page |
| GET    | `/batch`                  | Batch upload page |
| GET    | `/documentation`          | Documentation page |
| POST   | `/form/predict`           | Single prediction (JSON body). Returns `probability` and `attrition` (0/1/2). |
| POST   | `/batch/predict-val`      | Validate CSV + model version. Returns `error` if invalid. |
| POST   | `/batch/predict-download` | Run batch prediction; returns CSV with ChurnProbability & RiskLevel. |
| GET    | `/batch/predict-detail`   | Summary of last batch: total_records, high_risk_count, med_risk_count, low_risk_count. |

Static assets are served under `/index` (templates/index).

---

## Form Prediction Request (JSON)

Example body for `POST /form/predict`:

```json
{
  "credit_score": 650,
  "country": "France",
  "gender": "Male",
  "age": 35,
  "tenure": 5,
  "balance": 100000.0,
  "num_of_products": 2,
  "has_cr_card": 1,
  "is_active_member": 1,
  "estimated_salary": 150000.0,
  "model_version": "v1"
}
```

- **credit_score:** 300–850  
- **country:** France, Germany, or Spain  
- **gender:** Male or Female  
- **age:** ≥ 18  
- **tenure:** 0–10  
- **num_of_products:** 0–4  
- **has_cr_card / is_active_member:** 0 or 1  
- **model_version:** `v1` or `v2`

Response: `{ "probability": 0.42, "attrition": 1 }` — attrition: 0 = Low, 1 = Medium, 2 = High.

---

## Batch CSV Requirements

The CSV must include these columns (exact names and valid value ranges):

- **RowNumber, CustomerId, Surname**  
- **CreditScore** (300–850), **Geography** (France, Germany, Spain), **Gender** (Male, Female)  
- **Age** (≥ 18), **Tenure** (0–10), **Balance**, **NumOfProducts** (0–4)  
- **HasCrCard**, **IsActiveMember** (0 or 1), **EstimatedSalary** (≥ 0)

The “Exited” column (target) should **not** be in the upload; it is predicted. Invalid file or model version is rejected by `/batch/predict-val` and the error is shown in the batch page’s error section.

---

## Model Versions

- **v1 — XGBRFClassifier**  
  Random Forest–style XGBoost ensemble; tuned for class imbalance (e.g. scale_pos_weight). Used for single and batch prediction when `model_version` is `v1`.

- **v2 — XGBClassifier**  
  Standard XGBoost gradient-boosted trees. Used when `model_version` is `v2`.

Both models are trained in `BankChurn.ipynb` on the Churn Modelling dataset (10,000 rows, 14 columns), with RowNumber, CustomerId, and Surname dropped for features. Details and preprocessing are described on the `/documentation` page.

---

## Validation (Batch)

The `validation/validator.py` module checks:

- Presence of all required columns  
- **Geography:** France, Germany, Spain  
- **Gender:** Male, Female  
- **HasCrCard / IsActiveMember:** 0 or 1  
- **CreditScore:** 300–850  
- **Age:** ≥ 18, **Tenure:** 0–10, **NumOfProducts:** 0–4  
- **EstimatedSalary:** ≥ 0  

If any check fails, the API returns a validation error and the batch UI displays it in the error section.

---

## License & Copyright

Copyright © ML-Powered Decision Intelligence Platform 2026.  
Developed by **Mohd Areeb**.

---

For more detail on request/response formats and model preprocessing, see the in-app **Documentation** at `/documentation`.
