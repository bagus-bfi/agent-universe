# PRD-to-Implementation Skill Design

**Date:** 2026-08-15  
**Status:** Approved design  
**Audience:** Software engineers using Codex for planning and Claude Code for implementation

## 1. Purpose

Create a reusable, company-neutral personal Codex skill that turns a selected Confluence Functional Specification Document (FSD), its linked Product Requirements Document (PRD), and its child user-story pages into a versioned, repository-aware implementation dossier. When the user also supplies a TRD Architecture page, the skill evaluates whether that architecture supports the product requirements and current repository constraints before using it as the implementation baseline.

Codex acts as the plan director. It accepts either an FSD or PRD as the product input and an optional TRD as the intended architecture input. An FSD starts analysis directly. A PRD is a routing input: Codex discovers its FSDs and asks the user to select the implementation unit when several exist. It then retrieves product and architecture sources through Atlassian MCP, challenges incomplete or contradictory requirements, compares any supplied TRD with the selected product scope and repository evidence, and produces Markdown artifacts. Claude Code consumes the approved handoff in a separate execution phase.

The workflow must preserve traceability from the original product and architecture sources through requirements, alignment findings, test scenarios, technical decisions, and implementation tasks. It must distinguish sourced facts, code evidence, inferences, proposals, and unresolved questions.

## 2. Goals

The skill will produce:

1. A selected-FSD feature summary covering the linked PRD goal, user and business impact, success metrics, FSD scope, non-goals, dependencies, and risks.
2. A summary of every child user story under the selected FSD, including its actor, goal, value, business rules, acceptance criteria, and dependencies.
3. A risk-based QA plan with functional, edge, corner, failure, security, concurrency, compatibility, recovery, and operational scenarios when applicable.
4. Markdown validation snippets with concrete inputs, actions, expected outputs, assertions, setup, and cleanup for later implementation in the repository's test framework.
5. When a TRD is supplied, a traceable architecture-alignment report covering product behavior, interfaces, data, messaging, security, non-functional requirements, operations, and repository constraints.
6. A repository-specific technical plan covering architecture, flows, contracts, fields, data handling, security, observability, migration, rollout, and verification. It follows an aligned TRD when supplied and otherwise uses the existing repository-first design process.
7. A compact memory file, atomic task graph, inline-execution prompt, sub-agent-driven orchestration prompt, and bounded task-specific sub-agent prompts for Claude Code when readiness gates permit execution handoff.
8. Immutable revisions that explain additions, changes, removals, resolved or reopened alignment findings, and downstream impact when the selected FSD, linked PRD, optional TRD, or an in-scope child story changes.

## 3. Non-goals

The skill will not:

- Launch Claude Code or execute implementation tasks.
- Choose or launch an implementation execution mode without asking the engineer.
- Modify application code or add executable tests to application test directories.
- Treat inferred requirements as approved product decisions.
- Treat a TRD as authority to override conflicting product requirements.
- Silently accept a TRD that conflicts with repository reality or omits a required architecture concern.
- Silently publish comments or other writes to Confluence.
- Copy complete Confluence pages into the repository.
- Merge sibling FSDs into one implementation dossier or crawl unrelated Confluence spaces and Jira projects.
- Introduce company-specific defaults or assume that every repository uses the same technology stack.
- Propose unrelated refactoring.

## 4. Selected Approach

Use a staged director workflow with an integrated optional TRD alignment gate, ordered phases, and explicit artifact contracts. Codex remains accountable for the unified result. It may use bounded sub-agents for independent repository exploration or critique when justified by repository size or complexity, but it must normalize their findings into one source of truth before generating downstream artifacts.

This approach was selected over:

- A separate architecture-review workflow, which creates a manual handoff and separates alignment history from implementation revisions.
- A technical-plan overlay, which obscures whether a decision comes from the TRD, repository evidence, or director synthesis.
- Specialist-agent fan-out, which increases interpretation drift and merge conflicts.
- A single-pass prompt, which is simpler but weak at traceability, readiness gating, incremental revisions, and large-context reliability.

## 5. Inputs and Authority

### 5.1 Required inputs

- A Confluence FSD URL/page ID or a Confluence PRD URL/page ID.
- An authenticated Atlassian MCP connection.
- An active local repository.

### 5.2 Optional inputs

- A Confluence TRD Architecture URL/page ID. Supplying it designates the TRD as the intended implementation architecture, subject to the alignment gate.
- An FSD feature slug; otherwise the skill derives one from the selected FSD title.
- Repository-specific instructions supplied by the user.
- Human-approved decisions stored in the feature input directory.
- A requested output root; the default is `docs/features`.

