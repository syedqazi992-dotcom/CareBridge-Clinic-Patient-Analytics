# CareBridge Clinic

CareBridge is an academic prototype for a fictional UK community clinic. It provides synthetic patient, appointment and referral administration with an operational machine-learning estimate for appointment non-attendance.

> Academic demonstration only. Uses synthetic patient information. Not approved for real clinical use or connected to NHS systems.

## Run locally

```powershell
cd backend
python -m pip install -r requirements.txt
python train_model.py
python app.py
```

In another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal. The frontend expects the API at `http://localhost:5000/api`.

## Current scope

Implemented: dashboard, persisted patient/appointment/referral workflows, search, validation, soft deactivation, status changes, audit events, REST API, reproducible 5,000-record training pipeline, Dummy/Logistic Regression/Random Forest comparison, cross-validation, confusion matrices, threshold analysis, persisted model, inference endpoint, responsible-AI messaging, Docker configuration and backend tests.

The current deployment is a Dockerized single-instance EC2 deployment in AWS eu-west-2. GitHub Actions runs backend tests and the frontend build, then deploys every push to `main` to the configured EC2 host. See [docs/AWS_DEPLOYMENT.md](docs/AWS_DEPLOYMENT.md) for the deployment architecture and required repository secrets. Docker configuration is included for local and CI use.

Deployment automation is active on the `main` branch.
