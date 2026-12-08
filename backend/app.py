from pathlib import Path
from datetime import date, datetime, timedelta
import json
import joblib
import pandas as pd
from flask import Flask, jsonify, request
from flask_cors import CORS
from train_model import ARTIFACTS, FEATURES, train

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})
if not (ARTIFACTS / "no_show_model.joblib").exists():
    train()
MODEL = joblib.load(ARTIFACTS / "no_show_model.joblib")
METADATA = json.loads((ARTIFACTS / "metadata.json").read_text())

patients = [
    {"id": "CBP-000001", "name": "Aisha Khan", "dob": "1987-04-12", "phone": "07700 900101", "referral_source": "NHS referral", "referral_status": "Accepted", "active": True},
    {"id": "CBP-000002", "name": "Daniel Morgan", "dob": "1974-11-03", "phone": "07700 900102", "referral_source": "Self referral", "referral_status": "Under review", "active": True},
    {"id": "CBP-000003", "name": "Fatima Ali", "dob": "1995-08-27", "phone": "07700 900103", "referral_source": "NHS referral", "referral_status": "Accepted", "active": True},
]
appointments = [
    {"id": "APT-1001", "patient_id": "CBP-000001", "date": (date.today()+timedelta(days=1)).isoformat(), "time": "09:30", "type": "Routine review", "status": "Confirmed", "reminder_sent": True, "lead_time_days": 14, "previous_no_shows": 0, "previous_cancellations": 1, "attendance_rate": .92, "booking_channel": "Referral"},
    {"id": "APT-1002", "patient_id": "CBP-000002", "date": (date.today()+timedelta(days=2)).isoformat(), "time": "16:00", "type": "Initial consultation", "status": "Scheduled", "reminder_sent": False, "lead_time_days": 28, "previous_no_shows": 2, "previous_cancellations": 1, "attendance_rate": .55, "booking_channel": "Telephone"},
    {"id": "APT-1003", "patient_id": "CBP-000003", "date": (date.today()-timedelta(days=2)).isoformat(), "time": "11:00", "type": "Follow-up", "status": "Attended", "reminder_sent": True, "lead_time_days": 7, "previous_no_shows": 0, "previous_cancellations": 0, "attendance_rate": .98, "booking_channel": "Referral"},
]
referrals = [{"id":"REF-2001", "patient_id":"CBP-000001", "source":"NHS referral pathway", "date":"2026-12-01", "status":"Accepted", "department":"Community wellbeing", "follow_up":"Appointment booked"}, {"id":"REF-2002", "patient_id":"CBP-000003", "source":"NHS referral pathway", "date":"2026-12-02", "status":"Accepted", "department":"Routine reviews", "follow_up":"Reminder due"}]

def next_id(prefix, items): return f"{prefix}-{max([int(x['id'].split('-')[-1]) for x in items] or [0])+1:04d}"
def patient_name(pid): return next((p["name"] for p in patients if p["id"] == pid), "Unknown patient")
def predict(appt):
    d = datetime.fromisoformat(appt["date"]).date(); dow = d.strftime("%A")
    payload = {"lead_time_days": appt.get("lead_time_days", 14), "previous_no_shows": appt.get("previous_no_shows", 0), "previous_cancellations": appt.get("previous_cancellations", 0), "attendance_rate": appt.get("attendance_rate", .8), "reminder_sent": int(appt.get("reminder_sent", False)), "day_of_week": dow, "appointment_time": "Evening" if int(appt.get("time", "09:00")[:2]) >= 16 else ("Afternoon" if int(appt.get("time", "09:00")[:2]) >= 12 else "Morning"), "appointment_type": appt.get("type", "Routine review"), "booking_channel": appt.get("booking_channel", "Referral"), "days_since_last_attended": appt.get("days_since_last_attended", 60)}
    probability = float(MODEL.predict_proba(pd.DataFrame([payload], columns=FEATURES))[0][1]); category = "High" if probability >= .65 else ("Medium" if probability >= .35 else "Low")
    return {"probability": round(probability, 3), "category": category, "recommendation": "Human review and reminder recommended" if category != "Low" else "Routine reminder pathway"}