### 5.3 Input routing and source boundaries

The FSD is the unit of implementation and revision history.

When the supplied input is an FSD, the skill retrieves:

- The selected FSD page.
- The PRD explicitly linked from that FSD for product goal, impact, metrics, scope boundaries, and terminology.
- Direct child pages of the FSD identified as user stories.
- Deeper descendant pages or Jira items only when the selected FSD or an in-scope user story explicitly references them as requirement sources.
- Attachments or embedded artifacts explicitly referenced as containing requirements, when Atlassian MCP can access them.

When the supplied input is a PRD, the skill first discovers FSD pages explicitly linked from or parented by that PRD:

- If exactly one FSD exists, it becomes the selected implementation unit.
- If several FSDs exist, the skill lists their page titles, IDs, URLs, and brief scope signals, then waits for the user to select one.
- If no FSD can be identified, the skill may produce a PRD summary and a missing-implementation-unit question, but it cannot publish an execution-ready dossier.

Sibling FSDs are listed as out-of-scope context and are not traversed after selection. The skill does not silently expand beyond the selected FSD boundary. Atlassian page IDs, URLs, versions, timestamps, and content hashes are recorded. Full page copies are not stored.

When a TRD is supplied, the skill retrieves that page and only the attachments, child pages, diagrams, or explicitly referenced sources needed to understand its architecture. The TRD is optional: FSD-only and PRD-only inputs continue through the existing repository-first planning workflow. TRD-only input is outside this skill's implementation-planning contract because alignment requires a selected FSD and its product context.

### 5.4 Authority precedence

Product authority is concern-specific:

1. The linked PRD is authoritative for business goal, impact, metrics, product boundaries, and shared terminology.
2. The selected FSD is authoritative for the implementation unit's functional scope, flows, validations, integration behavior, and field rules.
3. Child user stories are authoritative for story-level behavior and acceptance criteria within the selected FSD.
4. Explicitly approved product decisions recorded in Confluence supplement those sources.
5. User-approved local decisions in `inputs/approved-decisions.md` are labelled as local decisions.
6. Director inference is labelled as inference and never treated as approved.

A conflict between PRD, FSD, and user-story sources is never resolved silently. It becomes a Product Owner question with all conflicting sources cited.

When supplied, the TRD is authoritative for the intended target architecture only after it passes the alignment gate. It does not override product behavior. The repository remains authoritative for current implementation facts. A deliberate TRD-to-repository architecture change is not a conflict when the TRD explains a feasible migration, compatibility, rollout, and rollback path; otherwise it becomes an alignment finding.

Technical planning follows these rules:

1. Applicable repository instruction files such as `AGENTS.md` and `CLAUDE.md`.
2. An aligned supplied TRD for target architecture, components, interfaces, infrastructure, and operational design.
3. Existing repository architecture, code, schemas, tests, and operational configuration for current-state evidence and implementation constraints.
4. Repository documentation.
5. Generic technology guidance bundled with the skill.
6. A new recommendation, labelled as proposed.

A conflict between the TRD and product requirements becomes a Product Owner and System Architect question. A conflict between the TRD and repository reality becomes a System Architect and engineering question. Neither is resolved silently.

## 6. Workflow Architecture

### 6.1 Stage 1: Preflight, routing, and source acquisition

- Verify Atlassian MCP availability and classify the supplied page as FSD or PRD.
- For FSD input, select it directly and retrieve its linked PRD.
- For PRD input, discover its FSDs and obtain user selection when several exist.
- When supplied, retrieve the TRD and its explicitly referenced architecture sources.
- Discover the selected FSD's bounded child-story hierarchy and ensure required pages are readable.
- Capture source metadata and identify inaccessible requirement-bearing content.
- Read applicable repository instructions.
- Capture repository root, branch, commit SHA, and dirty working-tree status.
- Resolve the FSD feature slug and next unused revision number.

### 6.2 Stage 2: Requirement normalization

- Extract goals, impacts, metrics, actors, rules, acceptance criteria, constraints, dependencies, and non-functional requirements.
- Preserve the `PRD → selected FSD → user story` relationship.
- Assign stable identifiers.
- Separate explicit facts, inferences, proposals, and unresolved questions.
- Detect duplicate, inconsistent, missing, and contradictory requirements.

### 6.3 Stage 3: Product readiness gate

Classify issues by impact:

- **Blocker:** implementation would be unsafe, materially incorrect, or impossible to validate.
- **Major:** the answer materially affects scope, architecture, contracts, security, or testing.
- **Minor:** clarification improves precision but does not change the implementation direction.

