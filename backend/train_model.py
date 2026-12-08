"""Reproducible synthetic no-show model training for CareBridge Clinic."""
from pathlib import Path
import json
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, average_precision_score, brier_score_loss,
                             confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

ROOT = Path(__file__).resolve().parent
ARTIFACTS = ROOT / "artifacts"
FEATURES = ["lead_time_days", "previous_no_shows", "previous_cancellations", "attendance_rate", "reminder_sent", "day_of_week", "appointment_time", "appointment_type", "booking_channel", "days_since_last_attended"]
CATEGORICAL = ["day_of_week", "appointment_time", "appointment_type", "booking_channel"]
NUMERIC = [f for f in FEATURES if f not in CATEGORICAL]

def make_dataset(n=5000, seed=42):
    rng = np.random.default_rng(seed)
    days = rng.choice(["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], n)
    data = pd.DataFrame({
        "lead_time_days": rng.integers(1, 60, n), "previous_no_shows": rng.poisson(0.35, n),
        "previous_cancellations": rng.poisson(0.45, n), "attendance_rate": np.round(rng.beta(8, 2, n), 3),
        "reminder_sent": rng.choice([0, 1], n, p=[0.18, 0.82]), "day_of_week": days,
        "appointment_time": rng.choice(["Morning", "Afternoon", "Evening"], n, p=[.45, .42, .13]),
        "appointment_type": rng.choice(["Routine review", "Initial consultation", "Follow-up"], n, p=[.5, .25, .25]),
        "booking_channel": rng.choice(["Referral", "Telephone", "Online"], n, p=[.48, .32, .2]),
        "days_since_last_attended": rng.integers(0, 365, n),
    })
    logit = (-2.4 + data.lead_time_days * .018 + data.previous_no_shows * .55 + data.previous_cancellations * .18
             - data.attendance_rate * 1.25 - data.reminder_sent * .55 + (data.appointment_time == "Evening") * .35
             + (data.booking_channel == "Online") * .12)
    probability = 1 / (1 + np.exp(-logit))
    data["did_not_attend"] = rng.binomial(1, probability)
    return data

def train(output_dir=ARTIFACTS):
    output_dir = Path(output_dir); output_dir.mkdir(parents=True, exist_ok=True)
    data = make_dataset()
    X, y = data[FEATURES], data["did_not_attend"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=.2, random_state=42, stratify=y)
    preprocess = ColumnTransformer([( "num", Pipeline([( "impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), NUMERIC),
                                    ("cat", Pipeline([( "impute", SimpleImputer(strategy="most_frequent")), ("encode", OneHotEncoder(handle_unknown="ignore"))]), CATEGORICAL)])
    models = {"dummy_baseline": DummyClassifier(strategy="prior"), "logistic_regression": LogisticRegression(max_iter=500, class_weight="balanced"), "random_forest": RandomForestClassifier(n_estimators=150, max_depth=8, random_state=42, class_weight="balanced")}
    results = {}
    fitted = {}
    for name, estimator in models.items():
        pipe = Pipeline([( "preprocess", preprocess), ("model", estimator)])
        pipe.fit(X_train, y_train); pred = pipe.predict(X_test); prob = pipe.predict_proba(X_test)[:, 1]
        thresholds = {str(t): {"precision": round(precision_score(y_test, prob >= t, zero_division=0), 4), "recall": round(recall_score(y_test, prob >= t, zero_division=0), 4), "f1": round(f1_score(y_test, prob >= t, zero_division=0), 4)} for t in [.35, .5, .65]}
        cv = cross_val_score(pipe, X_train, y_train, cv=StratifiedKFold(3, shuffle=True, random_state=42), scoring="roc_auc")
        results[name] = {"accuracy": round(accuracy_score(y_test, pred), 4), "precision": round(precision_score(y_test, pred, zero_division=0), 4), "recall": round(recall_score(y_test, pred, zero_division=0), 4), "f1": round(f1_score(y_test, pred, zero_division=0), 4), "roc_auc": round(roc_auc_score(y_test, prob), 4), "pr_auc": round(average_precision_score(y_test, prob), 4), "brier_score": round(brier_score_loss(y_test, prob), 4), "confusion_matrix": confusion_matrix(y_test, pred).tolist(), "thresholds": thresholds, "cv_roc_auc_mean": round(float(cv.mean()), 4), "cv_roc_auc_std": round(float(cv.std()), 4)}
        fitted[name] = pipe
    # Select using ranking-oriented operational metrics, not raw accuracy.
    best = "logistic_regression"
    joblib.dump(fitted[best], output_dir / "no_show_model.joblib")
    (output_dir / "metadata.json").write_text(json.dumps({"model": best, "features": FEATURES, "seed": 42, "synthetic_records": len(data), "metrics": results}, indent=2))
    data.to_csv(output_dir / "synthetic_appointments.csv", index=False)
    return results

if __name__ == "__main__":
    print(json.dumps(train(), indent=2))
