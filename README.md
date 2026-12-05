# AutoCare Pro — End-to-End CI/CD & Cloud Deployment

A production-ready DevOps pipeline for a vehicle service booking and history tracker, featuring multi-stage Docker builds, GitHub Actions CI/CD with vulnerability scanning, Terraform Infrastructure-as-Code on AWS, zero-downtime deployments with automatic rollback, and CloudWatch monitoring.

---

## Architecture Overview

- **Application:** Python (Flask + Gunicorn) & PostgreSQL
- **Containerization:** Multi-stage `Dockerfile` (non-root user, slim image) & `docker-compose.yml`
- **CI/CD:** GitHub Actions (`flake8` linting, `pytest` unit tests, `Trivy` vulnerability scan, Amazon ECR push, and ECS deployment with manual production approval gate)
- **Cloud Infrastructure (Terraform):** Custom VPC (Public & Private Subnets), Application Load Balancer (ALB), Amazon ECS Fargate, Amazon RDS (PostgreSQL in private subnets), AWS Secrets Manager, and CloudWatch Alarms.

---

## Rollback Strategy (Zero-Downtime Recovery)

1. **ALB Health Checks:** The Application Load Balancer pings `/health` every 15 seconds. A new container must pass 2 consecutive `200 OK` checks before receiving traffic.
2. **Rolling Update Capacity:** ECS is configured with `minimum_healthy_percent = 100` and `maximum_percent = 200`, ensuring old containers stay live while new ones spin up.
3. **ECS Deployment Circuit Breaker:** Enabled with `rollback = true`. If a buggy release fails health checks or crashes on startup, ECS automatically halts the rollout and reverts traffic to the last healthy Task Definition within minutes—resulting in **zero downtime**.

---

## Estimated Monthly Cloud Cost (AWS `ap-south-1` Mumbai)

| AWS Service | Configuration | Estimated Monthly Cost (24/7) |
| :--- | :--- | :--- |
| **Application Load Balancer** | 1 ALB + LCU usage | ~$16.50 |
| **Amazon ECS Fargate** | 1 Task (0.25 vCPU, 0.5 GB RAM) | ~$9.00 |
| **Amazon RDS (PostgreSQL)** | `db.t3.micro` (20 GB GP2) | ~$12.50 |
| **AWS Secrets Manager** | 1 Secret stored | ~$0.40 |
| **Amazon ECR & CloudWatch** | < 500 MB storage & basic alarms | ~$0.50 |
| **Total Estimated Cost** | *(Without NAT Gateway optimization)* | **~$38.90 / month** |

---

## Runbook (How to Deploy & Destroy)

### 1. Local Development
```bash
docker compose up --build -d
# Access at http://localhost:5000
docker compose down
```

### 2. Provision AWS Infrastructure
```bash
cd terraform
terraform init
terraform apply -auto-approve
```

### 3. Trigger CI/CD Deployment
Push any commit to the `main` branch. GitHub Actions will automatically lint, test, scan with Trivy, push to ECR, and deploy to ECS after manual approval.

### 4. Tear Down Infrastructure (Cost Saving)
```bash
cd terraform
terraform destroy -auto-approve
```