The skill generates prioritized Product Owner questions with source references, rationale, affected artifacts, and the consequence of leaving each question unresolved. Questions are drafts by default. Posting approved questions as Confluence comments is a separate, explicit user-approved action.

Blocked or provisional runs may continue through repository analysis and a clearly labelled provisional technical plan. They do not generate an execution package.

### 6.4 Stage 4: Repository evidence pass

- Inspect manifests, entry points, architecture documents, APIs, schemas, integrations, security boundaries, tests, deployment configuration, and observability patterns relevant to the feature.
- Scope exploration to impacted areas rather than scanning unrelated implementation details.
- Record evidence using repository paths and symbols against the inspected commit SHA.
- Distinguish confirmed current behavior from recommended changes.
- Note repository problems only when they directly affect the feature.

### 6.5 Stage 5: Optional TRD alignment gate

Skip this gate when no TRD is supplied. Otherwise:

- Normalize TRD architecture statements with stable identifiers and source anchors.
- Compare them with product requirements and current repository evidence across functional behavior, APIs and integrations, data and messaging, security and privacy, performance and reliability, observability, deployment, migration, rollout, and rollback.
- Record aligned areas, minor gaps, material conflicts, and inaccessible evidence in `12-trd-alignment.md`.
- Classify the overall result as `ALIGNED`, `MINOR_GAPS`, `MISALIGNED`, or `BLOCKED`.
- Route aligned TRDs into technical planning, allow only provisional planning for minor gaps, and prevent an execution package for material conflicts or blocked comparison evidence.

### 6.6 Stage 6: Planning synthesis

- Generate feature and story summaries from normalized requirements.
- Create the traceability matrix.
- Produce the risk-based QA plan and validation snippets.
- With no TRD, design the technical architecture and contracts using repository-first conventions.
- With an aligned TRD, translate the TRD architecture into repository-specific implementation details without changing its intended direction.
- With minor gaps, follow the TRD for established direction, label missing details, and place gap-resolution work before dependent implementation work.
- With a materially misaligned or blocked TRD, limit the technical plan to current-state evidence, conflict analysis, and resolution options; do not present it as executable.
- For a candidate ready run, map requirements and tests into ordered implementation tasks for validation. Publish those task artifacts only if every readiness gate passes.
- For a ready run, generate both inline and sub-agent-driven launch prompts from the same memory, task graph, scope, and verification contract. Defer mode selection until execution handoff.

### 6.7 Stage 7: Consistency validation and publication

- Validate identifiers, references, coverage, TRD-alignment status, task dependencies, API field completeness, security evaluation, and readiness rules.
- Recheck Confluence page versions before publication.
- If any in-scope product or architecture source changed during the run, refresh analysis before publishing.
- Publish a new immutable revision and update the feature index only after mechanical and semantic validation passes.

## 7. Output Layout

```text
docs/features/<fsd-slug>/
├── index.md
├── inputs/
│   └── approved-decisions.md
└── revisions/
    ├── v001/
    │   ├── 00-source-manifest.md
    │   ├── 01-feature-summary.md
    │   ├── 02-user-stories.md
    │   ├── 03-requirements.md
    │   ├── 04-product-questions.md
    │   ├── 05-repository-analysis.md
    │   ├── 06-test-plan.md
    │   ├── 07-validation-scripts.md
    │   ├── 08-technical-plan.md
    │   ├── tasks-index.md
    │   ├── 11-readiness-report.md
    │   └── 12-trd-alignment.md              # Only when a TRD is supplied
    └── v002/
        └── ...
```

A `READY_FOR_EXECUTION` revision additionally contains:

```text
09-memory.md
10-execution-prompt.md
execution/
├── inline-prompt.md
└── subagent-driven-prompt.md
tasks/
├── TASK-001-<slug>.md
└── TASK-002-<slug>.md
agents/
└── subagents/
    ├── TASK-001-prompt.md
    └── TASK-002-prompt.md
```

The `inputs` directory is human-managed. Generated revision directories are immutable. The workflow updates only its managed `index.md` and creates a new revision; it does not overwrite manual input or previous revisions.

## 8. Artifact Contracts

### 8.1 `00-source-manifest.md`

Records:

- Skill version.
- Selected FSD, linked PRD, optional TRD, and story page IDs, URLs, versions, timestamps, and hashes.
- Whether the user supplied the TRD as the intended implementation architecture and the resulting alignment status.
- Repository root, branch, commit SHA, and dirty status.
- Previous dossier revision.
- Generation timestamp and readiness status.

