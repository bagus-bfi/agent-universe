# PRD-to-Implementation Skill Design

**Date:** 2026-08-15  
**Status:** Approved design  
**Audience:** Software engineers using Codex for planning and Claude Code for implementation

## 1. Purpose

Create a reusable, company-neutral personal Codex skill that turns a selected Confluence Functional Specification Document (FSD), its linked Product Requirements Document (PRD), and its child user-story pages into a versioned, repository-aware implementation dossier.

Codex acts as the plan director. It accepts either an FSD or PRD as the initial input. An FSD starts analysis directly. A PRD is a routing input: Codex discovers its FSDs and asks the user to select the implementation unit when several exist. It then retrieves product sources through Atlassian MCP, challenges incomplete or contradictory requirements, explores the active repository, and produces Markdown artifacts. Claude Code consumes the approved handoff in a separate execution phase.

The workflow must preserve traceability from the original product source through requirements, test scenarios, technical decisions, and implementation tasks. It must distinguish sourced facts, code evidence, inferences, proposals, and unresolved questions.

## 2. Goals

The skill will produce:

1. A selected-FSD feature summary covering the linked PRD goal, user and business impact, success metrics, FSD scope, non-goals, dependencies, and risks.
2. A summary of every child user story under the selected FSD, including its actor, goal, value, business rules, acceptance criteria, and dependencies.
3. A risk-based QA plan with functional, edge, corner, failure, security, concurrency, compatibility, recovery, and operational scenarios when applicable.
4. Markdown validation snippets with concrete inputs, actions, expected outputs, assertions, setup, and cleanup for later implementation in the repository's test framework.
5. A repository-specific technical plan covering architecture, flows, contracts, fields, data handling, security, observability, migration, rollout, and verification.
6. A compact memory file, atomic task graph, main-agent prompt, and bounded sub-agent prompts for Claude Code.
7. Immutable revisions that explain additions, changes, removals, and downstream impact when the selected FSD, linked PRD, or an in-scope child story changes.

## 3. Non-goals

The skill will not:

- Launch Claude Code or execute implementation tasks.
- Modify application code or add executable tests to application test directories.
- Treat inferred requirements as approved product decisions.
- Silently publish comments or other writes to Confluence.
- Copy complete Confluence pages into the repository.
- Merge sibling FSDs into one implementation dossier or crawl unrelated Confluence spaces and Jira projects.
- Introduce company-specific defaults or assume that every repository uses the same technology stack.
- Propose unrelated refactoring.

## 4. Selected Approach

Use a staged director workflow with ordered phases and explicit artifact contracts. Codex remains accountable for the unified result. It may use bounded sub-agents for independent repository exploration or critique when justified by repository size or complexity, but it must normalize their findings into one source of truth before generating downstream artifacts.

This approach was selected over:

- Specialist-agent fan-out, which increases interpretation drift and merge conflicts.
- A single-pass prompt, which is simpler but weak at traceability, readiness gating, incremental revisions, and large-context reliability.

## 5. Inputs and Authority

### 5.1 Required inputs

- A Confluence FSD URL/page ID or a Confluence PRD URL/page ID.
- An authenticated Atlassian MCP connection.
- An active local repository.

### 5.2 Optional inputs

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

### 5.4 Authority precedence

Product authority is concern-specific:

1. The linked PRD is authoritative for business goal, impact, metrics, product boundaries, and shared terminology.
2. The selected FSD is authoritative for the implementation unit's functional scope, flows, validations, integration behavior, and field rules.
3. Child user stories are authoritative for story-level behavior and acceptance criteria within the selected FSD.
4. Explicitly approved product decisions recorded in Confluence supplement those sources.
5. User-approved local decisions in `inputs/approved-decisions.md` are labelled as local decisions.
6. Director inference is labelled as inference and never treated as approved.

A conflict between PRD, FSD, and user-story sources is never resolved silently. It becomes a Product Owner question with all conflicting sources cited.

Technical conventions follow this order:

1. Applicable repository instruction files such as `AGENTS.md` and `CLAUDE.md`.
2. Existing repository architecture, code, schemas, tests, and operational configuration.
3. Repository documentation.
4. Generic technology guidance bundled with the skill.
5. A new recommendation, labelled as proposed.

## 6. Workflow Architecture

