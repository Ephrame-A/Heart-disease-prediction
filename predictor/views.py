
from django.shortcuts import render
from django.http import JsonResponse
from joblib import load
import os
import pandas as pd
from django.views.decorators.csrf import csrf_exempt

MODEL_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'models', 'model_pipeline.joblib')


def index(request):
    return render(request, 'predictor/index.html', {})


def predict(request):
    return render(request, 'predictor/predict.html', {})


@csrf_exempt
def api_predict(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=400)
    data = request.POST.dict()
    required_fields = [
        'Chest_Pain','Shortness_of_Breath','Fatigue','Palpitations','Dizziness','Swelling',
        'Pain_Arms_Jaw_Back','Cold_Sweats_Nausea','High_BP','High_Cholesterol','Diabetes',
        'Smoking','Obesity','Sedentary_Lifestyle','Family_History','Chronic_Stress','Gender','Age'
    ]
    missing = [f for f in required_fields if f not in data or data[f] == '']
    if missing:
        return JsonResponse({'error': f'Missing required fields: {", ".join(missing)}'}, status=400)
    df = pd.DataFrame([data])
    for c in df.columns:
        try:
            df[c] = pd.to_numeric(df[c])
        except Exception:
            pass
    model = load(MODEL_PATH)
    prob = float(model.predict_proba(df)[0, 1])
    if prob >= 0.75:
        label = 'High Risk'
    elif prob >= 0.4:
        label = 'Medium Risk'
    else:
        label = 'Low Risk'
    return JsonResponse({'probability': prob, 'label': label})