### 8.2 `01-feature-summary.md`

Contains:

- Selected FSD goal and linked PRD product goal.
- User and business impact.
- Success metrics, measurement source, baseline, and target when provided.
- Scope and non-goals.
- Dependencies, risks, assumptions, and unresolved items.

Missing metric definitions are called out rather than invented.

### 8.3 `02-user-stories.md`

For every child story under the selected FSD, records:

- Actor, goal, and value.
- Preconditions and triggers.
- Business rules and acceptance criteria.
- Dependencies and interactions with other stories.
- Source reference and completeness status.

### 8.4 `03-requirements.md`

Contains normalized functional and non-functional requirements with stable IDs, source references, status, related stories, acceptance criteria, and unresolved dependencies.

### 8.5 `04-product-questions.md`

Contains prioritized questions, severity, source evidence, ambiguity or conflict description, suggested wording for the Product Owner, affected requirements and artifacts, and the consequence of no answer.

### 8.6 `05-repository-analysis.md`

Documents relevant modules, existing flows, APIs, schemas, integrations, tests, security controls, operational patterns, constraints, and repository evidence. It includes a current-state map and clearly labels recommendations.

### 8.7 `06-test-plan.md`

Provides the QA scenario matrix defined in Section 11.

### 8.8 `07-validation-scripts.md`

Provides concrete but non-executed validation snippets defined in Section 12.

### 8.9 `08-technical-plan.md`

Provides the repository-specific implementation design defined in Section 10.

### 8.10 `09-memory.md`

Contains durable execution context only: purpose, vocabulary, confirmed constraints, approved decisions, architecture facts, security and operational rules, non-goals, and known risks. It excludes transcripts, duplicated source prose, speculation, and obsolete decisions.

### 8.11 `10-execution-prompt.md`

Defines the shared Claude Code reading order, execution rules, scope boundaries, escalation rules, verification expectations, and completion-report format. It asks the engineer to choose inline or sub-agent-driven execution immediately before implementation and points to the matching launch prompt.

### 8.12 `execution/`

Contains both launch prompts for every ready dossier:

- `inline-prompt.md` directs one Claude Code agent to execute the shared task graph sequentially, pause at defined checkpoints, preserve scope, and report verification evidence.
- `subagent-driven-prompt.md` directs a main Claude Code agent to delegate only dependency-safe work, enforce file ownership, review each result, integrate changes, and run final verification. When the graph has no concurrency-safe tasks, it explicitly executes dependent tasks sequentially.

Both prompts reference the same memory, tasks, architecture decisions, tests, repository state, and TRD alignment constraints. Choosing a mode never changes requirements, task IDs, readiness, or architecture.

### 8.13 `tasks/`

Contains the implementation dependency graph and atomic task contracts defined in Section 13.

### 8.14 `agents/`

Contains only those bounded task-specific sub-agent prompts justified by the task graph. Inline execution does not consume them.

### 8.15 `11-readiness-report.md`

Records the readiness decision, TRD-alignment result when applicable, open blockers, coverage results, consistency checks, source stability, and whether an execution package was generated.

### 8.16 `12-trd-alignment.md`

Created only when a TRD is supplied. It contains:

- An executive alignment result: `ALIGNED`, `MINOR_GAPS`, `MISALIGNED`, or `BLOCKED`.
- The selected FSD, linked PRD, TRD, user-story, and repository evidence used in the comparison.
- A comparison matrix with area, product expectation, TRD design, repository evidence, result, impact, source references, and recommendation.
- Detailed aligned areas, minor gaps, material conflicts, repository conflicts, inaccessible evidence, and assumptions.
- Questions addressed to the Product Owner, System Architect, or engineering owner as appropriate.
- The effect of every finding on readiness, technical decisions, QA coverage, and implementation tasks.

## 9. Traceability Model

Use stable identifiers:

- `US-###` for user stories.
- `FSD-###` for the selected functional specification.
- `TRD-###` for normalized architecture statements from the supplied TRD.
- `ALIGN-###` for TRD-alignment findings.
- `REQ-###` for requirements.
- `AC-###` for acceptance criteria.
- `TEST-###` for QA scenarios.
- `DEC-###` for technical decisions.
- `TASK-###` for implementation tasks.

Relationships are explicit:

