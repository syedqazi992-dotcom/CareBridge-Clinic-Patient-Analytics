# CareBridge implementation handover

This repository contains the first functional application slice requested for the new Cloud-Based Patient Management task. It is independent of the previous project. The delivered scope is a React/Vite clinic interface, Flask REST API, synthetic patient/appointment/referral records, and a reproducible scikit-learn no-show prediction pipeline.

The application phase now includes SQLite-backed persistence, patient/appointment/referral CRUD operations, input validation, soft deactivation, audit events, a reproducible 5,000-record ML dataset, model comparison, cross-validation, confusion matrices, threshold analysis and frontend actions for registering patients and creating appointments/referrals. The Dockerfile and Compose file are included but Docker was not available on the development host for execution.

The implementation intentionally does not claim AWS deployment, NHS integration, Cognito authentication, DynamoDB persistence or regulatory compliance. Those are the next DevOps/cloud phase. See `README.md`, `docs/ARCHITECTURE.md`, `docs/MODEL_CARD.md` and `docs/TESTING.md`.
