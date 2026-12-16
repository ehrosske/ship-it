# ship-it

A small FastAPI service used as a hands-on DevOps project: the goal is to take
an app from source code to a fully automated, monitored deployment.
All configuration lives in this repository.

> **Status:** work in progress. See the [roadmap](#roadmap).

## Features

- FastAPI application with health and version endpoints
- Unit tests with pytest
- Multi-stage Docker image running as a non-root user, with a built-in healthcheck
- Configuration via environment variables (12-factor style)

## Endpoints

| Method | Path       | Description                                             |
|--------|------------|---------------------------------------------------------|
| GET    | `/`        | Returns the current environment name (`APP_ENV`)        |
| GET    | `/health`  | Liveness check, returns `{"status": "ok"}`              |
| GET    | `/version` | Returns the deployed version (`APP_VERSION`, default `dev`) |
| GET    | `/docs`    | Interactive API documentation (Swagger UI)              |

## Configuration

Settings are read from environment variables. Copy the example file and edit it:

```bash
cp .env.example .env
```

| Variable      | Default   | Description              |
|---------------|-----------|--------------------------|
| `APP_ENV`     | `unknown` | Environment name         |
| `APP_VERSION` | `dev`     | Application version      |

The real `.env` file is git-ignored; only `.env.example` is committed.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

## Run tests

```bash
python -m pytest -v
```

## Run with Docker

```bash
docker build -t ship-it:dev .
docker run --rm -p 8000:8000 -e APP_ENV=docker -e APP_VERSION=0.1.0 ship-it:dev
```

Check it:

```bash
curl http://localhost:8000/health
curl http://localhost:8000/version
```

The image uses a multi-stage build, runs as a non-root user (`appuser`)
and defines a `HEALTHCHECK` against `/health`.

## Project structure

```
.
├── app/
│   ├── __init__.py
│   └── main.py
├── tests/
│   └── test_main.py
├── Dockerfile
├── .dockerignore
├── .env.example
├── pytest.ini
├── requirements.txt
└── README.md
```

## Roadmap

- [x] FastAPI app with health/version endpoints
- [x] Tests with pytest
- [x] Dockerfile (multi-stage, non-root, healthcheck)
- [ ] docker-compose: app + PostgreSQL + nginx
- [ ] CI with GitHub Actions (lint, test, build, Trivy scan, push to GHCR)
- [ ] Terraform: VM, network, firewall
- [ ] Ansible: provisioning and deployment
- [ ] Monitoring: Prometheus, Grafana, alerts