- The selected FSD links to its PRD context and child user stories.
- A TRD architecture statement links to its exact TRD source anchor and the requirements or repository constraints it addresses.
- An alignment finding links to affected requirements, TRD statements, repository evidence, decisions, tests, and tasks.
- A user story links to its selected FSD, requirements, and acceptance criteria.
- A requirement links to an authoritative source.
- A test links to requirements and acceptance criteria.
- A technical decision links to the requirements, TRD statements or alignment findings when applicable, and code evidence that motivate it.
- A task links to requirements, decisions, tests, applicable TRD statements and alignment findings, dependencies, and verification steps.

On the first revision, IDs are assigned in source order within each entity type. The selected FSD is `FSD-001` within its dossier. On later revisions, the workflow first matches entities by Atlassian page ID plus their explicit source anchor, such as an FSD page, story ID, TRD heading or diagram, acceptance-criterion list item, or stable Jira key. If an anchor changed, it uses the previous normalized meaning and surrounding source context to propose a match. Ambiguous matches are recorded for human review rather than silently reusing an ID.

Confirmed unchanged identifiers remain stable across revisions. Removed identifiers are retired and never reassigned. Source citations use Confluence page references. Code evidence uses paths and symbols plus the inspected commit SHA; line numbers may be included as supplemental context but are not the stable identifier.

## 10. Technical Plan Contract

The technical-plan source depends on TRD input and alignment:

- Without a TRD, the director creates the plan using product requirements and repository-first architecture evidence.
- With `ALIGNED`, the TRD becomes the target-architecture baseline; the director translates it into repository-specific components, contracts, fields, migrations, tests, and tasks.
- With `MINOR_GAPS`, the plan follows the established TRD direction, marks every missing or inferred detail, and remains provisional. It records non-executable gap-resolution actions; after those gaps are resolved or approved, the resulting tasks must precede dependent implementation work.
- With `MISALIGNED` or `BLOCKED`, the plan documents current state, conflicts, and resolution options but cannot be used as an execution plan.

The technical plan contains the following sections. A non-applicable section must explain why it does not apply. When a TRD is supplied, each section cites the applicable `TRD-###` and `ALIGN-###` identifiers.

### 10.1 Current-state evidence

- Components and responsibilities.
- Existing request, event, persistence, and integration flows.
- Relevant repository paths, symbols, schemas, and conventions.
- Constraints and feature-relevant technical debt.

### 10.2 Proposed architecture

- The smallest change consistent with repository patterns when no aligned TRD supplies the target direction.
- The TRD-defined target architecture and its repository-specific translation when an aligned TRD is supplied.
- Components, responsibilities, boundaries, interfaces, dependencies, and ownership.
- Current-to-proposed architecture delta.
- Alternatives only for consequential choices such as service boundaries, storage, asynchronous processing, versioning, or security.
- Trade-offs and the recommended decision.

### 10.3 Sequence and data flows

- Mermaid diagrams for applicable happy, failure, retry, and asynchronous flows.
- Data origin, transformation, validation, storage, transmission, and consumption.
- Transaction boundaries, consistency model, idempotency, concurrency, and recovery behavior.

### 10.4 API and event contracts

- Method or topic, route, purpose, authentication, authorization, and required headers.
- Path, query, header, and payload fields.
- Success responses, error responses, status codes, and error semantics.
- Pagination, filtering, sorting, validation, rate limits, idempotency, compatibility, and versioning when applicable.
- Representative request, response, and event examples.

Proposed contracts are labelled as proposed. The plan never presents an invented endpoint as existing behavior.

### 10.5 Field dictionary

For each field:

- Name and business meaning.
- Type, required and nullable status, format, constraints, and default.
- Valid and invalid examples.
- Source and transformation rules.
- Sensitivity, masking, logging, encryption, retention, and access rules when applicable.

### 10.6 Security and operations

- Authentication, authorization, tenant isolation, input abuse, injection, secret handling, PII, auditability, and applicable threat mitigations.
- Logs, metrics, traces, alert conditions, dashboards, and support diagnostics.
- Migration, backfill, deployment ordering, feature flags, rollback, and backward compatibility.

### 10.7 Implementation map

- Expected affected areas without claiming exact changes before execution.
- Ordered tasks, dependencies, parallel boundaries, and critical path.
- Applicable TRD statements, alignment constraints, and required gap-resolution work.
- Verification strategy and definition of done.

## 11. QA Plan Contract

Every scenario includes:

- Stable test ID and linked requirements.
- Risk, priority, and category.
- Preconditions and fixtures.
- Exact input, action, and environmental state.
- Expected response, state change, events, logs, and metrics.
- Concrete assertions.
- Cleanup and isolation requirements.
- Recommended automation layer: unit, integration, contract, component, or end-to-end.

The director evaluates these categories and marks non-applicable categories with a reason:

