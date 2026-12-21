
# Django DevOps Assignment

## Features

- GET `/` - Application welcome message.
- GET `/health` - Application health check.
- Environment-based application configuration.
- Automated application tests.
- Docker containerization.
- GitHub Actions CI/CD.
- Kubernetes deployment with 2 replicas.

## Tech Stack

- Python & Django
- Docker
- GitHub Actions
- Kubernetes (Kind)
- AWS (EC2 & ECR)

## Run Locally

```bash
# run code 
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
```bash
# run tests
python manage.py test
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome message |
| GET | `/health` | Health status |

## Docker

```bash
docker build -t django-devops-app .
docker run -d -p 8000:8000 -e APP_NAME="DevOps Assignment" django-devops-app
```

## Kubernetes

The application can be deployed locally using Kind or Minikube.

```bash
kubectl apply -f k8s/
kubectl get pods
kubectl get services
```

## CI/CD

GitHub Actions automatically runs tests and builds the Docker image on code pushes and pull requests.

## AWS Deployment

The AWS deployment approach is documented in `docs/aws-deployment.md`.

## Linux & Networking

Linux and networking commands and concepts are documented in `docs/linux-networking.md`.
