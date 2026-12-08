"""CareBridge Clinic API. Local SQLite is a development persistence adapter."""
from pathlib import Path
from datetime import date, datetime, timedelta
import json, sqlite3, os
import joblib
import pandas as pd
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from train_model import ARTIFACTS, FEATURES, train

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "data" / "carebridge.sqlite3"
DB_PATH.parent.mkdir(exist_ok=True)
app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})
if not (ARTIFACTS / "no_show_model.joblib").exists(): train()
MODEL = joblib.load(ARTIFACTS / "no_show_model.joblib")
METADATA = json.loads((ARTIFACTS / "metadata.json").read_text())
STATIC_DIR = Path(os.getenv("CAREBRIDGE_STATIC_DIR", ROOT.parent / "frontend" / "dist"))

def db():
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row; return c

def init_db():
    c = db(); c.executescript("""
    CREATE TABLE IF NOT EXISTS patients(id TEXT PRIMARY KEY,name TEXT NOT NULL,dob TEXT NOT NULL,phone TEXT NOT NULL,email TEXT DEFAULT '',referral_source TEXT NOT NULL,referral_status TEXT NOT NULL,active INTEGER NOT NULL DEFAULT 1,created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS appointments(id TEXT PRIMARY KEY,patient_id TEXT NOT NULL,date TEXT NOT NULL,time TEXT NOT NULL,type TEXT NOT NULL,status TEXT NOT NULL,reminder_sent INTEGER NOT NULL DEFAULT 0,lead_time_days INTEGER NOT NULL DEFAULT 14,previous_no_shows INTEGER NOT NULL DEFAULT 0,previous_cancellations INTEGER NOT NULL DEFAULT 0,attendance_rate REAL NOT NULL DEFAULT .8,booking_channel TEXT NOT NULL DEFAULT 'Telephone',notes TEXT DEFAULT '',created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS referrals(id TEXT PRIMARY KEY,patient_id TEXT NOT NULL,source TEXT NOT NULL,date TEXT NOT NULL,status TEXT NOT NULL,department TEXT NOT NULL,follow_up TEXT NOT NULL,created_at TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS audit_events(id INTEGER PRIMARY KEY AUTOINCREMENT,event_type TEXT NOT NULL,entity_type TEXT NOT NULL,entity_id TEXT NOT NULL,details TEXT NOT NULL,created_at TEXT NOT NULL);
    """)
    if c.execute("SELECT COUNT(*) FROM patients").fetchone()[0] == 0:
        now=datetime.utcnow().isoformat(); patients=[("CBP-000001","Aisha Khan","1987-04-12","07700 900101","aisha@example.test","NHS referral","Accepted",1,now),("CBP-000002","Daniel Morgan","1974-11-03","07700 900102","daniel@example.test","Self referral","Under review",1,now),("CBP-000003","Fatima Ali","1995-08-27","07700 900103","fatima@example.test","NHS referral","Accepted",1,now)]
        c.executemany("INSERT INTO patients VALUES (?,?,?,?,?,?,?,?,?)",patients)
        today=date.today(); ap=[("APT-1001","CBP-000001",(today+timedelta(days=1)).isoformat(),"09:30","Routine review","Confirmed",1,14,0,1,.92,"Referral","",now),("APT-1002","CBP-000002",(today+timedelta(days=2)).isoformat(),"16:00","Initial consultation","Scheduled",0,28,2,1,.55,"Telephone","Needs confirmation",now),("APT-1003","CBP-000003",(today-timedelta(days=2)).isoformat(),"11:00","Follow-up","Attended",1,7,0,0,.98,"Referral","",now)]
        c.executemany("INSERT INTO appointments VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",ap)
        refs=[("REF-2001","CBP-000001","NHS referral pathway","2026-12-01","Accepted","Community wellbeing","Appointment booked",now),("REF-2002","CBP-000003","NHS referral pathway","2026-12-02","Accepted","Routine reviews","Reminder due",now)]
        c.executemany("INSERT INTO referrals VALUES (?,?,?,?,?,?,?,?)",refs)
    c.commit(); c.close()
init_db()

