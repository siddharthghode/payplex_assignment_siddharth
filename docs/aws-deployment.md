# AWS Deployment Approach

I have not deployed this project on AWS because it is not required for the assignment. These are the exact steps I would follow to run this Django project (`payplex_assignment_siddharth`) on AWS using **EC2 + Docker**.

I picked **EC2 + Docker** because it is simple, low overhead for a single small Django app, and runs the exact same `Dockerfile` and image (`django-devops-app`) that I already build locally and in GitHub Actions.

## Deployment Flow

```text
GitHub (main)
   |
   v
GitHub Actions (.github/workflows/ci.yml)
   |  (tests + docker build from Dockerfile)
   v
Docker Image (django-devops-app:<commit-sha>)
   |
   v
Amazon ECR (repo: django-devops-app)
   |
   v
EC2 Instance (Ubuntu + Docker + IAM Role)
   |  (container: django-app, port 8000)
   v
Application Load Balancer (health check: /health)
   |
   v
Django Application (GET / and GET /health)
```

## Project Details Used on AWS

- **Dockerfile:** `Dockerfile` (with `.dockerignore`, runs as non-root user `appuser` / UID `10001`)
- **WSGI server:** Gunicorn (`config.wsgi:application`) bound to `0.0.0.0:8000`
- **Image / ECR repo name:** `django-devops-app`
- **Container name:** `django-app` (same as `docker-compose.yml`)
- **App port:** `8000`
- **Endpoints:** `GET /` and `GET /health`
- **Env vars (`config/settings.py`):** `APP_NAME`, `APP_ENV`, `APP_VERSION`, `PORT`, `DEBUG`, `ALLOWED_HOSTS`, `DJANGO_SECRET_KEY`

## Deployment Steps

### 1. Create AWS Infrastructure

- Create a VPC with public and private subnets.
- Create an EC2 instance (Ubuntu) inside the VPC.
- Install Docker and AWS CLI on the EC2 instance.
- Create an **IAM role** (instance profile) for EC2 so it can pull images from ECR and send logs to CloudWatch without hardcoded AWS keys.
- Configure **Security Groups**:
  - **ALB Security Group:** allow inbound TCP `80` and `443` from `0.0.0.0/0`.
  - **EC2 Security Group:** allow inbound TCP `8000` **only from the ALB Security Group** (keep SSH `22` restricted to my IP, or use AWS SSM Session Manager instead).

### 2. Create an ECR Repository

- Create a private repository in Amazon ECR named **`django-devops-app`**.
- Enable image scanning on push to catch vulnerabilities.
- Add a lifecycle policy to clean up old unused image tags.

### 3. Configure GitHub Actions

My workflow in `.github/workflows/ci.yml` already checks out `main`, runs `python manage.py check` and `python manage.py test`, and builds `django-devops-app:${{ github.sha }}` from `Dockerfile`.

For AWS deployment, I would add these steps on pushes to `main`:

1. Authenticate to AWS using **GitHub OIDC** (no permanent AWS access keys stored in GitHub).
2. Log in to Amazon ECR (`django-devops-app`).
3. Build `Dockerfile` as `django-devops-app:${{ github.sha }}`.
4. Tag it with the ECR URI (`<account-id>.dkr.ecr.<region>.amazonaws.com/django-devops-app:${{ github.sha }}` and `:latest`).
5. Push the image to Amazon ECR.

### 4. Deploy on EC2

Once the `django-devops-app` image is in ECR:

1. Connect to the EC2 instance (via SSM Session Manager or SSH).
2. Fetch `DJANGO_SECRET_KEY` from **AWS Secrets Manager** (or SSM Parameter Store).
3. Log in to ECR using the EC2 IAM role, pull the new image, stop the old `django-app` container, and start the new one:

```bash
REGION="ap-south-1"
ECR_REGISTRY="<account-id>.dkr.ecr.${REGION}.amazonaws.com"
IMAGE="${ECR_REGISTRY}/django-devops-app:<commit-sha>"

# Login to ECR using the EC2 IAM role
aws ecr get-login-password --region "$REGION" \
  | docker login --username AWS --password-stdin "$ECR_REGISTRY"

# Pull the latest image
docker pull "$IMAGE"

# Replace the old container
docker stop django-app || true
docker rm django-app || true

# Run the new container
docker run -d \
  --name django-app \
  --restart unless-stopped \
  -p 8000:8000 \
  -e PORT="8000" \
  -e APP_NAME="DevOpsAssignment_siddharth" \
  -e APP_ENV="production" \
  -e APP_VERSION="1.0.0" \
  -e DEBUG="False" \
  -e ALLOWED_HOSTS="<alb-dns-or-domain>" \
  -e DJANGO_SECRET_KEY="$DJANGO_SECRET_KEY" \
  --log-driver=awslogs \
  --log-opt awslogs-region="$REGION" \
  --log-opt awslogs-group="/app/django-devops-app" \
  "$IMAGE"
```

Setting `ALLOWED_HOSTS` is important here because with `DEBUG=False`, `config/settings.py` defaults to `localhost,127.0.0.1` and would return `400 Bad Request` for ALB or domain requests.

### 5. Configure Application Access

- Create an **Application Load Balancer (ALB)** in the public subnets.
- Create a target group pointing to the EC2 instance on port **`8000`**.
- Set the target group health check path to **`/health`** (returns HTTP `200` directly).
- Allow HTTP (`80`) and HTTPS (`443`) on the ALB using an SSL certificate from AWS Certificate Manager.
- Keep port `8000` on EC2 open only to the ALB Security Group (for quick testing without an ALB, I could temporarily open `8000` to my own IP and visit `http://<ec2-public-ip>:8000/health`).

### 6. Monitoring and Logging

Gunicorn in the `Dockerfile` already logs access and error output to stdout/stderr (`--access-logfile - --error-logfile -`), so Docker can forward logs directly to **Amazon CloudWatch** (`/app/django-devops-app`) using the `awslogs` driver.

- Collect container logs in CloudWatch Logs (`/app/django-devops-app`).
- Monitor EC2 CPU utilization and instance health checks.
- Monitor ALB target health (`UnHealthyHostCount`) and `5XX` errors.
- Set alarms for high CPU usage, unhealthy targets, and application errors.

## AWS Services Used

| AWS Service | Purpose |
|---|---|
| EC2 | Run the `django-app` Docker container |
| ECR | Store the `django-devops-app` Docker images |
| IAM | GitHub OIDC deploy role and EC2 role (no static keys) |
| VPC | Subnets, routing, and network isolation |
| Security Groups | Control traffic to ALB (`80/443`) and EC2 (`8000` from ALB only) |
| ALB | Public entry point and `/health` check routing to port `8000` |
| CloudWatch | Container logs (`/app/django-devops-app`), metrics, and alarms |
| Secrets Manager | Store `DJANGO_SECRET_KEY` securely |
| SSM | Connect to EC2 and run deploy commands without open SSH |
