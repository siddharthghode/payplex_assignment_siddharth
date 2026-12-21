# AWS Deployment Approach

I have not deployed this project on AWS since it is not required for the assignment. These are the steps and commands I would use to deploy `payplex_assignment_siddharth` on AWS with **EC2 + Docker**.

I picked **EC2 + Docker** because it is simple for one small Django app and runs the same `Dockerfile` (`django-devops-app`) I use locally and in GitHub Actions.

## Deployment Flow

```text
GitHub (main)
   |
   v
GitHub Actions (.github/workflows/ci.yml)
   |
   v
Amazon ECR (django-devops-app:<commit-sha>)
   |
   v
EC2 + Docker (container: django-app, port 8000)
   |
   v
Application Load Balancer (health check: /health)
```

## 1. AWS Setup

- **VPC / Networking:** Create a VPC with public subnets (for the ALB) and a private subnet (for EC2, or a public subnet with restricted Security Groups for simple testing).
- **IAM:**
  - GitHub Actions OIDC role to push to ECR (no static AWS keys).
  - EC2 instance profile role to pull from ECR, read `DJANGO_SECRET_KEY` from Secrets Manager, and write logs to CloudWatch.
- **Security Groups:**
  - ALB SG: allow inbound TCP `80` and `443` from `0.0.0.0/0`.
  - EC2 SG: allow inbound TCP `8000` **only from the ALB SG** (restrict SSH `22` to my IP or use SSM Session Manager).
- **ECR:** Create a private repo named `django-devops-app` with scan on push enabled.

## 2. GitHub Actions to ECR

`.github/workflows/ci.yml` already tests the app and builds `django-devops-app:${{ github.sha }}` from `Dockerfile`. For AWS, I would add:

1. Authenticate to AWS using GitHub OIDC.
2. Login to ECR and push the built image:

```bash
aws ecr get-login-password --region ap-south-1 \
  | docker login --username AWS --password-stdin <account-id>.dkr.ecr.ap-south-1.amazonaws.com
docker tag django-devops-app:${GITHUB_SHA} <account-id>.dkr.ecr.ap-south-1.amazonaws.com/django-devops-app:${GITHUB_SHA}
docker push <account-id>.dkr.ecr.ap-south-1.amazonaws.com/django-devops-app:${GITHUB_SHA}
```

## 3. Pull and Run on EC2

On the Ubuntu EC2 instance (with Docker and AWS CLI installed), fetch `DJANGO_SECRET_KEY` from Secrets Manager, then run:

```bash
REGION="ap-south-1"
ECR_REGISTRY="<account-id>.dkr.ecr.${REGION}.amazonaws.com"
IMAGE="${ECR_REGISTRY}/django-devops-app:<commit-sha>"

aws ecr get-login-password --region "$REGION" \
  | docker login --username AWS --password-stdin "$ECR_REGISTRY"
docker pull "$IMAGE"
docker stop django-app || true
docker rm django-app || true

docker run -d \
  --name django-app \
  --restart unless-stopped \
  -p 8000:8000 \
  -e PORT="8000" \
  -e APP_NAME="DevOpsAssignment_siddharth" \
  -e APP_ENV="production" \
  -e DEBUG="False" \
  -e ALLOWED_HOSTS="<alb-dns-or-domain>" \
  -e DJANGO_SECRET_KEY="$DJANGO_SECRET_KEY" \
  --log-driver=awslogs \
  --log-opt awslogs-region="$REGION" \
  --log-opt awslogs-group="/app/django-devops-app" \
  "$IMAGE"
```

*`ALLOWED_HOSTS` must match the ALB DNS/domain because `config/settings.py` defaults to `localhost,127.0.0.1` when `DEBUG=False`.*

## 4. Application Access

- Put an **Application Load Balancer (ALB)** in front of EC2 with a target group on port `8000` and health check path **`/health`** (returns HTTP `200`).
- Use an ACM SSL certificate for HTTPS (`443`). For quick testing without an ALB, temporarily allow port `8000` to my IP and open `http://<ec2-public-ip>:8000/health`.

## 5. Logging and Monitoring

- Gunicorn writes logs to stdout/stderr (`Dockerfile`), which `--log-driver=awslogs` ships to CloudWatch Logs (`/app/django-devops-app`).
- Set basic CloudWatch alarms for high EC2 CPU, unhealthy ALB targets (`UnHealthyHostCount`), and `5XX` errors.