def seed_demo_data():
    """Add deterministic fictional activity without overwriting user-created records."""
    c=db(); now=datetime.utcnow().isoformat(); today=date.today()
    demo_patients=[
        ("CBP-000004","Grace Wilson","1991-02-14","07700 900104","grace@example.test","Self referral","New"),
        ("CBP-000005","Hassan Patel","1968-06-22","07700 900105","hassan@example.test","NHS referral","Accepted"),
        ("CBP-000006","Isla Thompson","2001-09-09","07700 900106","isla@example.test","Community partner","Under review"),
        ("CBP-000007","Jack Evans","1982-01-30","07700 900107","jack@example.test","Self referral","Accepted"),
        ("CBP-000008","Maya Robinson","1977-12-18","07700 900108","maya@example.test","NHS referral","Accepted"),
        ("CBP-000009","Noah Wright","1999-04-05","07700 900109","noah@example.test","Community partner","New"),
        ("CBP-000010","Olivia Green","1959-10-26","07700 900110","olivia@example.test","NHS referral","Accepted"),
        ("CBP-000011","Sofia Hughes","1989-07-11","07700 900111","sofia@example.test","Self referral","Accepted"),
        ("CBP-000012","Thomas Clark","1971-03-03","07700 900112","thomas@example.test","NHS referral","Under review"),
    ]
    c.executemany("INSERT OR IGNORE INTO patients VALUES (?,?,?,?,?,?,?,?,?)",[(p[0],p[1],p[2],p[3],p[4],p[5],p[6],1,now) for p in demo_patients])
    demo_appointments=[
        ("APT-1004","CBP-000004",1,"10:00","Initial consultation","Scheduled",0,21,1,0,.72,"Telephone"),
        ("APT-1005","CBP-000005",3,"14:30","Routine review","Confirmed",1,14,0,0,.94,"Referral"),
        ("APT-1006","CBP-000006",5,"09:00","Follow-up","Scheduled",0,10,1,1,.68,"Online"),
        ("APT-1007","CBP-000007",7,"16:30","Routine review","Scheduled",1,30,0,0,.88,"Telephone"),
        ("APT-1008","CBP-000008",-2,"13:00","Follow-up","Attended",1,9,0,0,.97,"Referral"),
        ("APT-1009","CBP-000009",9,"11:30","Initial consultation","Scheduled",0,18,2,1,.51,"Online"),
        ("APT-1010","CBP-000010",12,"15:00","Routine review","Confirmed",1,20,0,0,.91,"Referral"),
        ("APT-1011","CBP-000011",-5,"10:30","Follow-up","Did Not Attend",1,6,2,0,.42,"Telephone"),
        ("APT-1012","CBP-000012",15,"09:30","Initial consultation","Scheduled",0,25,0,1,.79,"Referral"),
    ]
    c.executemany("INSERT OR IGNORE INTO appointments VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",[(a[0],a[1],(today+timedelta(days=a[2])).isoformat(),a[3],a[4],a[5],a[6],a[7],a[8],a[9],a[10],a[11],"Synthetic demonstration record",now) for a in demo_appointments])
    demo_referrals=[
        ("REF-2003","CBP-000005","NHS referral pathway","Accepted","Long-term conditions","Appointment booked"),
        ("REF-2004","CBP-000006","Community partner","Under review","Wellbeing support","Initial review required"),
        ("REF-2005","CBP-000008","NHS referral pathway","Accepted","Routine reviews","Follow-up scheduled"),
        ("REF-2006","CBP-000010","NHS referral pathway","Accepted","Community wellbeing","Reminder due"),
        ("REF-2007","CBP-000012","NHS referral pathway","New","Routine reviews","Triage required"),
    ]
    c.executemany("INSERT OR IGNORE INTO referrals VALUES (?,?,?,?,?,?,?,?)",[(r[0],r[1],r[2],(today-timedelta(days=6+i)).isoformat(),r[3],r[4],r[5],now) for i,r in enumerate(demo_referrals)])
    c.commit(); c.close()
seed_demo_data()

def rows(sql, args=()):
    c=db(); data=[dict(x) for x in c.execute(sql,args).fetchall()]; c.close(); return data
def one(sql,args=()):
    c=db(); x=c.execute(sql,args).fetchone(); c.close(); return dict(x) if x else None
def audit(kind, entity, eid, details):
    c=db(); c.execute("INSERT INTO audit_events(event_type,entity_type,entity_id,details,created_at) VALUES(?,?,?,?,?)",(kind,entity,eid,json.dumps(details),datetime.utcnow().isoformat())); c.commit(); c.close()
def new_id(prefix, table, column="id"):
    last=one(f"SELECT {column} FROM {table} WHERE {column} LIKE ? ORDER BY {column} DESC LIMIT 1",(prefix+"-%",)); n=int(last[column].split("-")[-1])+1 if last else 1; return f"{prefix}-{n:06d}" if prefix=="CBP" else f"{prefix}-{n:04d}"
