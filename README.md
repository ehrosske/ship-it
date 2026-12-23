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
- Infrastructure as code with Terraform (local VM via Multipass)
- Ansible playbooks for repeatable VM setup and application deployment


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


## Terraform

The VM that runs the stack is provisioned with Terraform using the
[Multipass](https://multipass.run) provider, so the whole setup is local and
free — no cloud account required.

Prerequisites: `multipass` and `terraform` installed locally.

```bash
cd terraform
terraform init
terraform plan
terraform apply
```

This creates an Ubuntu VM named `shipit` (2 vCPU, 2 GB RAM, 20 GB disk).
Print its IP:

```bash
terraform output ipv4
```

Destroy the VM when you are done (state is kept in `terraform.tfstate`,
which is git-ignored):

```bash
terraform destroy
```

> Note: this intentionally targets a local VM instead of a cloud provider,
> to keep the project free and reproducible. The same Terraform workflow
> (init/plan/apply) applies to cloud providers by swapping the provider block.


## Ansible

Two playbooks split the responsibilities:

- `playbook.yml` — installs Docker and Docker Compose on the VM.
- `deploy.yml` — copies the application code and starts the Compose stack.

Prerequisites: `ansible` installed locally, and your public SSH key added to
`~ubuntu/.ssh/authorized_keys` on the VM.

Inventory (`ansible/inventory.ini`):

```ini
[shipit]
shipit-vm ansible_host=<vm-ip> ansible_user=ubuntu ansible_ssh_private_key_file=~/.ssh/shipit
```

Deploy:
```bash
cd ansible
ansible-playbook -i inventory.ini playbook.yml   # Docker + Compose
ansible-playbook -i inventory.ini deploy.yml     # code + running stack
```

CHeck connectivity:
```bash
ansible -i inventory.ini shipit -m ping
```

## Monitoring

The app exposes Prometheus metrics at `/metrics`. Prometheus scrapes them every 15s.
Grafana is provisioned with a Prometheus datasource and an overview dashboard
(RPS, error rate, p95 latency, app up). Alert rules live in `prometheus/alerts.yml`
(`AppDown`, `HighErrorRate`).

| Service    | URL                    |
|------------|------------------------|
| Prometheus | http://localhost:9090  |
| Grafana    | http://localhost:3000  |


## Project structure

```
.
├── .github/
│   └── workflows/
│       └── ci.yml
├── ansible/
│   ├── inventory.ini
│   ├── playbook.yml
│   └── deploy.yml
├── app/
│   ├── __init__.py
│   └── main.py
├── nginx/
│   └── default.conf
├── terraform/
│   ├── main.tf
│   └── .terraform.lock.hcl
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
- [x] Terraform: VM provisioning (local Multipass provider)
- [x] Ansible: provisioning and deployment
- [x] Monitoring: Prometheus, Grafana, alerts