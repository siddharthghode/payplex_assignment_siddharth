# Linux and Networking Notes

Commands and networking concepts I use when running and debugging `django-devops-app`.

## 1. CPU, Memory, and Disk

```bash
htop        # CPU and running processes
free -h     # Memory usage
df -h       # Disk space
```

## 2. Running Processes and Listening Ports

```bash
ps aux | grep gunicorn    # Check Gunicorn process
ss -tlnp | grep 8000      # Confirm port 8000 is listening
sudo lsof -i :8000        # Show what owns port 8000
```

## 3. Network Interfaces, Routes, and Connectivity

```bash
ip addr                               # Network interfaces and IPs
ip route                              # Routing table / default gateway
curl http://127.0.0.1:8000/health     # Test health endpoint
```

## 4. Application Logs

Gunicorn logs go to stdout/stderr (`Dockerfile`).

```bash
docker logs -f django-app                     # Docker container logs
kubectl logs -l app=django-devops-app -f      # Kubernetes pod logs
kubectl describe pod -l app=django-devops-app # Debug probes / restarts
```

## 5. Project Docker and Kubernetes Checks

```bash
# Docker
docker compose up --build 
docker compose down 
docker compose rebuild 
docker compose build 
docker exec -it django-app id
docker exec -it django-app sh

# Kubernetes (Service exposes 80 -> container port 8000)
kubectl get pods,svc,configmap
kubectl port-forward svc/django-devops-service 8000:80
```

## 6. SSH (EC2)

```bash
chmod 400 projects.pem
ssh -i projects.pem ubuntu@<ec2-public-ip>
```



##### my used linux commands till now 
'''
pwd
ls
ls -la
cd folder_name
mkdir folder_name
clear

htop
free -h
df -h

ps aux
ps aux | grep python
sudo lsof -i :8000
ss -tulpn

docker logs container_name
docker logs -f container_name

ip addr
ip route
curl http://localhost:8000/
ping google.com

docker build -t devops-app .
docker images
docker run -d -p 8000:8000 --name devops-app devops-app
docker ps
docker ps -a
docker logs devops-app
docker exec -it devops-app sh
docker stop devops-app
docker rm devops-app

docker compose build
docker compose up -d --build
docker compose ps
docker compose logs -f
docker compose down

kind create cluster
kubectl get nodes
kubectl get pods


chmod 400 projects.pem
ssh -i projects.pem ubuntu@EC2_PUBLIC_IP
exit
'''