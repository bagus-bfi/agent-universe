# Technical Plan

## Current state

{{CURRENT_STATE}}

## Proposed architecture

{{PROPOSED_ARCHITECTURE}}

```mermaid
sequenceDiagram
    participant Client
    participant Service
    participant Store
    Client->>Service: {{REQUEST}}
    Service->>Store: {{READ_OR_WRITE}}
    Store-->>Service: {{RESULT}}
    Service-->>Client: {{RESPONSE}}
```

```mermaid
flowchart LR
    A[{{INPUT}}] --> B[{{PROCESSING}}] --> C[{{OUTPUT}}]
```

## Alternatives considered

{{ALTERNATIVES}}

## API and event contracts

| Contract | Method or event | Input | Output | Errors | Compatibility |
|---|---|---|---|---|---|
| {{CONTRACT}} | {{METHOD}} | {{INPUT}} | {{OUTPUT}} | {{ERRORS}} | {{COMPATIBILITY}} |

## Field dictionary

| Field | Location | Type | Required | Constraints | Description |
|---|---|---|---|---|---|
| {{FIELD}} | {{REQUEST_OR_RESPONSE}} | {{TYPE}} | {{YES_NO}} | {{CONSTRAINTS}} | {{DESCRIPTION}} |

## Security

{{AUTHORIZATION_AUTHENTICATION_PRIVACY_THREATS}}

## Observability

{{LOGS_METRICS_TRACES_ALERTS}}

## Data, migration, rollout, and rollback

{{DATA_MIGRATION_ROLLOUT_ROLLBACK}}

## Implementation map

| Task | Component or path | Change | Verification |
|---|---|---|---|
| TASK-001 | {{PATH}} | {{CHANGE}} | {{VERIFICATION}} |

### DEC-001: {{DECISION_TITLE}}

**Decision:** {{DECISION}}  
**Rationale:** {{RATIONALE}}
