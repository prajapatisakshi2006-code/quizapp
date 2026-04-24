# QuizFlow – Deployment & Auto-Scaling Demonstration Guide

## 📋 Prerequisites

- Docker Desktop (with Kubernetes enabled for K8s demo)
- Python 3.10+ (for local load testing)
- kubectl (for Kubernetes deployment)
- metrics-server (for HPA to work in Kubernetes)

---

## 🚀 Deployment Options

### Option 1: Local Development (Simplest)

Run directly with Python for quick testing:

```bash
pip install -r requirements.txt
python app.py
```

Access at: `http://localhost:5000`

---

### Option 2: Docker Compose with Load Balancer (Recommended for Demo)

This demonstrates **horizontal scaling** using Docker Compose + NGINX load balancer.

#### Step 1: Build and start services

```bash
docker-compose up --build -d
```

Access at: `http://localhost:9090` (NGINX load balancer)

#### Step 2: Scale horizontally (The Auto-Scaling Demo)

Scale the `quizflow` containers from 1 to 3 instances:

```bash
docker-compose up --scale quizflow=3 -d
```

Verify all instances are running:

```bash
docker-compose ps
```

Watch NGINX distribute requests across instances:

```bash
docker-compose logs -f nginx
```

#### Step 3: Verify load balancing

The `/health` endpoint returns the container hostname:

```bash
curl http://localhost:9090/health
# Run multiple times – different "instance" values prove load balancing
for i in {1..5}; do curl -s http://localhost:9090/health | grep instance; done
```

#### Step 4: Generate load and observe

Use the built-in load simulation endpoint:

```bash
curl -X POST http://localhost:9090/simulate-load \
  -H "Content-Type: application/json" \
  -d '{"duration_seconds": 10, "intensity": 1.0}'
```

Or use the provided Python load test script (see below).

#### Step 5: Clean up

```bash
docker-compose down
```

---

### Option 3: Cloud Deployment with Render (Public URL)

This is the easiest way to publish the app so it can be opened from any device.

#### Step 1: Push your repo to GitHub
1. Create a new GitHub repository.
2. From `c:\Users\sakshi\OneDrive\Documents\quiz-app`, initialize git and push your project:

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo-name>.git
git push -u origin main
```

#### Step 2: Deploy on Render
1. Open https://render.com and sign up or log in.
2. Click **New +** → **Web Service**.
3. Connect your GitHub account and select your repo.
4. Configure the service:
   - Environment: `Docker`
   - Dockerfile Path: `Dockerfile`
   - Branch: `main`
   - Auto Deploy: enabled
5. Set environment variables in Render:
   - `PORT = 5007`
   - `FLASK_ENV = production`
   - `GUNICORN_WORKERS = 4`
   - `GUNICORN_THREADS = 4`
6. Deploy and note the public URL Render gives you.

#### Step 3: Open the app from any device
Use the public Render URL, for example:

```text
https://quizflow.onrender.com
```

#### Notes
- `render.yaml` is already included in the repo for Render configuration.
- This does not change your app code.
- Cloud deployment is the recommended way to get a real public link.

---

### Option 4: Kubernetes with HPA (Full Auto-Scaling)

This demonstrates production-grade auto-scaling using **Horizontal Pod Autoscaler**.

#### Prerequisites

1. Enable Kubernetes in Docker Desktop (Settings → Kubernetes → Enable)
2. Install metrics-server:

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml
```

#### Step 1: Build and push Docker image

```bash
# Build
docker build -t quizflow:2.0.0 .

# For local Kubernetes (Docker Desktop), no push needed
docker tag quizflow:2.0.0 localhost:5000/quizflow:2.0.0
```

#### Step 2: Update image reference

Edit `k8s-autoscaling.yaml` line 56:

```yaml
image: quizflow:2.0.0  # or your-registry/quizflow:2.0.0
imagePullPolicy: IfNotPresent  # use Never for local images
```

#### Step 3: Deploy to Kubernetes

```bash
kubectl apply -f k8s-autoscaling.yaml
```

#### Step 4: Verify deployment

```bash
# Check pods
kubectl get pods -l app=quizflow

# Check HPA status
kubectl get hpa quizflow-hpa

# Watch metrics
kubectl top pods -l app=quizflow
```

#### Step 5: Expose service locally

```bash
kubectl port-forward svc/quizflow-svc 8080:80
```

Access at: `http://localhost:8080`

#### Step 6: Generate load and watch auto-scaling

Terminal 1 – Watch HPA and pods:

