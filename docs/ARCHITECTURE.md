# Architecture

The application uses a React/Vite frontend served by the same Docker container as a Flask REST API. In production the frontend calls the API through same-origin `/api` routes; local development can use `VITE_API_URL` or the default Flask development URL. The API owns validation, SQLite development persistence, audit events, and model inference.

The ML pipeline generates synthetic appointment data, compares baseline and supervised models, evaluates operational metrics, persists a Joblib artefact, and exposes predictions through the API. AWS currently uses one EC2 instance with Docker; managed authentication, a managed database, HTTPS, autoscaling, and rollback are intentionally outside this low-cost demonstration deployment.
