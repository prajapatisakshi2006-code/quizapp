# Quiz Application

## Overview

The Quiz Application is a web-based application designed to provide an interactive platform for users to access and attempt quizzes. The project combines a web frontend with a Python-based application layer and includes configurations for containerization, deployment, reverse proxy management, load testing, and Kubernetes-based autoscaling.

The project was developed to gain practical experience in web application development as well as modern deployment and infrastructure technologies.

## Features

* User login interface
* Interactive quiz interface
* Question and answer functionality
* Quiz evaluation and score calculation
* Python-based application backend
* Nginx configuration
* Docker containerization
* Docker Compose support
* Cloud deployment configuration
* Kubernetes autoscaling configuration
* Application load testing

## Technology Stack

| Technology     | Purpose                                           |
| -------------- | ------------------------------------------------- |
| HTML           | Frontend structure and user interface             |
| Python         | Backend and application logic                     |
| Nginx          | Web server and reverse proxy                      |
| Docker         | Application containerization                      |
| Docker Compose | Container orchestration for local deployment      |
| Kubernetes     | Application scaling and infrastructure management |
| Render         | Cloud deployment                                  |
| Git/GitHub     | Version control and source-code management        |

## Project Structure

```text
Quiz-Application/
│
├── __pycache__/
│
├── app.py
├── index.html
├── login.html
│
├── requirements.txt
│
├── Dockerfile
├── docker-compose.yml
├── nginx.conf
│
├── render.yaml
├── k8s-autoscaling.yaml
│
├── load-test.py
│
├── CLOUD_DEPLOYMENT.md
├── DEPLOYMENT.md
├── COMMANDS.md
└── TODO.md
```

## Application Components

### Frontend

The frontend is implemented using HTML and provides the user-facing pages of the application.

The main frontend files include:

* `index.html` — Main application/quiz interface
* `login.html` — User login interface

### Backend

The backend application is implemented in Python.

```text
app.py
```

The Python application handles the server-side functionality of the project and connects the frontend with the application logic.

### Dependencies

The Python dependencies required by the application are maintained in:

```text
requirements.txt
```

They can be installed using:

```bash
pip install -r requirements.txt
```

## Running the Application Locally

### Prerequisites

Make sure the following are installed:

* Python 3
* Git
* Docker (optional)
* Docker Compose (optional)

### Clone the Repository

```bash
git clone <repository-url>
cd Quiz-Application
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run the Application

```bash
python app.py
```

After starting the application, open the
