# ship-it

[![CI](https://github.com/ehrosske/ship-it/actions/workflows/ci.yml/badge.svg)](https://github.com/ehrosske/ship-it/actions/workflows/ci.yml)

A small FastAPI service used as a hands-on DevOps project: the goal is to take
an app from source code to a fully automated, monitored deployment.
All configuration lives in this repository.

> **Status:** work in progress. See the [roadmap](#roadmap).

## Features

- FastAPI application with health and version endpoints
- Unit tests with pytest
- Multi-stage Docker image running as a non-root user, with a built-in healthcheck
- Configuration via environment variables (12-factor style)
- Notes API backed by PostgreSQL
- Docker Compose stack: app, PostgreSQL (persistent volume) and nginx reverse proxy
- CI/CD with GitHub Actions: lint, tests, Docker build, Trivy scan, push to GHCR


## Endpoints

| Method | Path       | Description                                             |
|--------|------------|---------------------------------------------------------|
| GET    | `/`        | Returns the current environment name (`APP_ENV`)        |
| GET    | `/health`  | Liveness check, returns `{"status": "ok"}`              |
| GET    | `/version` | Returns the deployed version (`APP_VERSION`, default `dev`) |
| GET    | `/docs`    | Interactive API documentation (Swagger UI)              |
| POST   | `/notes`   | Creates a note, body: `{"text": "..."}`                  |
| GET    | `/notes`   | Lists all notes                                          |


## Configuration

Settings are read from environment variables. Copy the example file and edit it:

```bash
cp .env.example .env
```

| Variable            | Default   | Description                          |
|---------------------|-----------|--------------------------------------|
| `APP_ENV`           | `unknown` | Environment name                     |
| `APP_VERSION`       | `dev`     | Application version                  |
| `POSTGRES_USER`     | -         | PostgreSQL user                      |
| `POSTGRES_PASSWORD` | -         | PostgreSQL password (set your own)   |
| `POSTGRES_DB`       | -         | PostgreSQL database name             |

`DATABASE_URL` is built from the `POSTGRES_*` variables in `docker-compose.yml`.


The real `.env` file is git-ignored; only `.env.example` is committed.

## Run tests

```bash
python -m pytest -v
```

## Run with Docker Compose

```bash
cp .env.example .env        # then set POSTGRES_PASSWORD
docker compose up -d --build
docker compose ps
```
Everything is available through nginx on port 80:
```bash
curl http://localhost/health
curl http://localhost/version
curl -X POST http://localhost/notes -H "Content-Type: application/json" -d '{"text":"hello"}'
curl http://localhost/notes
```
Stop the stack (data is kept in the pgdata volume):
```bash
docker compose down
```
**docker compose down -v**  also deletes the database volume.


## Project structure

```
.
├── app/
│   ├── __init__.py
│   └── main.py
├── nginx/
│   └── default.conf
├── tests/
│   └── test_main.py
├── Dockerfile
├── .dockerignore
├── docker-compose.yml
├── .env.example
├── pytest.ini
├── requirements.txt
└── README.md
```

## Roadmap

- [x] FastAPI app with health/version endpoints
- [x] Tests with pytest
- [x] Dockerfile (multi-stage, non-root, healthcheck)
- [x] docker-compose: app + PostgreSQL + nginx
- [x] CI with GitHub Actions (lint, test, build, Trivy scan, push to GHCR)
- [ ] Terraform: VM, network, firewall
- [ ] Ansible: provisioning and deployment
- [ ] Monitoring: Prometheus, Grafana, alerts