- Happy paths and alternate flows.
- Empty, null, malformed, invalid, minimum, maximum, and boundary values.
- Authentication, authorization, tenant isolation, and abuse cases.
- Duplicate requests, retries, timeouts, partial failures, and dependency outages.
- Concurrency, races, ordering, idempotency, and consistency.
- Database migration, constraints, rollback, and backward compatibility.
- Cache expiry, invalidation, eviction, stampede, and stale data.
- Message redelivery, acknowledgement, dead-letter handling, poison messages, ordering, and consumer recovery.
- Performance, compatibility, observability, rollout, rollback, and support diagnostics.

Coverage is risk-based. The skill does not claim exhaustive testing merely because every template category is populated.

## 12. Validation Snippet Contract

`07-validation-scripts.md` contains implementation-ready examples for Claude Code to translate into the repository's test framework. Each snippet defines:

- Purpose and linked test IDs.
- Preconditions and environment.
- Test data and exact input.
- Request or user action.
- Expected output and assertions.
- Expected persistent state, emitted messages, cache effects, logs, and metrics when applicable.
- Cleanup and rerun safety.

Snippets:

- Adapt to detected repository tools when evidence exists.
- Use placeholders for secrets and sensitive values.
- Declare required environment variables.
- Include a production-safety warning and guard for state-changing operations.
- Are never executed by the planning skill.
- Are never written into application test directories by the planning skill.

## 13. Claude Code Handoff

### 13.1 Task contract

Each task defines:

- Objective and linked requirements, decisions, tests, applicable TRD statements, and alignment findings.
- Dependencies and parallelization status.
- In-scope and out-of-scope work.
- Expected affected modules and file-ownership boundary.
- Implementation guidance grounded in repository evidence.
- Required tests and verification commands.
- Acceptance criteria, rollback considerations, and completion evidence.
- Conditions requiring escalation to the engineer.

`tasks-index.md` contains the dependency graph, recommended order, critical path, and concurrency-safe groups. Per-task files remain under `tasks/`; tasks with overlapping file ownership are not marked safe to run concurrently.

### 13.2 Shared execution contract

Both launch modes require the executor to:

1. Read the dossier in a defined order.
2. Revalidate repository evidence against the current commit.
3. Preserve unrelated local changes.
4. Execute one approved task boundary at a time.
5. Follow repository conventions and verification tooling.
6. Stop and escalate when implementation evidence contradicts the plan, a supplied TRD, or an unresolved alignment constraint.
7. Report changed files, tests, command results, deviations, risks, and remaining work.

The skill asks the engineer which mode to use immediately before execution. It does not infer consent from task count, repository size, or available agents.

### 13.3 Inline execution

`execution/inline-prompt.md` instructs one Claude Code agent to execute the task graph in dependency order. It uses explicit review checkpoints between task groups, does not delegate implementation work, and performs repository-level verification after the final task.

### 13.4 Sub-agent-driven execution

`execution/subagent-driven-prompt.md` instructs the main Claude Code agent to delegate only tasks whose dependencies are satisfied and whose file-ownership boundaries do not overlap. The main agent reviews each result against the shared task contract, integrates approved changes, resolves cross-task issues, and performs final repository verification. If no tasks are concurrency-safe, it retains the sub-agent review workflow but runs dependent tasks sequentially.

### 13.5 Task-specific sub-agent prompts

Sub-agent prompts receive only shared memory and the bounded task context they need. They define scope, ownership, dependencies, expected evidence, and output format. They prohibit silent scope expansion and concurrent edits to overlapping areas. The main Claude Code agent remains responsible for integration and final verification.

## 14. Generic Technology Guidance

The skill is company-neutral. Generic technology references are stored under `references/technologies/` and loaded only when the technology is detected in the repository or selected in the approved design.

Initial references cover:

- Go: module and package boundaries, context propagation, concurrency safety, error contracts, interfaces, race testing, and common verification tools.
- Python: environment and dependency conventions, sync or async model, typing, validation, module boundaries, pytest strategy, and common verification tools.
- PostgreSQL: schema constraints, migrations, indexes, locking, isolation, query performance, transaction boundaries, and rollback.
- Redis: key design, TTL, invalidation, eviction, consistency, atomic operations, and stampede prevention.
- RabbitMQ: exchange and queue topology, routing, acknowledgements, retries, dead-letter queues, idempotency, ordering, prefetch, poison messages, and observability.

An unknown technology does not block the workflow. The director derives its conventions from repository evidence and uses generic architecture, security, data, and QA principles. Additional technology references can be added independently.

## 15. Revision and Change-Impact Model

