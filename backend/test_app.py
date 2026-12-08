from app import app

def test_health_and_model():
    c=app.test_client(); r=c.get('/api/health'); assert r.status_code==200; assert r.json['model_loaded'] is True
def test_patient_create_validation():
    c=app.test_client(); assert c.post('/api/patients',json={'name':'Test'}).status_code==400
def test_appointment_prediction():
    c=app.test_client(); r=c.get('/api/appointments'); assert r.status_code==200; assert 'prediction' in r.json[0]
def test_invalid_patient_reference():
    c=app.test_client(); r=c.post('/api/appointments',json={'patient_id':'NOPE','date':'2099-01-01'}); assert r.status_code==400
