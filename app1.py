from fastapi import FastAPI
import json

app = FastAPI()

@app.get('/')
def hello():
    return{"message": 'Hello world'}

def load_data():
    with open('patient.json','r') as f:
        data =json.load(f)
    return data


@app.get('/patient/{patient_id}')# this pateint id in dict is path param 
def view_patient(patient_id :str):
    data = load_data()

    for patient in data:

       if patient.get('patient_id') == patient_id:
            return patient 
    return {'error':'patient not found'}