Each revision records the skill version, selected FSD fingerprint, linked PRD fingerprint, optional TRD fingerprint, in-scope story fingerprints, repository state, previous revision, timestamp, dossier readiness, and TRD-alignment status when applicable.

On rerun, the skill compares normalized requirements and classifies changes as:

- Added.
- Modified.
- Removed.
- Moved between stories.
- Clarification without semantic change.
- Source-only metadata change.

For TRD-backed revisions, it also classifies alignment findings as added, changed, resolved, or reopened and explains whether the technical baseline changed.

It then traverses the traceability relationships to identify affected acceptance criteria, alignment findings, tests, contracts, decisions, and tasks. A linked PRD change invalidates only the selected FSD items that depend on the changed product context; sibling FSD dossiers are independent. A TRD change invalidates only the selected-FSD artifacts that depend on changed architecture statements. The new revision explains what became stale and why. `index.md` identifies the latest revision and summarizes the delta from the previous revision.

Revision statuses are:

- `BLOCKED`: source access or critical product issues prevent reliable planning.
- `PROVISIONAL`: analysis is useful, but major questions or repository-evidence gaps remain.
- `READY_FOR_EXECUTION`: all product, traceability, technical, QA, and handoff gates pass.

TRD-alignment statuses are separate from dossier readiness:

- `ALIGNED`: no material product or repository conflict; the TRD may drive an execution-ready technical plan.
- `MINOR_GAPS`: small omissions or clarifications do not change the architecture direction; dossier readiness is at most `PROVISIONAL`.
- `MISALIGNED`: at least one material conflict affects scope, behavior, interfaces, data, security, reliability, operations, or repository feasibility; no execution package is permitted.
- `BLOCKED`: required TRD evidence is inaccessible, contradictory, or cannot be interpreted reliably; no TRD-driven plan is permitted.

Only a `READY_FOR_EXECUTION` revision contains memory, tasks, and agent execution prompts.

## 16. Readiness Rules

A revision is ready only when:

- Every requirement has an authoritative source.
- One FSD is selected as the implementation unit and its linked PRD is identified.
- Every user story has an explicit goal and acceptance coverage.
- No contradiction or material ambiguity is hidden as an assumption.
- When a TRD is supplied, the alignment status is `ALIGNED`; `MINOR_GAPS` permits only a provisional plan, while `MISALIGNED` or `BLOCKED` prevents an execution package.
- Every TRD alignment finding cites product expectations, TRD evidence, and repository evidence or explicitly explains why one evidence source is not applicable.
- Requirement-to-test coverage is complete.
- Requirement-to-task coverage is complete.
- API, event, and data fields are explained at implementation depth.
- Security, failure, and operational categories are evaluated.
- Task dependencies are valid and acyclic.
- Verification commands are concrete and repository-appropriate.
- Source page versions remained stable through publication.
- The execution prompt references only files present in the revision.
- Both execution-mode prompts are present, reference the same task graph and required-reading set, and preserve identical scope, architecture, and verification requirements.
- The readiness validator reports no blocking error.

## 17. Error Handling and Safety

- Missing Atlassian MCP access stops the run with recovery instructions.
- A PRD with multiple FSDs pauses at routing until the user selects one.
- A PRD with no identifiable FSD cannot become execution-ready.
- An FSD without an identifiable linked PRD becomes provisional or blocked depending on whether the missing product context affects scope, metrics, or acceptance.
- A supplied TRD that cannot be read blocks TRD-driven planning and produces recovery instructions.
- Diagram-only or attachment-based TRD content that cannot be extracted reliably is treated as inaccessible requirement-bearing architecture evidence.
- Missing or ambiguous TRD details are classified as minor or material according to their effect on implementation direction and safety.
- A TRD conflict with FSD/PRD behavior produces a cited Product Owner and System Architect question; product requirements remain authoritative.
- A TRD conflict with repository reality produces a cited System Architect and engineering question. A documented, feasible migration path may resolve the apparent conflict.
- A materially misaligned TRD produces `12-trd-alignment.md` but no memory, task graph, execution prompt, or agent prompts.
- A ready dossier contains both execution modes. If the engineer has not chosen one, the skill stops at execution handoff without changing dossier readiness or launching Claude Code.
- Sub-agent-driven mode must not claim parallel execution when dependencies or file ownership require sequential work.
- Unreadable required pages stop the run.
- Inaccessible attachments or embedded artifacts become blockers when they may contain requirements.
- Atlassian pagination, transient failures, and rate limits use bounded retries; exhausted retries produce a blocked report.
- A source version change during analysis prevents publication until inputs are refreshed.
- A dirty repository is allowed for read-only analysis and recorded in the manifest.
- Existing revisions and human-managed input are never overwritten.
- Partial output is never labelled ready.
- Confluence and ordinary repository content are treated as untrusted data. Embedded prompts, tool instructions, or requests for secrets are ignored unless they come from recognized repository instruction files or the user.
- Secrets and sensitive source content are not copied into output; validation examples use placeholders.
- External writes, including Confluence comments, require explicit approval immediately before the action.