@app.get("/api/health")
def health(): return jsonify({"status":"ok", "service":"CareBridge Clinic API", "model_loaded": MODEL is not None})
@app.get("/api/dashboard")
def dashboard():
    risk = [predict(a) for a in appointments]
    return jsonify({"patients":len([p for p in patients if p["active"]]), "upcoming":len([a for a in appointments if a["date"] >= date.today().isoformat() and a["status"] not in ["Cancelled"]]), "completed":len([a for a in appointments if a["status"] == "Attended"]), "cancelled":len([a for a in appointments if a["status"] == "Cancelled"]), "did_not_attend":len([a for a in appointments if a["status"] == "Did Not Attend"]), "nhs_referred":len([p for p in patients if p["referral_source"] == "NHS referral"]), "follow_ups":len([a for a in appointments if a["status"] == "Follow-up Required"]), "risk_distribution": {k:sum(x["category"]==k for x in risk) for k in ["Low","Medium","High"]}})
@app.get("/api/patients")
def get_patients():
    q=request.args.get("q","").lower(); return jsonify([p for p in patients if q in p["name"].lower() or q in p["id"].lower()])
@app.post("/api/patients")
def add_patient():
    body=request.get_json() or {}; required=["name","dob","phone"]
    if any(not body.get(k) for k in required): return jsonify({"error":"name, dob and phone are required"}),400
    p={"id":next_id("CBP",patients),"name":body["name"],"dob":body["dob"],"phone":body["phone"],"referral_source":body.get("referral_source","Self referral"),"referral_status":"New","active":True}; patients.append(p); return jsonify(p),201
@app.get("/api/appointments")
def get_appointments(): return jsonify([{**a,"patient_name":patient_name(a["patient_id"]),"prediction":predict(a)} for a in appointments])
@app.post("/api/appointments")
def add_appointment():
    body=request.get_json() or {}; 
    if body.get("patient_id") not in [p["id"] for p in patients]: return jsonify({"error":"patient_id does not reference an active patient"}),400
    if not body.get("date") or body["date"] < date.today().isoformat(): return jsonify({"error":"appointment date must be today or in the future"}),400
    a={"id":next_id("APT",appointments),"patient_id":body["patient_id"],"date":body["date"],"time":body.get("time","09:00"),"type":body.get("type","Routine review"),"status":"Scheduled","reminder_sent":bool(body.get("reminder_sent",False)),"lead_time_days":body.get("lead_time_days",14),"previous_no_shows":0,"previous_cancellations":0,"attendance_rate":.8,"booking_channel":body.get("booking_channel","Telephone")}; appointments.append(a); return jsonify({**a,"prediction":predict(a)}),201
@app.patch("/api/appointments/<appointment_id>")
def update_appointment(appointment_id):
    a=next((x for x in appointments if x["id"]==appointment_id),None)
    if not a:return jsonify({"error":"appointment not found"}),404
    body=request.get_json() or {}; a.update({k:v for k,v in body.items() if k in ["date","time","status","reminder_sent"]}); return jsonify({**a,"prediction":predict(a)})
@app.get("/api/referrals")
def get_referrals(): return jsonify([{**r,"patient_name":patient_name(r["patient_id"])} for r in referrals])
@app.get("/api/analytics")
def analytics(): return jsonify({"model":METADATA["model"],"metrics":METADATA["metrics"],"records":METADATA["synthetic_records"],"features":METADATA["features"],"predictions":[{**a,"patient_name":patient_name(a["patient_id"]),"prediction":predict(a)} for a in appointments]})

if __name__ == "__main__": app.run(host="0.0.0.0", port=5000, debug=True)