```bash
watch -n 2 'kubectl get hpa,pods'
```

Terminal 2 – Run load test:

```bash
python load-test.py --url http://localhost:8080 --duration 120 --workers 10
```

**What to observe:**
- CPU utilization rises above 60%
- HPA increases pod replicas from 2 → up to 12
- New pods start and join the load balancer
- After load stops, pods scale down (after 5-minute stabilization)

#### Step 7: Clean up

```bash
kubectl delete -f k8s-autoscaling.yaml
```

---

## 📊 Auto-Scaling Policies Explained

### Docker Compose Scaling
- **Trigger**: Manual (`docker-compose up --scale quizflow=N`)
- **Mechanism**: NGINX upstream uses Docker DNS to discover all `quizflow` container IPs
- **Use case**: Demonstrate load balancing across multiple instances

### Kubernetes HPA (Horizontal Pod Autoscaler)
- **Trigger**: CPU > 60% OR Memory > 70%
- **Scale-up**: Add up to 3 pods per 30 seconds (or 100% increase)
- **Scale-down**: Remove 1 pod per minute (after 5-minute cooldown)
- **Range**: Minimum 2 pods, Maximum 12 pods
- **Use case**: Automatic response to real traffic spikes

### Application-Level Load Simulation
- **Endpoint**: `POST /simulate-load`
- **Parameters**: `duration_seconds` (max 30), `intensity` (0.0–1.0)
- **Use case**: Simulate CPU-intensive quiz processing for demo purposes

---

## 🎯 Demonstration Script (What to Show in Presentation)

### Slide 1: Architecture
```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Users     │────▶│   NGINX     │────▶│  QuizFlow   │
│  (Browser)  │     │ (Load Bal)  │     │  Instance 1 │
└─────────────┘     └─────────────┘     ├─────────────┤
                                        │  QuizFlow   │
                                        │  Instance 2 │  ← Scales up!
                                        ├─────────────┤
                                        │  QuizFlow   │
                                        │  Instance 3 │
                                        └─────────────┘
```

### Slide 2: Normal State (Low Traffic)
- Show `kubectl get pods` → 2 pods running
- Show `kubectl get hpa` → 10% CPU utilization
- Access the app normally

### Slide 3: Load Spike
- Run `python load-test.py --workers 20 --duration 60`
- Show terminal with `watch kubectl get hpa,pods`
- Narrate: "As CPU crosses 60%, HPA creates new pods"

### Slide 4: Scaling in Action
- Show pod count increasing: 2 → 4 → 7 → ...
- Show HPA status: `REPLICAS: 7/12, TARGET: 65%/60%`
- Show `kubectl top pods` – CPU distribution across pods

### Slide 5: Cool Down
- Stop load test
- Wait 5 minutes (stabilization window)
- Show pods gradually terminating back to 2

### Live Commands to Run

```bash
# 1. Check current state
kubectl get pods,hpa,svc

# 2. Start load in background
python load-test.py --url http://localhost:8080 --workers 15 --duration 90 &

# 3. Watch scaling happen (run in separate terminal)
watch -n 2 'kubectl get hpa quizflow-hpa && echo "---" && kubectl get pods -l app=quizflow'

# 4. Check per-pod metrics
kubectl top pods -l app=quizflow

# 5. Check app is still responsive during high load
curl http://localhost:8080/health
```

---

## 🔧 Troubleshooting

| Issue | Solution |
|-------|----------|
| HPA shows `<unknown>` | Install metrics-server: `kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml` |
| ImagePullBackOff | Ensure image is built locally with `imagePullPolicy: Never` or pushed to registry |
| Port already in use | Change host port in docker-compose.yml or use `kubectl port-forward` |
| Load test fails | Check URL matches your deployment (5000 for local, 9090 for Docker, 8080 for K8s port-forward) |
| Pods not scaling down | HPA has 5-minute stabilization window by design – wait or check `kubectl describe hpa` |

---

## 📁 Files Reference

| File | Purpose |
|------|---------|
| `app.py` | Flask backend with `/health`, `/metrics`, `/simulate-load` endpoints |
| `Dockerfile` | Multi-stage build for production-ready container |
| `docker-compose.yml` | Local orchestration with NGINX load balancer |
| `nginx.conf` | Round-robin/least-conn load balancing config |
| `k8s-autoscaling.yaml` | Full K8s deployment with HPA, PDB, probes |
| `load-test.py` | Python script to generate concurrent load |
| `DEPLOYMENT.md` | This guide |

