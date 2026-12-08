# Initial architecture

The application uses a React/Vite frontend calling a Flask REST API. The API owns validation, a SQLite development persistence adapter, audit events and model inference. The ML pipeline generates and evaluates synthetic data and persists a Joblib artefact. The target cloud phase will replace the SQLite adapter with DynamoDB and add Cognito, ECR, ECS Express/Fargate, CloudFormation and GitHub OIDC.
