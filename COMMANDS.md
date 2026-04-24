# QuizFlow – One-Line Commands for Deployment & Auto-Scaling Demo

---

## 🔷 OPTION 1: Docker Compose (Easiest – Recommended for College Demo)

### 1. Build & Start
```bash
docker-compose up --build -d
```

### 2. Open App
```
http://localhost:9090
```

### 3. Scale Up (Auto-Scaling Demo)
```bash
docker-compose up --scale quizflow=4 -d
```

### 4. Verify Multiple Instances Running
```bash
docker-compose ps
```

### 5. Test Load Balancer (Run 5 Times – See Different Instances)
```bash
for i in {1..5}; do curl -s http://localhost:9090/health | grep instance; done
```

### 6. Generate CPU Load
```bash
curl -X POST http://localhost:9090/simulate-load -H "Content-Type: application/json" -d "{\"duration_seconds\":15,\"intensity\":1.0}"
```

### 7. Run Load Test Script
```bash
python load-test.py --url http://localhost:9090 --workers 10 --duration 60
```

### 8. Scale Down
```bash
docker-compose up --scale quizflow=1 -d
```

### 9. Stop Everything
```bash
docker-compose up 
```

---

## 🔷 OPTION 2: Kubernetes with HPA (Full Production Auto-Scaling)

### Prerequisites (Run Once)
```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

### 1. Build Docker Image
```bash
docker build -t quizflow:2.0.0 .
```

### 2. Deploy to Kubernetes
```bash
kubectl apply -f k8s-autoscaling.yaml
```

### 3. Check Status
```bash
kubectl get pods,hpa,svc
```

### 4. Open App Locally
```bash
kubectl port-forward svc/quizflow-svc 8080:80
```
Then visit: `http://localhost:8080`

### 5. Watch Auto-Scaling in Real-Time (Open New Terminal)
```bash
watch -n 2 'kubectl get hpa quizflow-hpa && echo "---" && kubectl get pods -l app=quizflow'
```

### 6. Generate Load to Trigger Scaling
```bash
python load-test.py --url http://localhost:8080 --workers 15 --duration 90
```

### 7. Check Per-Pod CPU Usage
```bash
kubectl top pods -l app=quizflow
```

### 8. Describe HPA Events
```bash
kubectl describe hpa quizflow-hpa
```

### 9. Delete Everything
```bash
kubectl delete -f k8s-autoscaling.yaml
```

---

## 🔷 OPTION 3: Pure Local (No Docker – Just for App Demo)

### Start App
```bash
python app.py
```

### Open App
```
http://localhost:5000
```

### Test Health Endpoint
```bash
curl http://localhost:5000/health
```

### Test Load Simulation
```bash
curl -X POST http://localhost:5000/simulate-load -H "Content-Type: application/json" -d "{\"duration_seconds\":10,\"intensity\":0.8}"
```

---

## 📊 What the Professor Will See (Demo Flow)

| Step | Command | What Happens |
|------|---------|-------------|
| 1 | `docker-compose up --build -d` | App starts with 1 instance |
| 2 | Open browser → login → take quiz | Show working app |
| 3 | `docker-compose up --scale quizflow=4 -d` | **Manually scale to 4 containers** |
| 4 | `docker-compose ps` | Prove 4 instances exist |
| 5 | `for i in {1..5}; do curl...` | **Show NGINX distributing requests** to different instances |
| 6 | `python load-test.py --workers 10 --duration 60` | **Generate traffic** |
| 7 | `docker stats` | **Show CPU usage** going up |
| 8 | `docker-compose up --scale quizflow=1 -d` | Scale back down |

> **For Kubernetes**, the same flow but HPA does steps 3–8 **automatically** based on CPU.

---

## 🎯 Quick Cheat Sheet

| Task | Docker Compose | Kubernetes |
|------|---------------|------------|
| Start | `docker-compose up --build -d` | `kubectl apply -f k8s-autoscaling.yaml` |
| Scale up | `docker-compose up --scale quizflow=4 -d` | Automatic via HPA |
| View instances | `docker-compose ps` | `kubectl get pods` |
| View load balancer logs | `docker-compose logs -f nginx` | `kubectl logs -l app=quizflow` |
| Check CPU | `docker stats` | `kubectl top pods` |
| Load test | `python load-test.py --url http://localhost:9090` | `python load-test.py --url http://localhost:8080` |
| Stop | `docker-compose down` | `kubectl delete -f k8s-autoscaling.yaml` |
