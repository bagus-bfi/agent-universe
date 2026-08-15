# Synthetic Go service evidence map

| Area | Path | Evidence |
|---|---|---|
| Module | `go.mod` | Go module and dependency versions |
| HTTP handler | `internal/http/application_handler.go` | Authenticated application routes |
| PostgreSQL repository | `internal/store/application_repository.go` | Transactional application persistence |
| Redis cache | `internal/cache/rate_limit.go` | Request rate-limit counters |
| RabbitMQ publisher | `internal/messaging/application_publisher.go` | Submitted-event publishing boundary |
| RabbitMQ consumer | `internal/messaging/status_consumer.go` | Downstream application status consumer |
| Migrations | `db/migrations/` | Versioned PostgreSQL schema changes |
| Tests | `internal/http/application_handler_test.go` | Go HTTP handler tests |
| Tests | `internal/store/application_repository_test.go` | Repository integration tests |

## Commands

- `go test ./...`
- `golangci-lint run`
