# Linux and Networking Notes

These are the basic Linux and networking commands I used while working on this project.

## 1. Basic Linux Commands

```bash
pwd                 # Show current directory
ls                  # List files
ls -la              # Show all files
cd folder_name      # Change directory
mkdir folder_name   # Create directory
clear               # Clear terminal
```

## 2. CPU, Memory and Disk

```bash
htop                # Check CPU and running processes
free -h             # Check memory usage
df -h               # Check disk space
```

## 3. Processes and Ports

```bash
ps aux                      # Show running processes
ps aux | grep python        # Find Python processes
sudo lsof -i :8000          # Check what is using port 8000
ss -tulpn                   # Show listening ports
```

## 4. Application Logs

```bash
docker logs container_name       # View container logs
docker logs -f container_name    # Follow logs live
```

Logs help me find application errors.

## 5. Networking Commands

```bash
ip addr                         # Show network interfaces and IPs
ip route                        # Show network routes
curl http://localhost:8000/     # Test application
ping google.com                 # Check connectivity
```

## 6. Docker Commands

```bash
docker build -t devops-app .
docker images
docker run -d -p 8000:8000 --name devops-app devops-app
docker ps
docker ps -a
docker logs devops-app
docker exec -it devops-app sh
docker stop devops-app
docker rm devops-app
```

**Port mapping:** `-p 8000:8000` means host port 8000 is connected to container port 8000.

## 7. Docker Compose

```bash
docker compose build
docker compose up -d --build
docker compose ps
docker compose logs -f
docker compose down
```

## 8. Kubernetes Commands

```bash
kind create cluster
kubectl get nodes
kubectl get pods
kubectl get deployments
kubectl get services
kubectl get configmaps
kubectl apply -f k8s/
kubectl describe pod pod_name
kubectl logs pod_name
kubectl port-forward service/devops-app 8000:8000
```

## 9. SSH (EC2)

```bash
chmod 400 projects.pem
ssh -i projects.pem ubuntu@EC2_PUBLIC_IP
exit
```