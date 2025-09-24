import os
import pandas as pd
from joblib import load

proj = r'C:/Users/DELL/Desktop/js-tutor/reactJob/heart-disease-predictor'
model_path = os.path.join(proj, 'models', 'model_pipeline.joblib')
print('Loading model from', model_path)
model = load(model_path)

binary = ['Chest_Pain','Shortness_of_Breath','Fatigue','Palpitations','Dizziness','Swelling','Pain_Arms_Jaw_Back','Cold_Sweats_Nausea','High_BP','High_Cholesterol','Diabetes','Smoking','Obesity','Sedentary_Lifestyle','Family_History','Chronic_Stress','Gender']
cols = binary + ['Age']

# helper to test a row
def test_row(vals):
    df = pd.DataFrame([vals], columns=cols)
    print('\nInput row:')
    print(df.to_dict(orient='records')[0])
    try:
        proba = model.predict_proba(df)[0,1]
    except Exception as e:
        print('predict_proba error:', e)
        return
    print('predict_proba ->', proba)

# all ones, Age 50
row1 = {c:1 for c in binary}
row1['Age'] = 50
# all zeros, Age 50
row2 = {c:0 for c in binary}
row2['Age'] = 50
# mix example
row3 = {c:0 for c in binary}
for k in ['Chest_Pain','High_BP','High_Cholesterol']:
    row3[k]=1
row3['Age']=60

print('Model type:', type(model))
try:
    est = model.estimator
    print('Inner estimator type:', type(est))
    if hasattr(est, 'named_steps'):
        print('Pipeline steps:', est.named_steps.keys())
except Exception as e:
    print('No inner estimator introspection:', e)

# run tests
test_row(row1)
test_row(row2)
test_row(row3)
