# Handover archive contents

This archive is intended to be supplied to ChatGPT to prepare the technical report.

- `README.md`: project overview and local run instructions.
- `backend/`: Flask API, SQLite adapter, tests, training script, ML artefact, metadata, and synthetic training data.
- `frontend/`: Vite application source and lockfile.
- `Dockerfile`, `docker-compose.yml`: container and local orchestration configuration.
- `.github/workflows/ci-cd.yml`: tested GitHub Actions deployment pipeline.
- `docs/`: architecture, model card, data dictionary, security/privacy, testing, AWS deployment, cost, and safety documentation.
- `handover/REPORT_CONTEXT.md`: consolidated implementation history and report outline.

Excluded intentionally: `.git`, `node_modules`, generated frontend `dist`, runtime SQLite database, downloaded PEM files, AWS credentials, GitHub secret values, passwords, and tokens.