def patient_name(pid): return (one("SELECT name FROM patients WHERE id=?",(pid,)) or {}).get("name","Unknown patient")
def predict(a):
    d=datetime.fromisoformat(a["date"]).date(); h=int(a.get("time","09:00")[:2]); payload={"lead_time_days":a.get("lead_time_days",14),"previous_no_shows":a.get("previous_no_shows",0),"previous_cancellations":a.get("previous_cancellations",0),"attendance_rate":a.get("attendance_rate",.8),"reminder_sent":int(a.get("reminder_sent",False)),"day_of_week":d.strftime("%A"),"appointment_time":"Evening" if h>=16 else ("Afternoon" if h>=12 else "Morning"),"appointment_type":a.get("type","Routine review"),"booking_channel":a.get("booking_channel","Referral"),"days_since_last_attended":a.get("days_since_last_attended",60)}
    probability=float(MODEL.predict_proba(pd.DataFrame([payload],columns=FEATURES))[0][1]); category="High" if probability>=.65 else ("Medium" if probability>=.35 else "Low")
    return {"probability":round(probability,3),"category":category,"recommendation":"Human review and reminder recommended" if category!="Low" else "Routine reminder pathway"}
def appointment_view(a): return {**a,"reminder_sent":bool(a["reminder_sent"]),"patient_name":patient_name(a["patient_id"]),"prediction":predict(a)}
def valid_date(value, future=False):
    try: d=date.fromisoformat(value)
    except (TypeError,ValueError): return False
    return d >= date.today() if future else True

@app.get("/api/health")
def health(): return jsonify({"status":"ok","service":"CareBridge Clinic API","model_loaded":MODEL is not None,"persistence":"sqlite-development-adapter"})
@app.get("/api/dashboard")
def dashboard():
    ps=rows("SELECT * FROM patients WHERE active=1"); aps=rows("SELECT * FROM appointments"); risk=[predict(a) for a in aps]
    return jsonify({"patients":len(ps),"upcoming":sum(a["date"]>=date.today().isoformat() and a["status"]!="Cancelled" for a in aps),"completed":sum(a["status"]=="Attended" for a in aps),"cancelled":sum(a["status"]=="Cancelled" for a in aps),"did_not_attend":sum(a["status"]=="Did Not Attend" for a in aps),"nhs_referred":sum(p["referral_source"]=="NHS referral" for p in ps),"follow_ups":sum(a["status"]=="Follow-up Required" for a in aps),"risk_distribution":{k:sum(x["category"]==k for x in risk) for k in ["Low","Medium","High"]}})
@app.get("/api/patients")
def get_patients():
    q=request.args.get("q","").lower(); return jsonify(rows("SELECT * FROM patients WHERE active=1 AND (lower(name) LIKE ? OR lower(id) LIKE ?) ORDER BY name",(f"%{q}%",f"%{q}%")))
@app.post("/api/patients")
def add_patient():
    b=request.get_json() or {}; required=["name","dob","phone"]
    if any(not str(b.get(k,"")).strip() for k in required): return jsonify(error="name, dob and phone are required"),400
    if not valid_date(b["dob"]): return jsonify(error="dob must use YYYY-MM-DD"),400
    pid=new_id("CBP","patients"); c=db(); c.execute("INSERT INTO patients VALUES (?,?,?,?,?,?,?,?,?)",(pid,b["name"].strip(),b["dob"],b["phone"],b.get("email",""),b.get("referral_source","Self referral"),"New",1,datetime.utcnow().isoformat())); c.commit(); c.close(); audit("created","patient",pid,{"referral_source":b.get("referral_source","Self referral")}); return jsonify(one("SELECT * FROM patients WHERE id=?",(pid,))),201
@app.patch("/api/patients/<pid>")
def update_patient(pid):
    if not one("SELECT id FROM patients WHERE id=?",(pid,)): return jsonify(error="patient not found"),404
    b=request.get_json() or {}; allowed={k:b[k] for k in ["name","dob","phone","email","referral_source","referral_status"] if k in b}
    if "dob" in allowed and not valid_date(allowed["dob"]): return jsonify(error="dob must use YYYY-MM-DD"),400
    if allowed:
        c=db(); c.execute("UPDATE patients SET "+",".join(f"{k}=?" for k in allowed)+" WHERE id=?",(*allowed.values(),pid)); c.commit(); c.close(); audit("updated","patient",pid,allowed)
    return jsonify(one("SELECT * FROM patients WHERE id=?",(pid,)))
@app.delete("/api/patients/<pid>")
def deactivate_patient(pid):
    if not one("SELECT id FROM patients WHERE id=?",(pid,)): return jsonify(error="patient not found"),404
    c=db(); c.execute("UPDATE patients SET active=0 WHERE id=?",(pid,)); c.commit(); c.close(); audit("deactivated","patient",pid,{}); return jsonify(message="patient deactivated")
