# Security and privacy boundary

This first slice contains only synthetic demonstration data and has no production authentication or cloud persistence. It intentionally does not connect to NHS services. The next phase must add Cognito JWT validation, role-based access, restricted CORS, DynamoDB encryption, IAM least privilege, audit events, secrets management, dependency scanning and container scanning before any real deployment.
