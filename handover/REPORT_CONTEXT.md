# CareBridge Clinic — technical report context

## 1. Project identity and purpose

- Project: CareBridge Clinic Patient Management and Predictive Analytics.
- Repository: `syedqazi992-dotcom/CareBridge-Clinic-Patient-Analytics`.
- Branch deployed: `main`.
- Purpose: academic demonstration of synthetic patient administration and operational estimation of appointment non-attendance.
- Safety boundary: synthetic records only; not a clinical decision system, not connected to NHS systems, and not approved for real patient care.

## 2. Implemented platform

The frontend is a React/Vite single-page application with dashboard, patients, appointments, referrals, predictive analytics, and responsible-AI views. The UI supports patient registration, appointment creation, referral creation, patient search, and visible operational indicators.

The Flask API provides health, dashboard, patients, appointments, referrals, audit-events, and analytics endpoints. It performs input validation, uses soft deactivation for patients, writes audit events, and returns model predictions alongside appointment records. SQLite is a development persistence adapter stored under `backend/data`.

The application seeds deterministic fictional demonstration activity without overwriting existing records. The deployed dataset currently contains 12 patients, 12 appointments, and 7 referrals, including upcoming, attended, cancelled/no-show-oriented, and follow-up examples.

## 3. Machine learning implementation

- Training pipeline: `backend/train_model.py`.
- Runtime inference: `backend/app.py`.
- Artefact: `backend/artifacts/no_show_model.joblib`.
- Metadata and evaluation: `backend/artifacts/metadata.json`.
- Training data: `backend/artifacts/synthetic_appointments.csv`.
- Model comparison includes a dummy baseline, logistic regression, and random forest.
- Evaluation includes cross-validation, held-out metrics, confusion matrices, threshold analysis, ROC-AUC, F1, and PR-AUC.
- The selected model is used for an operational estimate with Low, Medium, and High categories.
- Recommendations are administrative only, such as human review and reminder pathways.
- The model must not automatically cancel appointments, deny access, or change care priority.

## 4. Runtime and deployment

- Container build: `Dockerfile`.
- Local orchestration: `docker-compose.yml`.
- Runtime server: Gunicorn serving Flask on container port 8080.
- EC2 host port: 80 mapped to container port 8080.
- AWS region: `eu-west-2` (London).
- Instance class: `t3.micro`.
- Checkout path: `/opt/carebridge`.
- Live application: `http://13.40.178.239/`.
- Health endpoint: `http://13.40.178.239/api/health`.
- Current health evidence: HTTP 200, `status: ok`, `model_loaded: true`, SQLite development adapter.

## 5. CI/CD implementation

Workflow: `.github/workflows/ci-cd.yml`.

On every push to `main` or manual dispatch, GitHub Actions:

1. Checks out the repository.
2. Installs Python dependencies and runs the backend pytest suite.
3. Installs Node.js dependencies and builds the frontend.
4. Loads the encrypted EC2 SSH key and scans the host key.
5. Connects to EC2 as `ec2-user`.
6. Repairs the initial checkout ownership, fetches `origin/main`, and resets the working tree.
7. Builds and replaces the Docker container with privileged Docker commands.
8. Polls `/api/health` for successful startup.

Repository secrets configured in GitHub Actions are `EC2_HOST`, `EC2_USER`, and `EC2_SSH_KEY`. Their values are intentionally not reproduced here. The private PEM file is not in the repository or handover archive.

## 6. Validation evidence

- Local backend test result: 4 tests passed.
- Local production frontend build: completed successfully.
- GitHub Actions deployment run #6: validation passed and deployment passed.
- Live API checks after deployment: dashboard, patients, appointments, referrals, analytics, and health endpoints returned successfully.
- Final deployed source commit at the time of handover: `811832b`.

## 7. Commit history summary

- `3c33caf` — initialise CareBridge clinic platform and ML pipeline.
- `6a11b81` — select model using operational evaluation metrics.
- `010a0dd` — complete application workflows and runtime.
- `fd66932` — add GitHub Actions deployment workflow.
- `9cf8e45` — retrigger deployment after configuring secrets.
- `6e83462` — allow EC2 deployment to update the checkout.
- `025c56d` — repair EC2 checkout ownership during deployment.
- `a05b9fe` — use privileged Docker commands on EC2.
- `811832b` — use production API routing and seed demo clinic activity.

## 8. Security, privacy, and limitations

This is a low-cost educational deployment. It uses a public IPv4 address, HTTP rather than HTTPS, one EC2 instance, local SQLite, SSH-based deployment, and no production authentication, autoscaling, managed database, automated rollback, or NHS integration. AWS free-tier eligibility and charges are account-dependent. Synthetic `.test` email addresses and fictional names are used. The EC2 private key and GitHub secret values must be managed separately and rotated if exposed.

## 9. Suggested report structure

Use this archive to describe: requirements and scope; frontend/API architecture; data model and REST workflows; ML data generation, feature design, comparison, evaluation, and responsible-AI controls; Docker packaging; AWS EC2 deployment; GitHub Actions CI/CD; test evidence; cost assumptions; security/privacy boundaries; and future work such as HTTPS, authentication, managed persistence, infrastructure-as-code, and stronger deployment rollback.