@app.get("/api/appointments")
def get_appointments(): return jsonify([appointment_view(a) for a in rows("SELECT * FROM appointments ORDER BY date,time")])
@app.post("/api/appointments")
def add_appointment():
    b=request.get_json() or {}
    if not one("SELECT id FROM patients WHERE id=? AND active=1",(b.get("patient_id"),)): return jsonify(error="patient_id does not reference an active patient"),400
    if not valid_date(b.get("date"),True): return jsonify(error="appointment date must be today or in the future"),400
    if len(b.get("time",""))!=5 or b.get("time")[2] != ":": return jsonify(error="time must use HH:MM"),400
    aid=new_id("APT","appointments"); values=(aid,b["patient_id"],b["date"],b.get("time","09:00"),b.get("type","Routine review"),"Scheduled",int(bool(b.get("reminder_sent"))),int(b.get("lead_time_days",14)),0,0,.8,b.get("booking_channel","Telephone"),b.get("notes",""),datetime.utcnow().isoformat()); c=db(); c.execute("INSERT INTO appointments VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",values); c.commit(); c.close(); audit("created","appointment",aid,{"patient_id":b["patient_id"]}); return jsonify(appointment_view(one("SELECT * FROM appointments WHERE id=?",(aid,)))),201
@app.patch("/api/appointments/<aid>")
def update_appointment(aid):
    a=one("SELECT * FROM appointments WHERE id=?",(aid,))
    if not a:return jsonify(error="appointment not found"),404
    b=request.get_json() or {}; allowed={k:b[k] for k in ["date","time","type","status","reminder_sent","notes"] if k in b}
    if "date" in allowed and not valid_date(allowed["date"]): return jsonify(error="date must use YYYY-MM-DD"),400
    if "status" in allowed and allowed["status"] not in ["Scheduled","Confirmed","Attended","Cancelled","Did Not Attend","Follow-up Required"]: return jsonify(error="invalid appointment status"),400
    if allowed:
        c=db(); c.execute("UPDATE appointments SET "+",".join(f"{k}=?" for k in allowed)+" WHERE id=?",(*allowed.values(),aid)); c.commit(); c.close(); audit("updated","appointment",aid,allowed)
    return jsonify(appointment_view(one("SELECT * FROM appointments WHERE id=?",(aid,))))
@app.get("/api/referrals")
def get_referrals(): return jsonify([{**r,"patient_name":patient_name(r["patient_id"])} for r in rows("SELECT * FROM referrals ORDER BY date DESC")])
@app.post("/api/referrals")
def add_referral():
    b=request.get_json() or {}
    if not one("SELECT id FROM patients WHERE id=? AND active=1",(b.get("patient_id"),)): return jsonify(error="patient_id does not reference an active patient"),400
    if not valid_date(b.get("date")): return jsonify(error="date must use YYYY-MM-DD"),400
    rid=new_id("REF","referrals"); vals=(rid,b["patient_id"],b.get("source","NHS referral pathway"),b["date"],b.get("status","New"),b.get("department","Community wellbeing"),b.get("follow_up","Initial review required"),datetime.utcnow().isoformat()); c=db(); c.execute("INSERT INTO referrals VALUES(?,?,?,?,?,?,?,?)",vals); c.commit(); c.close(); audit("created","referral",rid,{"patient_id":b["patient_id"]}); return jsonify({**one("SELECT * FROM referrals WHERE id=?",(rid,)),"patient_name":patient_name(b["patient_id"])}),201
@app.patch("/api/referrals/<rid>")
def update_referral(rid):
    if not one("SELECT id FROM referrals WHERE id=?",(rid,)): return jsonify(error="referral not found"),404
    b=request.get_json() or {}; allowed={k:b[k] for k in ["status","department","follow_up"] if k in b}
    if allowed:
        c=db(); c.execute("UPDATE referrals SET "+",".join(f"{k}=?" for k in allowed)+" WHERE id=?",(*allowed.values(),rid)); c.commit(); c.close(); audit("updated","referral",rid,allowed)
    r=one("SELECT * FROM referrals WHERE id=?",(rid,)); return jsonify({**r,"patient_name":patient_name(r["patient_id"])})
@app.get("/api/audit-events")
def audit_events(): return jsonify(rows("SELECT * FROM audit_events ORDER BY id DESC LIMIT 100"))
@app.get("/api/analytics")
def analytics(): return jsonify({"model":METADATA["model"],"metrics":METADATA["metrics"],"records":METADATA["synthetic_records"],"features":METADATA["features"],"evaluation":METADATA.get("evaluation",{}),"predictions":[appointment_view(a) for a in rows("SELECT * FROM appointments")]})

@app.get("/")
def frontend_index():
    return send_from_directory(STATIC_DIR, "index.html") if (STATIC_DIR / "index.html").exists() else jsonify(message="CareBridge API is running")

@app.get("/assets/<path:filename>")
def frontend_assets(filename): return send_from_directory(STATIC_DIR / "assets", filename)

if __name__=="__main__": app.run(host="0.0.0.0",port=5000,debug=True)
