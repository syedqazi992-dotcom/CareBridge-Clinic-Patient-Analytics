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

Implemented: dashboard, synthetic patients, appointment and referral views, REST API, reproducible 5,000-record training pipeline, Dummy/Logistic Regression/Random Forest comparison, persisted model, inference endpoint, responsible-AI messaging and backend tests.

Deferred to the next phase: Cognito, DynamoDB, CloudFormation, ECS/Fargate, ECR, GitHub OIDC CI/CD, production authentication and deployment.