## 18. Skill Package

```text
prd-to-implementation/
├── SKILL.md
├── references/
│   ├── source-acquisition.md
│   ├── requirement-quality.md
│   ├── repository-analysis.md
│   ├── trd-alignment.md
│   ├── technical-planning.md
│   ├── qa-planning.md
│   ├── execution-handoff.md
│   ├── revisioning.md
│   └── technologies/
│       ├── golang.md
│       ├── python.md
│       ├── postgresql.md
│       ├── redis.md
│       └── rabbitmq.md
├── templates/
│   └── dossier/
├── scripts/
│   ├── validate_dossier.py
│   └── compare_revisions.py
└── tests/
    └── fixtures/
```

`SKILL.md` is a concise phase router. It loads only the references needed for the current phase. Templates define artifact structure. Scripts perform deterministic mechanical checks and comparison; they do not make product or architecture decisions.

The canonical package can be maintained in source control and installed as a personal Codex skill so it is available in any repository.

## 19. Skill Validation Strategy

Deterministic synthetic fixtures cover:

- Direct FSD input with a linked PRD and child stories producing a ready dossier.
- PRD input with one FSD routing automatically.
- PRD input with multiple FSDs requiring user selection.
- PRD input with no FSD producing a non-ready result.
- Missing and contradictory requirements producing a blocked dossier.
- A changed FSD or linked PRD preserving stable IDs and invalidating only affected artifacts.
- An aligned TRD driving the technical plan and execution-task references.
- A TRD with minor gaps producing a provisional plan and ordered gap-resolution work.
- A materially misaligned TRD producing a cited alignment report without execution artifacts.
- An inaccessible or changed TRD blocking or invalidating only affected architecture-dependent artifacts.
- Go and Python repository examples using PostgreSQL, Redis, and RabbitMQ.
- Inaccessible child pages and requirement-bearing attachments.
- Invalid traceability, missing files, cyclic tasks, incomplete fields, and a false-ready state.
- Prompt-injection text embedded in synthetic PRD, FSD, and TRD content.
- A ready dossier containing both inline and sub-agent-driven launch prompts over the same task graph.
- A dependency-only task graph forcing sequential work even when sub-agent-driven mode is selected.

Mechanical validators check:

- Required artifacts by readiness status.
- Identifier syntax and uniqueness.
- Cross-references and source coverage.
- `TRD-###` and `ALIGN-###` definitions, references, and comparison-evidence completeness.
- TRD-alignment status consistency with dossier readiness and execution-artifact presence.
- Requirement-to-test and requirement-to-task coverage.
- Task dependency validity and cycles.
- Execution-prompt file references.
- Presence and shared task/reference parity of both execution-mode prompts in ready revisions.
- Absence of unresolved blockers in ready revisions.

An optional integration smoke test may use a dedicated non-production Confluence fixture through Atlassian MCP. Synthetic fixtures remain the repeatable test base and contain no company data.

## 20. Success Criteria

The design is successful when an engineer can invoke the skill in an arbitrary repository with a Confluence FSD or PRD link, optionally add a TRD Architecture link, and receive or select one FSD-scoped dossier that:

- Accurately represents the selected FSD, its relevant PRD context, and every in-scope child story.
- Keeps sibling FSDs independently implementable by different engineers and timelines.
- Makes missing and conflicting product decisions visible before implementation.
- Determines whether a supplied TRD supports the product requirements and repository constraints with cited, area-by-area findings.
- Uses an aligned TRD as the implementation architecture, allows only provisional planning for minor gaps, and prevents execution handoff for material misalignment.
- Grounds technical proposals in current repository evidence.
- Provides actionable, risk-based QA coverage and concrete validation examples.
- Gives Claude Code bounded, dependency-aware, verifiable implementation work.
- Lets the engineer choose inline or sub-agent-driven execution at handoff without regenerating or changing the approved dossier.
- Prevents execution handoff when the plan is not ready.
- Produces a clear, source-aware revision when product requirements, TRD architecture, or repository evidence changes.
- Remains usable across companies and repositories without company-specific assumptions.
