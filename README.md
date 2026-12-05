# Gitea Monitoring

## Purpose
Run an open source application (Gitea, a self-hosted Git service similar to GitHub)
and **make its health visible**: is it up, how fast does it respond, what do the logs
say, and is an alert raised when something breaks?
Gitea's source code is not modified. This is a local learning project, not meant for production.

This project was built with AI assistance: Claude wrote the code and configuration files.

## Architecture
    Client      -> Gitea -> PostgreSQL
    Metrics:       Prometheus -> Gitea /metrics and exporter
                   exporter   -> Gitea /api/healthz
    Logs:          containers -> Alloy -> Loki
    Traces:        exporter -> Tempo
    Visualisation: Grafana -> Prometheus, Loki, Tempo

## What is used
| Tool | Role | File |
|---|---|---|
| Docker, Docker Compose | Run all services with one command | `docker-compose.yml` |
| Gitea | The monitored application (written in Go) | official image |
| PostgreSQL | Gitea's database | official image |
| Python exporter | Probes the health endpoint; produces metrics, logs and traces | `exporter/exporter.py` |
| unittest | Exporter tests | `exporter/test_exporter.py` |
| Prometheus | Collects metrics and evaluates alert rules | `prometheus/` |
| Grafana | Dashboard and search UI | `grafana/` |
| Alloy | Collects container logs | `alloy/config.alloy` |
| Loki | Stores logs | official image |
| OpenTelemetry | Creates traces in the exporter | `exporter/exporter.py` |
| Tempo | Stores traces | `tempo/tempo.yml` |
| GitHub Actions | Runs tests and validates the Compose file (once pushed to GitHub) | `.github/workflows/test.yml` |

## Getting started
1. Install Docker Desktop (or Docker Engine with Compose).
2. Copy `.env.example` to `.env` and change the passwords.
3. `docker compose up -d --build`
4. Create a user:
   `docker compose exec -u git gitea gitea admin user create --admin --username demo --password "Strong-Password-123" --email demo@example.com`

- Gitea: http://localhost:3000
- Grafana: http://localhost:3001 (user `admin`), dashboard: http://localhost:3001/d/gitea
- Alerts: http://localhost:9090/alerts

Stop everything with `docker compose stop`.

## Dashboard and alerts
The dashboard labels are in Turkish.
- Is Gitea up (0 red, 1 green), response time, memory, repository count
- `GiteaCalismiyor` (Gitea down): the health check has failed for 1 minute
- `GiteaYavas` (Gitea slow): response time has been above 1 second for 5 minutes

## Logs and traces
Grafana -> Explore:
- Loki: `{service="gitea"}` or `{service="exporter"} |= "up=0"`
- Tempo: search for traces of the `gitea-exporter` service

Tracing only covers the exporter's health check. It is not distributed tracing across services.

## Experiments and observations
- After creating a repository, the repository count on the dashboard went from 0 to 1.
- After `docker compose stop gitea`, the "is it up" indicator showed 0.
- Bring it back with `docker compose start gitea`.

## What we learned
- Metrics answer "how much", logs answer "what happened", traces answer "where the time went".
- The exporter runs separately, so it can still report "down" while Gitea is stopped.
- `for: 1m` in an alert rule prevents alarms caused by momentary glitches.
- `docker compose` cannot reach the engine if Docker Desktop is not running.

## Limitations
- No notifications (Alertmanager), Kubernetes or charm.
- Loki and Tempo data is not persistent.
- The `gitea`, `postgres`, `prometheus` and `grafana` image versions are not fully pinned.
- Alloy has access to the Docker socket, which is a powerful privilege.

## License
The files in this repository are MIT licensed (`LICENSE`). The tools used have their own licenses.
