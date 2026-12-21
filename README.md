# Django DevOps Assignment

By **Siddharth Ghode**

A simple Django web app built for a DevOps assignment. It exposes two JSON endpoints and is set up with Docker, GitHub Actions CI, Kubernetes (Kind/Minikube), and deployment docs for AWS and Linux/networking.

## Project Structure

```text
.
├── api/                     # Django app with / and /health views + tests
├── config/                  # Django settings and URL routing
├── k8s/                     # Deployment, Service, and ConfigMap
├── docs/
│   ├── aws-deployment.md
│   └── linux-networking.md
├── .github/workflows/ci.yml
├── Dockerfile
├── .dockerignore
├── docker-compose.yml
├── requirements.txt
└── manage.py
```

## Prerequisites

- Python 3.14 (or 3.12+) and `pip`
- Docker (and Docker Compose)
- `kubectl` and Kind (or Minikube) for local Kubernetes

## Endpoints

| Method | Path | Response |
|---|---|---|
| `GET` | `/` | Welcome message with app name, environment, version, and hostname |
| `GET` | `/health` | `{"status": "healthy", "app": "..."}` (HTTP 200) |

## Environment Variables

No `.env` file is required. Settings in `config/settings.py` read OS environment variables with local defaults:

- `APP_NAME` (default: `DevOps Assignment`)
- `APP_ENV` (default: `local`)
- `APP_VERSION` (default: `1.0.0`)
- `DEBUG` (default: `False`)
- `ALLOWED_HOSTS` (default: `localhost,127.0.0.1`)
- `DJANGO_SECRET_KEY` (override in production)
- `PORT` (used in Docker, default: `8000`)

## Run Locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

With a custom app name:

```bash
APP_NAME="My App" python manage.py runserver
```

Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/health`.

## Run Tests

```bash
source venv/bin/activate
python manage.py test
```

## Docker

The `Dockerfile` uses `python:3.14-slim`, runs Gunicorn on port `8000`, and runs as a non-root user (`appuser`, UID `10001`).

Build the image:

```bash
docker build -t django-devops-app .
```

Run the container:

```bash
docker run -d --name django-app -p 8000:8000 \
  -e APP_NAME="DevOpsAssignment_siddharth" \
  -e APP_ENV="docker" \
  django-devops-app
```

Check it and clean up:

```bash
curl http://127.0.0.1:8000/health
docker logs django-app
docker stop django-app && docker rm django-app
```

Or with Docker Compose:

```bash
docker compose up -d --build
docker compose logs -f
docker compose down
```

## Kubernetes (Kind / Minikube)

The manifests in `k8s/` deploy 2 replicas, a `ConfigMap`, a `NodePort` `Service` (port `80` -> `8000`), and readiness/liveness probes on `/health`.

```bash
# Build and load the local image into Kind
docker build -t django-devops-app:latest .
kind create cluster --name devops-cluster
kind load docker-image django-devops-app:latest --name devops-cluster
# (For Minikube: minikube image load django-devops-app:latest)

# Deploy and check
kubectl apply -f k8s/
kubectl get pods,svc,configmap

# Test locally
kubectl port-forward svc/django-devops-service 8000:80
```

Then visit `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/health`.

To remove it:

```bash
kubectl delete -f k8s/
```

## GitHub Actions CI

The workflow in [`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every `push` and `pull_request` to `main`. It:

1. Checks out the code.
2. Sets up Python `3.14` and installs `requirements.txt`.
3. Runs `python manage.py check` and `python manage.py test -v 2`.
4. Builds the Docker image (`django-devops-app:<commit-sha>`).

If the tests or Docker build fail, the workflow fails.

## Documentation

- **AWS deployment approach:** [docs/aws-deployment.md](docs/aws-deployment.md)
- **Linux and networking notes:** [docs/linux-networking.md](docs/linux-networking.md)

## Notes

- No passwords, tokens, or AWS credentials are stored in this repo.
- AWS deployment is documented only; nothing was deployed to a live AWS account.
