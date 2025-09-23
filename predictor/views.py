from django.shortcuts import render
from django.http import JsonResponse
from joblib import load
import os
import pandas as pd

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'model_pipeline.joblib')


def index(request):
    return render(request, 'predictor/index.html', {})


def predict(request):
    # render form page
    return render(request, 'predictor/predict.html', {})


def api_predict(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)

    data = request.POST.dict()
    # expected fields: the binary fields and Age
    df = pd.DataFrame([data])

    # coerce numeric columns
    for c in df.columns:
        try:
            df[c] = pd.to_numeric(df[c])
        except Exception:
            pass

    # load model
    model = load(MODEL_PATH)
    prob = float(model.predict_proba(df)[0, 1])

    # label
    if prob >= 0.75:
        label = 'High Risk'
    elif prob >= 0.4:
        label = 'Medium Risk'
    else:
        label = 'Low Risk'

    return JsonResponse({'probability': prob, 'label': label})

