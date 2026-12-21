# Django DevOps Assignment

By **Siddharth Ghode**

A simple Django web app exposing `GET /` and `GET /health`, containerized with Docker, tested and built with GitHub Actions, and configured for local Kubernetes (Kind/Minikube).

## Prerequisites

- Python 3.14 (or 3.12+)
- Docker (and Docker Compose)
- `kubectl` and Kind (or Minikube)

## Endpoints

| Method | Path | Response |
|---|---|---|
| `GET` | `/` | Welcome message (`app`, `environment`, `version`, `hostname`) |
| `GET` | `/health` | `{"status": "healthy", "app": "..."}` (HTTP 200) |

## Environment Variables

Read from OS environment variables in `config/settings.py` (no `.env` file needed):

`APP_NAME`, `APP_ENV`, `APP_VERSION`, `DEBUG`, `ALLOWED_HOSTS`, `DJANGO_SECRET_KEY`, `PORT`

## Run Locally

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

## Run Tests

```bash
python manage.py test
```

## Docker

Runs Gunicorn on port `8000` as a non-root user (`appuser`, UID `10001`).

```bash
docker build -t django-devops-app .
docker run -d --name django-app -p 8000:8000 \
  -e APP_NAME="DevOpsAssignment_siddharth" \
  -e APP_ENV="docker" \
  django-devops-app
```

Or using Docker Compose:

```bash
docker compose up -d --build
```

## Kubernetes (Kind / Minikube)

Deploys 2 replicas, a `ConfigMap`, a `NodePort` `Service` (`80` -> `8000`), and `/health` readiness/liveness probes.

```bash
docker build -t django-devops-app:latest .
kind create cluster --name devops-cluster
kind load docker-image django-devops-app:latest --name devops-cluster
kubectl apply -f k8s/
kubectl port-forward svc/django-devops-service 8000:80
```

*(If using Minikube, replace `kind load` with `minikube image load django-devops-app:latest`.)*

Open `http://127.0.0.1:8000/` and `http://127.0.0.1:8000/health`.

## GitHub Actions CI

[`.github/workflows/ci.yml`](.github/workflows/ci.yml) runs on every push and pull request to `main`: installs `requirements.txt`, runs `python manage.py check` and `python manage.py test -v 2`, and builds `django-devops-app:<commit-sha>` from `Dockerfile`. If tests or the Docker build fail, the workflow fails.

## Documentation

- [AWS deployment approach](docs/aws-deployment.md)
- [Linux and networking notes](docs/linux-networking.md)
