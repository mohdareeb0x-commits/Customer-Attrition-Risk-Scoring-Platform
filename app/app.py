import io
import joblib
import pandas as pd

from io import BytesIO
from fastapi import Request
from typing import Annotated
from router.routes import router
from fastapi.responses import Response
from validation.validator import validate
from fastapi.staticfiles import StaticFiles
from schemas.schema import PredictionRequest
from fastapi import FastAPI, UploadFile, File, Form


app = FastAPI()
app.include_router(router)
app.mount("/index", StaticFiles(directory="templates/index"), name="index")


model_v1 = joblib.load("models/model_v1.pkl")
model_v2 = joblib.load("models/model_v2.pkl")


@app.post("/form/predict")
async def form_predict(request: Request, data: PredictionRequest):
    features = {
        "CreditScore": data.credit_score,
        "Geography": data.country,
        "Gender": data.gender,
        "Age": data.age,
        "Tenure": data.tenure,
        "Balance": data.balance,
        "NumOfProducts": data.num_of_products,
        "HasCrCard": data.has_cr_card,
        "IsActiveMember": data.is_active_member,
        "EstimatedSalary": data.estimated_salary
    }
    
    features = pd.DataFrame([features])
        
    model = joblib.load(f"models/model_{data.model_version}.pkl")

    prob = model.predict_proba(features)[0,1]
    pred = model.predict(features)

    if prob <= .4:
        att = 0
    elif prob > .4 and prob <= .6:
        att = 1
    else:
        att = 2
    
    return {
        "probability": round(prob, 2),
        "attrition": att
    }


@app.get("/batch/predict-detail")
async def batch_detail():

    df = pd.read_csv("temporary.csv")

    entries = df.shape[0]

    risk = df["RiskLevel"].value_counts()
    high_risk = int(risk["High Risk"])
    med_risk = int(risk["Medium Risk"])
    low_risk = int(risk["Low Risk"])

    df = df.iloc[0:0]
    df.to_csv("temporary.csv", index = False)


    return {
        "total_records": entries,
        "high_risk_count": high_risk,
        "low_risk_count": low_risk,
        "med_risk_count": med_risk
    }



@app.post("/batch/predict-val")
async def batch_validate(
    file: Annotated[UploadFile, File(...)],
    model_version: Annotated[str, Form(...)]
):
    if model_version not in ["v1", "v2"]:
        return {
            "error": "model version error"
        }
    
    elif not file.filename.endswith(".csv"):
        return {
            "error": "csv error"
        }
    
    contents = await file.read()
    
    df = pd.read_csv(BytesIO(contents))
    
    validationResult = validate(df)
    
    if not validationResult: 
        return {
            "error": "validation error"
        }
    
    return True

    
@app.post("/batch/predict-download")
async def batch_download(
    file: Annotated[UploadFile, File(...)],
    model_version: Annotated[str, Form(...)]
):
    
    contents = await file.read()

    df = pd.read_csv(BytesIO(contents))
    org_df = df.copy()
    
    df = df.drop(columns = ["RowNumber", "CustomerId", "Surname"])

    model = joblib.load(f"models/model_{model_version}.pkl")

    prob = model.predict_proba(df)[:,1]

    new_prob = []
    att = []

    for i in prob:
        new_prob.append(round(i, 2))
        if i <= .4:
            att.append("Low Risk")
        elif i > .4 and i <= .6:
            att.append("Medium Risk")
        else:
            att.append("High Risk")

    org_df["ChurnProbability"] = new_prob
    org_df["RiskLevel"] = att

    appendable = pd.read_csv("temporary.csv")
    appendable["ChurnProbability"] = new_prob
    appendable["RiskLevel"] = att
    appendable.to_csv("temporary.csv", index = False)
    
    buffer = io.StringIO()
    org_df.to_csv(buffer, index = False)


    return Response(
        content = buffer.getvalue(),
        media_type = "text/csv"
    )