### 6.1 Stage 1: Preflight, routing, and source acquisition

- Verify Atlassian MCP availability and classify the supplied page as FSD or PRD.
- For FSD input, select it directly and retrieve its linked PRD.
- For PRD input, discover its FSDs and obtain user selection when several exist.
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

### 6.5 Stage 5: Planning synthesis

- Generate feature and story summaries from normalized requirements.
- Create the traceability matrix.
- Produce the risk-based QA plan and validation snippets.
- Design the technical architecture and contracts using repository-first conventions.
- For a candidate ready run, map requirements and tests into ordered implementation tasks for validation. Publish those task artifacts only if every readiness gate passes.

### 6.6 Stage 6: Consistency validation and publication

- Validate identifiers, references, coverage, task dependencies, API field completeness, security evaluation, and readiness rules.
- Recheck Confluence page versions before publication.
- If product sources changed during the run, refresh analysis before publishing.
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
    │   └── 11-readiness-report.md
    └── v002/
        └── ...
```

A `READY_FOR_EXECUTION` revision additionally contains:

```text
09-memory.md
10-execution-prompt.md
tasks/
├── index.md
├── TASK-001-<slug>.md
└── TASK-002-<slug>.md
agents/
├── main-agent-prompt.md
└── subagents/
    ├── TASK-001-prompt.md
    └── TASK-002-prompt.md
```

The `inputs` directory is human-managed. Generated revision directories are immutable. The workflow updates only its managed `index.md` and creates a new revision; it does not overwrite manual input or previous revisions.

## 8. Artifact Contracts

### 8.1 `00-source-manifest.md`

Records:

- Skill version.
- Selected FSD, linked PRD, and story page IDs, URLs, versions, timestamps, and hashes.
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

Defines the Claude Code reading order, execution rules, scope boundaries, escalation rules, verification expectations, and completion-report format.

### 8.12 `tasks/`

Contains the implementation dependency graph and atomic task contracts defined in Section 13.

### 8.13 `agents/`

Contains the main-agent prompt and only those bounded sub-agent prompts justified by the task graph.

### 8.14 `11-readiness-report.md`

Records the readiness decision, open blockers, coverage results, consistency checks, source stability, and whether an execution package was generated.

## 9. Traceability Model

Use stable identifiers:

- `US-###` for user stories.
- `FSD-###` for the selected functional specification.
- `REQ-###` for requirements.
- `AC-###` for acceptance criteria.
- `TEST-###` for QA scenarios.
- `DEC-###` for technical decisions.
- `TASK-###` for implementation tasks.

Relationships are explicit:

- The selected FSD links to its PRD context and child user stories.
- A user story links to its selected FSD, requirements, and acceptance criteria.
- A requirement links to an authoritative source.
- A test links to requirements and acceptance criteria.
- A technical decision links to the requirements and code evidence that motivate it.
- A task links to requirements, decisions, tests, dependencies, and verification steps.

On the first revision, IDs are assigned in source order within each entity type. The selected FSD is `FSD-001` within its dossier. On later revisions, the workflow first matches entities by Atlassian page ID plus their explicit source anchor, such as an FSD page, story ID, heading, acceptance-criterion list item, or stable Jira key. If an anchor changed, it uses the previous normalized meaning and surrounding source context to propose a match. Ambiguous matches are recorded for human review rather than silently reusing an ID.

Confirmed unchanged identifiers remain stable across revisions. Removed identifiers are retired and never reassigned. Source citations use Confluence page references. Code evidence uses paths and symbols plus the inspected commit SHA; line numbers may be included as supplemental context but are not the stable identifier.

## 10. Technical Plan Contract

The technical plan contains the following sections. A non-applicable section must explain why it does not apply.

### 10.1 Current-state evidence

- Components and responsibilities.
- Existing request, event, persistence, and integration flows.
- Relevant repository paths, symbols, schemas, and conventions.
- Constraints and feature-relevant technical debt.

### 10.2 Proposed architecture

- The smallest change consistent with repository patterns.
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

- Objective and linked requirements, decisions, and tests.
- Dependencies and parallelization status.
- In-scope and out-of-scope work.
- Expected affected modules and file-ownership boundary.
- Implementation guidance grounded in repository evidence.
- Required tests and verification commands.
- Acceptance criteria, rollback considerations, and completion evidence.
- Conditions requiring escalation to the engineer.

