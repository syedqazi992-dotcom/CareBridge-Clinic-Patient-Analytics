# AWS deployment and CI/CD

CareBridge is currently deployed as a single Docker container on an EC2 `t3.micro` in `eu-west-2` (London). The application serves the built frontend and Flask API from port 80, with the container listening on port 8080. The ML artifact is packaged in the image and loaded by the API at startup.

Live endpoints:

- Application: http://13.40.178.239/
- Health check: http://13.40.178.239/api/health

## GitHub Actions flow

`.github/workflows/ci-cd.yml` runs on every push to `main` and can also be started manually. It validates the backend and frontend, then connects to EC2 over SSH, updates `/opt/carebridge`, rebuilds the Docker image, replaces the container, and polls `/api/health` before marking the deployment successful.

## Required GitHub configuration

Create these Actions secrets in the repository settings under **Secrets and variables → Actions**:

| Secret | Value |
|---|---|
| `EC2_HOST` | `13.40.178.239` |
| `EC2_USER` | `ec2-user` |
| `EC2_SSH_KEY` | Complete contents of the `carebridge-london.pem` private key |

Never commit the PEM file. The `production` environment may optionally be configured with required reviewers before deployment.

## Testing the pipeline

After the three secrets are saved, push a small change to `main` and open the repository's **Actions** tab. The `validate` job must pass before `deploy` starts. Confirm success by opening the application URL and checking that `/api/health` returns HTTP 200 with `status: ok`.

## Current limitations

This is a low-cost educational deployment using one public EC2 instance, a local SQLite development adapter, a public IPv4 address, and no HTTPS, autoscaling, production authentication, managed database, or automated rollback. Free-tier eligibility and charges depend on the AWS account. Rotate the SSH key and restrict the security group before using anything beyond a demonstration.
