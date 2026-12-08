# CareBridge implementation handover

CareBridge Clinic Patient Management is a functional academic demonstration consisting of a React/Vite frontend, Flask REST API, SQLite development persistence, synthetic clinic workflows, and a reproducible scikit-learn appointment non-attendance model.

The project is deployed as a Docker container on a single AWS EC2 `t3.micro` in `eu-west-2`. GitHub Actions validates every push to `main` and deploys successful builds over SSH to `/opt/carebridge`. The live application and API health endpoint are documented in `docs/AWS_DEPLOYMENT.md`.

The report-ready context is in `handover/REPORT_CONTEXT.md`. It records the implemented features, ML approach, deployment topology, CI/CD behavior, validation evidence, limitations, and security boundaries. No private key, password, AWS access key, or GitHub secret is included in this repository.
