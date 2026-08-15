# Synthetic Python service evidence map

| Area | Path | Evidence |
|---|---|---|
| Project | `pyproject.toml` | Python dependencies and tool configuration |
| API module | `app/api/applications.py` | Authenticated application endpoint |
| PostgreSQL repository | `app/repositories/applications.py` | Application persistence boundary |
| Redis cache | `app/cache/rate_limit.py` | Rate-limit counter cache |
| RabbitMQ worker | `app/workers/application_events.py` | Event publishing and consumption |
| Migrations | `migrations/versions/` | Versioned database migrations |
| Tests | `tests/api/test_applications.py` | Pytest API coverage |
| Tests | `tests/repositories/test_applications.py` | Repository integration coverage |

## Commands

- `pytest`
- `ruff check .`
- `mypy app`
