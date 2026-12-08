# Model card: appointment non-attendance estimate

Purpose: estimate the probability that a scheduled appointment will be missed so administrative staff can decide whether a reminder deserves human review.

The model is trained on 5,000 reproducible synthetic appointment records (seed 42). It compares a Dummy Classifier baseline, Logistic Regression and Random Forest using a held-out stratified test set and 3-fold stratified cross-validation. Logistic Regression is selected because it provides the strongest ranking-oriented operational metrics in the current synthetic evaluation. It is persisted with Joblib and loaded by the Flask API.

Features are lead time, previous no-shows, previous cancellations, historical attendance rate, reminder sent, day of week, appointment time, appointment type, booking channel and days since last attendance. Protected characteristics and clinical variables are not used.

The model is not a clinical model. It must not diagnose, triage, deny access, cancel appointments or change a patient's care priority. Results are operational estimates from synthetic data and require human review. Real deployment would require clinical safety, data protection, monitoring, calibration, fairness review and prospective validation.
