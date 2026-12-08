# Initial architecture

The current local slice uses a React/Vite frontend calling a Flask REST API. The API owns validation, in-memory demonstration records and model inference. The ML pipeline generates and evaluates synthetic data and persists a Joblib artefact. The target cloud phase will replace in-memory records with DynamoDB and add Cognito, ECR, ECS Express/Fargate, CloudFormation and GitHub OIDC.