`tasks/index.md` contains the dependency graph, recommended order, critical path, and concurrency-safe groups. Tasks with overlapping file ownership are not marked safe to run concurrently.

### 13.2 Main-agent prompt

The main Claude Code prompt requires the executor to:

1. Read the dossier in a defined order.
2. Revalidate repository evidence against the current commit.
3. Preserve unrelated local changes.
4. Execute one approved task boundary at a time.
5. Follow repository conventions and verification tooling.
6. Stop and escalate when implementation evidence contradicts the plan.
7. Report changed files, tests, command results, deviations, risks, and remaining work.

### 13.3 Sub-agent prompts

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

Each revision records the skill version, selected FSD fingerprint, linked PRD fingerprint, in-scope story fingerprints, repository state, previous revision, timestamp, and readiness status.

On rerun, the skill compares normalized requirements and classifies changes as:

- Added.
- Modified.
- Removed.
- Moved between stories.
- Clarification without semantic change.
- Source-only metadata change.

It then traverses the traceability relationships to identify affected acceptance criteria, tests, contracts, decisions, and tasks. A linked PRD change invalidates only the selected FSD items that depend on the changed product context; sibling FSD dossiers are independent. The new revision explains what became stale and why. `index.md` identifies the latest revision and summarizes the delta from the previous revision.

Revision statuses are:

- `BLOCKED`: source access or critical product issues prevent reliable planning.
- `PROVISIONAL`: analysis is useful, but major questions or repository-evidence gaps remain.
- `READY_FOR_EXECUTION`: all product, traceability, technical, QA, and handoff gates pass.

Only a `READY_FOR_EXECUTION` revision contains memory, tasks, and agent execution prompts.

## 16. Readiness Rules

A revision is ready only when:

- Every requirement has an authoritative source.
- One FSD is selected as the implementation unit and its linked PRD is identified.
- Every user story has an explicit goal and acceptance coverage.
- No contradiction or material ambiguity is hidden as an assumption.
- Requirement-to-test coverage is complete.
- Requirement-to-task coverage is complete.
- API, event, and data fields are explained at implementation depth.
- Security, failure, and operational categories are evaluated.
- Task dependencies are valid and acyclic.
- Verification commands are concrete and repository-appropriate.
- Source page versions remained stable through publication.
- The execution prompt references only files present in the revision.
- The readiness validator reports no blocking error.

## 17. Error Handling and Safety

- Missing Atlassian MCP access stops the run with recovery instructions.
- A PRD with multiple FSDs pauses at routing until the user selects one.
- A PRD with no identifiable FSD cannot become execution-ready.
- An FSD without an identifiable linked PRD becomes provisional or blocked depending on whether the missing product context affects scope, metrics, or acceptance.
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
- Go and Python repository examples using PostgreSQL, Redis, and RabbitMQ.
- Inaccessible child pages and requirement-bearing attachments.
- Invalid traceability, missing files, cyclic tasks, incomplete fields, and a false-ready state.
- Prompt-injection text embedded in synthetic PRD and FSD content.

Mechanical validators check:

- Required artifacts by readiness status.
- Identifier syntax and uniqueness.
- Cross-references and source coverage.
- Requirement-to-test and requirement-to-task coverage.
- Task dependency validity and cycles.
- Execution-prompt file references.
- Absence of unresolved blockers in ready revisions.

An optional integration smoke test may use a dedicated non-production Confluence fixture through Atlassian MCP. Synthetic fixtures remain the repeatable test base and contain no company data.

## 20. Success Criteria

The design is successful when an engineer can invoke the skill in an arbitrary repository with a Confluence FSD or PRD link and receive or select one FSD-scoped dossier that:

- Accurately represents the selected FSD, its relevant PRD context, and every in-scope child story.
- Keeps sibling FSDs independently implementable by different engineers and timelines.
- Makes missing and conflicting product decisions visible before implementation.
- Grounds technical proposals in current repository evidence.
- Provides actionable, risk-based QA coverage and concrete validation examples.
- Gives Claude Code bounded, dependency-aware, verifiable implementation work.
- Prevents execution handoff when the plan is not ready.
- Produces a clear, source-aware revision when product requirements change.
- Remains usable across companies and repositories without company-specific assumptions.
