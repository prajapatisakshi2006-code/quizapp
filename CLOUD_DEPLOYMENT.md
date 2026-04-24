# Cloud Deployment Guide for QuizFlow

This guide shows how to deploy the `quiz-app` project to a cloud service and get a public URL that works on any device.

## Recommended cloud service: Render
Render is the easiest option for this app because it supports Docker containers directly and gives you a public HTTPS URL.

### Step 1: Push this repo to GitHub
1. Create a GitHub repository for your project.
2. Push the `quiz-app` folder to that repository.

### Step 2: Create a Render web service
1. Go to https://render.com and sign up or log in.
2. Click **New +** → **Web Service**.
3. Connect your GitHub repository.
4. Configure the service:
   - **Name**: `quizflow` (or any name you like)
   - **Environment**: `Docker`
   - **Dockerfile Path**: `Dockerfile`
   - **Branch**: `main` (or your repository branch)
   - **Root Directory**: `/`
   - **Auto Deploy**: enabled

### Step 3: Add environment variables
In Render, set these environment variables for the service:
- `PORT = 5007`
- `FLASK_ENV = production`
- `GUNICORN_WORKERS = 4`
- `GUNICORN_THREADS = 4`

### Step 4: Deploy
1. Save the service settings.
2. Render will build the Docker image and deploy the app.
3. When deployment succeeds, Render provides a public URL like `https://quizflow.onrender.com`.

### Step 5: Open the app from any device
Use the Render public URL on any phone, tablet, or computer.

## Optional: Add a `render.yaml` manifest
If you want to keep deployment configuration in the repo, use `render.yaml`.
Render reads this file automatically when deploying from GitHub.

### `render.yaml` contents
```yaml
services:
  - type: web
    name: quizflow
    env: docker
    region: oregon
    branch: main
    dockerfilePath: Dockerfile
    autoDeploy: true
    instanceType: starter
    envVars:
      - key: PORT
        value: "5007"
      - key: FLASK_ENV
        value: "production"
      - key: GUNICORN_WORKERS
        value: "4"
      - key: GUNICORN_THREADS
        value: "4"
    healthCheckPath: /health
```

## Notes
- This does not require any changes to your application source code.
- Render handles HTTPS and provides a public link automatically.
- If you want true autoscaling later, Render supports scaling settings in the service dashboard.
- If you prefer a different cloud provider (Azure, Railway, DigitalOcean), I can give you the exact steps for that platform too.
