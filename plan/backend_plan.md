# Backend Implementation Plan — Orbit Team & Project Management App

> **Purpose:** Detailed implementation contract for building a maintainable, modular Flask backend with PostgreSQL.
>
> **Architecture:** A modular monolith organized into controllers, services, repositories, models, DTOs, security, and shared infrastructure. The application should be class-oriented where classes improve cohesion and testability, without forcing every function into a class.
>
> **Core rule:** Controllers handle HTTP. Services enforce business rules and transaction boundaries. Repositories own database queries. Models represent persisted entities. DTOs validate input and define output contracts. Security code centralizes identity, authentication, authorization, CSRF, and abuse protection.

---

## 1. Goals and architectural principles

Build a backend that supports a multi-workspace team and project management application, including:

- User registration/invitation acceptance, login, logout, and account recovery.
- Workspaces and workspace memberships.
- Roles and permission checks.
- Teams and team membership.
- Projects and project membership/ownership.
- Tasks, statuses, priorities, assignments, labels, dependencies, and milestones.
- Comments, activity history, and notifications.
- File metadata and secure attachment upload/download.
- Search, dashboards, and reporting.
- User preferences and workspace settings.

### 1.1 Non-negotiable architecture rules

1. **Use a modular monolith first.** Do not split this product into microservices prematurely.
2. **Controllers stay thin.** They parse/validate HTTP input, call a service, and serialize a response.
3. **Services own business logic.** Put permission-sensitive workflows, multi-step operations, and transactions in services.
4. **Repositories own persistence queries.** Do not scatter SQLAlchemy queries across controllers and services.
5. **Models describe persistence.** Avoid putting HTTP behavior or large workflow methods on ORM models.
6. **DTOs define boundaries.** Validate incoming payloads and shape outgoing data explicitly.
7. **Security is centralized.** Do not hand-roll authentication or duplicate role checks in routes.
8. **Transactions are deliberate.** A service operation that changes multiple records must have a clear atomicity boundary.
9. **Workspace isolation is mandatory.** Every workspace-scoped operation must prove membership and scope queries to that workspace.
10. **Test permissions and failure cases.** A successful happy path is not enough.
11. **Avoid premature abstraction.** Build reusable components around repeated domain behavior, not hypothetical future needs.
12. **No hidden side effects.** Make service methods and transaction behavior explicit.

### 1.2 Design principles

- Composition over inheritance.
- Dependency injection through application extensions/factories where useful.
- Explicit interfaces and typed return values.
- Small cohesive services and repositories.
- Predictable error types.
- Database constraints as a second line of defense.
- UTC timestamps and explicit timezone handling.
- Stable API contracts and versioning strategy.
- Observable operations with structured logs and request IDs.

---

## 2. Technology stack

| Concern | Recommended technology | Responsibility |
|---|---|---|
| Web framework | Flask | HTTP application and routing |
| Database | PostgreSQL | Persistent relational data |
| ORM | SQLAlchemy 2.x | Models, sessions, queries |
| Migrations | Flask-Migrate / Alembic | Schema evolution |
| Validation/DTOs | Pydantic v2 | Request validation and response schemas |
| Password hashing | Argon2id via `argon2-cffi` | Password storage |
| Authentication | Secure server-side session cookies, or carefully designed token auth | Identity/session lifecycle |
| CSRF | Flask-WTF CSRF or equivalent synchronizer/double-submit strategy | CSRF protection |
| Rate limiting | Flask-Limiter with shared storage in production | Abuse protection |
| Serialization | Pydantic DTOs | Explicit API responses |
| Background jobs | Celery or RQ, with Redis if required | Email, notifications, file processing |
| Testing | pytest | Unit, integration, and API tests |
| API docs | OpenAPI generated from schemas/routes or maintained contract | Frontend integration |
| Static analysis | Ruff, mypy/pyright where practical | Code quality |
| Logging | Python logging with JSON formatter in production | Operational visibility |

Choose exact compatible versions and pin them in the dependency lockfile. Do not introduce Redis or a job queue until background work requires it; design interfaces so it can be added cleanly.

### 2.1 SQLAlchemy approach

Use SQLAlchemy 2.x typed declarative mappings and explicit sessions. Prefer explicit `select()` statements over legacy query APIs. Keep ORM sessions request-scoped and ensure background jobs create their own application context and session.

### 2.2 Authentication decision

For a first-party Vue frontend served from a trusted same-site origin, prefer secure, HttpOnly, SameSite cookies with server-side sessions or a well-designed signed session approach. Protect state-changing requests against CSRF. If the deployment requires cross-origin clients or third-party API access, document the token strategy and threat model before implementation.

Do not store long-lived access tokens in browser local storage.

---

## 3. Target folder structure

Start with the following structure. Add files as features are implemented; do not create empty abstractions.

```text
backend/
├── app.py
├── wsgi.py
├── pyproject.toml
├── requirements.lock
├── .env.example
├── README.md
│   ├── __init__.py
│   ├── config.py
│   ├── extensions.py
│   ├── errors.py
│   ├── logging_config.py
│   ├── constants.py
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── auth_controller.py
│   │   ├── workspace_controller.py
│   │   ├── member_controller.py
│   │   ├── team_controller.py
│   │   ├── project_controller.py
│   │   ├── task_controller.py
│   │   ├── comment_controller.py
│   │   ├── notification_controller.py
│   │   ├── search_controller.py
│   │   ├── file_controller.py
│   │   └── health_controller.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── workspace_service.py
│   │   ├── membership_service.py
│   │   ├── invitation_service.py
│   │   ├── team_service.py
│   │   ├── project_service.py
│   │   ├── task_service.py
│   │   ├── task_workflow_service.py
│   │   ├── comment_service.py
│   │   ├── notification_service.py
│   │   ├── search_service.py
│   │   ├── file_service.py
│   │   └── activity_service.py
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── base_repository.py
│   │   ├── user_repository.py
│   │   ├── workspace_repository.py
│   │   ├── membership_repository.py
│   │   ├── invitation_repository.py
│   │   ├── team_repository.py
│   │   ├── project_repository.py
│   │   ├── task_repository.py
│   │   ├── comment_repository.py
│   │   ├── notification_repository.py
│   │   └── file_repository.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── workspace.py
│   │   ├── membership.py
│   │   ├── invitation.py
│   │   ├── team.py
│   │   ├── project.py
│   │   ├── milestone.py
│   │   ├── task.py
│   │   ├── task_dependency.py
│   │   ├── label.py
│   │   ├── comment.py
│   │   ├── activity.py
│   │   ├── notification.py
│   │   ├── attachment.py
│   │   ├── session.py
│   │   └── outbox_event.py
│   ├── dto/
│   │   ├── __init__.py
│   │   ├── common.py
│   │   ├── auth_dto.py
│   │   ├── workspace_dto.py
│   │   ├── member_dto.py
│   │   ├── team_dto.py
│   │   ├── project_dto.py
│   │   ├── task_dto.py
│   │   ├── comment_dto.py
│   │   ├── notification_dto.py
│   │   ├── search_dto.py
│   │   └── file_dto.py
│   ├── security/
│   │   ├── __init__.py
│   │   ├── password_manager.py
│   │   ├── session_manager.py
│   │   ├── authentication.py
│   │   ├── authorization.py
│   │   ├── permissions.py
│   │   ├── csrf.py
│   │   ├── rate_limits.py
│   │   └── validators.py
│   ├── policies/
│   │   ├── __init__.py
│   │   ├── workspace_policy.py
│   │   ├── project_policy.py
│   │   └── task_policy.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── unit_of_work.py
│   │   └── query_helpers.py
│   ├── jobs/
│   │   ├── __init__.py
│   │   ├── email_jobs.py
│   │   ├── notification_jobs.py
│   │   └── outbox_jobs.py
│   ├── integrations/
│   │   ├── __init__.py
│   │   ├── email_provider.py
│   │   └── object_storage.py
│   └── utils/
│       ├── __init__.py
│       ├── clock.py
│       ├── ids.py
│       └── pagination.py
├── migrations/
├── tests/
│   ├── conftest.py
│   ├── unit/
│   ├── integration/
│   ├── api/
│   ├── security/
│   └── factories/
└── scripts/
    ├── create_admin.py
    └── seed_dev_data.py
```

### 3.1 Module boundaries

- `controllers`: Flask blueprints, request parsing, DTO validation, HTTP status codes.
- `services`: use cases, business rules, permission checks, transactions, orchestration.
- `repositories`: persistence operations and query composition.
- `models`: SQLAlchemy mappings and database constraints.
- `dto`: Pydantic input/output schemas.
- `security`: authentication mechanisms and security primitives.
- `policies`: reusable authorization decisions for domain objects.
- `database`: transaction/session abstractions.
- `jobs`: background execution entry points.
- `integrations`: email/object storage providers behind interfaces.
- `utils`: small general-purpose helpers only.

Avoid circular imports. Domain services should not import controllers. Repositories should not import services or DTOs. Models should not import Flask request/current-user globals.

---

## 4. Application factory and composition root

`app.py` should create the Flask application and connect the parts. Keep the application factory in `orbit/__init__.py` or a dedicated factory module; keep the top-level `app.py` minimal.

### 4.1 Responsibilities

The application factory must:

1. Load and validate configuration.
2. Create the Flask application.
3. Initialize SQLAlchemy, migrations, rate limiter, CSRF, and other extensions.
4. Register JSON/error handlers.
5. Register blueprints.
6. Configure CORS only for explicitly allowed origins if required.
7. Configure request IDs and structured logging.
8. Register health/readiness endpoints.
9. Avoid connecting to external services unnecessarily during import.
10. Return the configured application.

Example:

```python
# app.py
from orbit import create_app

app = create_app()

if __name__ == "__main__":
    app.run()
```

```python
# orbit/__init__.py
from flask import Flask
from orbit.config import get_config
from orbit.extensions import db, migrate, limiter, csrf

def create_app(config_object=None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object or get_config())

    db.init_app(app)
    migrate.init_app(app, db)
    limiter.init_app(app)
    csrf.init_app(app)

    from orbit.controllers import register_blueprints
    register_blueprints(app)

    from orbit.errors import register_error_handlers
    register_error_handlers(app)

    return app
```

The example is illustrative. Adapt initialization to actual dependencies and test configuration.

### 4.2 Dependency composition

Avoid constructing complex dependencies inside every controller. Prefer a small composition layer that creates repositories and services with explicit dependencies. For a modest app, constructors can receive a SQLAlchemy session and repository instances. Avoid a large custom dependency injection framework.

---

## 5. Configuration and environment management

`orbit/config.py` should define environment-specific configuration classes or typed settings.

Required configuration groups:

- Flask secret key.
- Database URL and pool settings.
- Session cookie security settings.
- CSRF configuration.
- CORS allowed origins.
- Rate-limit storage and defaults.
- Password hashing parameters.
- Email provider credentials.
- Object storage settings.
- Upload size and allowed file types.
- Logging level and format.
- Application environment.
- Frontend origin/base URL.
- Invitation and password-reset token expiry.
- Background job broker/result backend if used.

### 5.1 Environments

Provide:
- `DevelopmentConfig`
- `TestingConfig`
- `ProductionConfig`

Rules:
- Never commit `.env`.
- Include safe placeholders in `.env.example`.
- Fail fast in production if required secrets are absent.
- Do not use development secrets in production.
- Production cookies must use Secure and HttpOnly; SameSite should reflect the deployment topology.
- Use separate database credentials for application and migration tasks where appropriate.

---

## 6. Extensions and database session lifecycle

`orbit/extensions.py` should contain shared extension instances only:

- `db = SQLAlchemy(...)`
- `migrate = Migrate()`
- `csrf = CSRFProtect()`
- `limiter = Limiter(...)`

Initialize extensions in the app factory.

### 6.1 Session rules

- Use one scoped SQLAlchemy session per request.
- Do not keep ORM sessions in global variables.
- Do not pass Flask request objects into repositories.
- Repositories receive a session or unit-of-work dependency.
- Close/clean up sessions reliably after requests.
- Background jobs create their own app context/session.
- Do not commit from arbitrary repository methods.
- Define where commits and rollbacks occur.

### 6.2 Transaction ownership

Preferred rule: the service/use-case boundary owns the transaction. Repositories add, query, update, and delete records but do not independently commit. A service performs the operation and commits once after all related writes succeed.

For request-scoped transaction management, use a Unit of Work abstraction or a well-defined service transaction decorator/context manager. Avoid nested commits and unclear implicit commits.

---

## 7. Database and model design

Use SQLAlchemy 2.x typed mappings. PostgreSQL is the source of truth for constraints and relational integrity.

### 7.1 Model conventions

Every persisted entity should have:
- Primary key (UUID recommended for externally exposed IDs).
- `created_at` and `updated_at` where meaningful.
- UTC timestamps.
- Explicit foreign keys.
- Named constraints and indexes.
- Explicit relationship loading strategy.
- A documented deletion strategy.

Use `ondelete` behavior intentionally. Prefer soft deletion only where product requirements require recovery/auditability. Avoid cascading deletion of a workspace's entire history without a deliberate product policy.

### 7.2 Core entities

The exact schema must be reconciled with the product plan and actual workflows. Likely entities:

**Identity**
- `User`: email, normalized email, password hash, display name, avatar reference, active state, email verification timestamp.
- `UserSession`: session identifier/hash, user, created/expiry/revocation metadata, device metadata if required.
- `PasswordResetToken`: hashed token, user, expiry, used timestamp.
- `EmailVerificationToken`: hashed token, user, expiry, used timestamp.

**Workspace**
- `Workspace`: name, slug, owner/creator, settings, archived/deleted metadata.
- `WorkspaceMembership`: workspace, user, role, status, joined timestamp.
- `WorkspaceInvitation`: workspace, normalized email, role, token hash, inviter, expiry, accepted/revoked timestamp.

**Teams**
- `Team`: workspace, name, description, lead, archived metadata.
- `TeamMembership`: team, user, role or membership metadata.

**Projects**
- `Project`: workspace, team (optional), name, description, status, owner, start/target dates, archived metadata.
- `ProjectMembership` if project-level membership is needed.
- `Milestone`: project, name, description, due date, status.

**Tasks**
- `Task`: workspace, project, title, description, status, priority, creator, assignee, due/start dates, position/order, completion timestamp, version.
- `TaskDependency`: predecessor, successor, dependency type.
- `TaskLabel`: workspace, name, color.
- `TaskLabelAssignment`: task, label.
- `TaskWatcher` if users can follow tasks.

**Collaboration**
- `Comment`: task, author, body, edited/deleted metadata.
- `ActivityEvent`: workspace, actor, entity type/id, event type, safe structured metadata, timestamp.
- `Notification`: recipient, workspace, type, payload, read timestamp, target reference.
- `Attachment`: workspace, uploader, entity reference, object key, original filename, MIME type, size, checksum, scan status.

**Infrastructure**
- `OutboxEvent`: event type, payload, created/processed timestamps, attempts, failure metadata.
- Optional `AuditLog`: security-sensitive administrative changes with actor and before/after metadata under a defined retention policy.

### 7.3 Important database constraints

At minimum:
- Unique normalized user email.
- Unique workspace slug, subject to product policy.
- Unique `(workspace_id, user_id)` membership.
- Unique active invitation policy per workspace/email, or explicit handling for multiple invitation generations.
- Unique `(team_id, user_id)` team membership.
- Unique label name within workspace if required.
- No task dependency from a task to itself.
- Prevent duplicate task dependency pairs.
- Check task date constraints if required.
- Foreign keys ensure task/project/workspace consistency where feasible.
- Index common filters and foreign keys.
- Use optimistic concurrency/version columns for important editable records.

Cross-workspace consistency sometimes needs composite foreign keys or service-level validation. Do not assume a valid UUID means a resource belongs to the correct workspace.

### 7.4 Indexing strategy

Index based on real query patterns:
- Membership lookup by `(workspace_id, user_id)`.
- Workspace projects by `(workspace_id, status, updated_at)`.
- Tasks by `(workspace_id, assignee_id, status, due_date)`.
- Tasks by `(project_id, status, position)`.
- Notifications by `(recipient_id, read_at, created_at)`.
- Activity by `(workspace_id, created_at)`.
- Invitations by `(workspace_id, normalized_email, expires_at)`.
- Comments by `(task_id, created_at)`.
- Search fields using PostgreSQL full-text search/trigram only when needed.

Use `EXPLAIN ANALYZE` on slow queries before adding speculative indexes.

---

## 8. Repository layer

Repositories encapsulate SQLAlchemy persistence queries. They do not decide whether a user is allowed to perform a business action; services/policies do that.

### 8.1 Repository responsibilities

- Query by ID and scoped identifiers.
- List/filter/sort/paginate.
- Add/update/delete ORM entities.
- Implement locking/version-aware reads where required.
- Return ORM entities or clearly defined persistence results.
- Avoid serializing HTTP responses.
- Avoid committing unless the architecture explicitly chooses repository-owned transactions (not recommended here).

### 8.2 Repository class pattern

Example:

```python
from sqlalchemy import select
from sqlalchemy.orm import Session

class TaskRepository:
    def __init__(self, session: Session):
        self.session = session

    def get_in_workspace(self, workspace_id, task_id):
        statement = select(Task).where(
            Task.workspace_id == workspace_id,
            Task.id == task_id,
        )
        return self.session.scalar(statement)

    def add(self, task: Task) -> Task:
        self.session.add(task)
        return task
```

Use actual types and UUID types in implementation. This example omits pagination and error handling for clarity.

### 8.3 Query scoping

Prefer repository methods that require workspace context for workspace-owned entities:

- `get_project_in_workspace(workspace_id, project_id)`
- `list_tasks_in_project(workspace_id, project_id, filters)`
- `get_member(workspace_id, user_id)`

Avoid generic unscoped methods like `get_by_id(id)` for tenant-owned data unless they are internal and followed by an explicit scope check.

### 8.4 Pagination

Use a consistent pagination contract. Offset pagination is acceptable initially; cursor pagination may be preferable for large activity/notification feeds. Validate page size and cap maximum page size.

---

## 9. Service layer and use cases

Services contain business logic and orchestrate repositories, policies, and external integrations.

### 9.1 Service responsibilities

- Validate business invariants not covered by DTOs.
- Check domain permissions via policy/security services.
- Coordinate multiple repositories.
- Own transaction boundaries.
- Create activity and outbox records.
- Trigger background work through an outbox/job abstraction.
- Return domain results, not Flask `Response` objects.
- Raise known domain exceptions for expected failures.

### 9.2 Service class pattern

```python
class TaskService:
    def __init__(
        self,
        tasks: TaskRepository,
        projects: ProjectRepository,
        policy: TaskPolicy,
        unit_of_work,
    ):
        self.tasks = tasks
        self.projects = projects
        self.policy = policy
        self.unit_of_work = unit_of_work

    def create_task(self, actor, workspace_id, data):
        # 1. Verify workspace/project scope.
        # 2. Check actor permission.
        # 3. Validate business rules.
        # 4. Create task and activity/outbox records.
        # 5. Commit atomically.
        # 6. Return the created domain result.
        ...
```

Keep service methods named after use cases: `create_task`, `assign_task`, `move_task`, `invite_member`, `archive_project`, not generic `process()` methods.

### 9.3 Avoid service bloat

If a service becomes too large, split by cohesive use cases:
- `TaskService`: create/edit/delete and core task operations.
- `TaskWorkflowService`: status transitions, assignment, dependency checks, claim/complete workflows.
- `TaskQueryService`: complex dashboard/search/list read models if needed.

Do not create a service class for every single database table by default.

---

## 10. DTOs and validation

Use Pydantic models for input and output contracts. DTOs are not SQLAlchemy models.

### 10.1 DTO categories

For each feature, define:
- Create request DTO.
- Update request DTO.
- Query/filter DTO where useful.
- Response DTO.
- Paginated response DTO.

Example:

```python
from pydantic import BaseModel, ConfigDict, Field

class TaskCreateDTO(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=20_000)
    priority: str = "normal"
    assignee_id: str | None = None

class TaskResponseDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: str | None
    status: str
    priority: str
```

Use enums/literals for controlled values. Add UUID and date parsing. Avoid accepting fields clients should not control, such as creator ID, workspace ownership, timestamps, or internal flags.

### 10.2 Partial updates

Use explicit PATCH semantics:
- Distinguish omitted fields from explicit `null`.
- Reject unknown fields where practical.
- Validate cross-field rules.
- Do not let an empty patch accidentally perform a write.
- Do not allow role escalation by mass assignment.

### 10.3 Response DTOs

Never return raw ORM objects. Explicitly shape response DTOs and avoid exposing:
- Password hashes.
- Session identifiers.
- Reset/invitation token hashes.
- Internal storage keys.
- Private audit metadata.
- Secrets or internal exception details.

---

## 11. Controller layer and API design

Controllers are Flask blueprints grouped by resource/feature.

### 11.1 Controller responsibilities

A controller should:
1. Read path/query/body data.
2. Validate through DTOs.
3. Obtain authenticated actor from the authentication layer.
4. Call one service use case.
5. Convert the result to a response DTO.
6. Return the correct HTTP status and headers.

A controller should not:
- Query SQLAlchemy directly.
- Contain business rules.
- Commit transactions.
- Build complex permission logic.
- Send email directly.
- Perform file storage operations directly.

### 11.2 API prefix and response conventions

Use a consistent prefix such as `/api/v1`.

Success responses should have predictable shapes. Choose one contract and document it. Example:

```json
{
  "data": {
    "id": "..."
  }
}
```

Paginated response example:

```json
{
  "data": [],
  "meta": {
    "page": 1,
    "page_size": 25,
    "total": 0,
    "has_more": false
  }
}
```

Error response example:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "The submitted data is invalid.",
    "details": {
      "title": ["This field is required."]
    },
    "request_id": "..."
  }
}
```

Keep the envelope consistent and align it with the Vue frontend API client.

### 11.3 Suggested API endpoints

All workspace resources must be scoped and authorized. Exact routes should be finalized against the frontend plan.

**Authentication**
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/logout`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/forgot-password`
- `POST /api/v1/auth/reset-password`
- `POST /api/v1/auth/verify-email`
- `POST /api/v1/auth/resend-verification`

**Workspaces**
- `GET /api/v1/workspaces`
- `POST /api/v1/workspaces`
- `GET /api/v1/workspaces/{workspace_id}`
- `PATCH /api/v1/workspaces/{workspace_id}`
- `POST /api/v1/workspaces/{workspace_id}/switch` (only if session context requires it)

**Members and invitations**
- `GET /api/v1/workspaces/{workspace_id}/members`
- `PATCH /api/v1/workspaces/{workspace_id}/members/{user_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/members/{user_id}`
- `POST /api/v1/workspaces/{workspace_id}/invitations`
- `GET /api/v1/workspaces/{workspace_id}/invitations`
- `POST /api/v1/invitations/accept`
- `POST /api/v1/workspaces/{workspace_id}/invitations/{invitation_id}/resend`
- `DELETE /api/v1/workspaces/{workspace_id}/invitations/{invitation_id}`

**Teams**
- `GET /api/v1/workspaces/{workspace_id}/teams`
- `POST /api/v1/workspaces/{workspace_id}/teams`
- `GET /api/v1/workspaces/{workspace_id}/teams/{team_id}`
- `PATCH /api/v1/workspaces/{workspace_id}/teams/{team_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/teams/{team_id}`
- `POST /api/v1/workspaces/{workspace_id}/teams/{team_id}/members`
- `DELETE /api/v1/workspaces/{workspace_id}/teams/{team_id}/members/{user_id}`

**Projects**
- `GET /api/v1/workspaces/{workspace_id}/projects`
- `POST /api/v1/workspaces/{workspace_id}/projects`
- `GET /api/v1/workspaces/{workspace_id}/projects/{project_id}`
- `PATCH /api/v1/workspaces/{workspace_id}/projects/{project_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/projects/{project_id}`
- `POST /api/v1/workspaces/{workspace_id}/projects/{project_id}/archive`

**Tasks**
- `GET /api/v1/workspaces/{workspace_id}/tasks`
- `POST /api/v1/workspaces/{workspace_id}/tasks`
- `GET /api/v1/workspaces/{workspace_id}/tasks/{task_id}`
- `PATCH /api/v1/workspaces/{workspace_id}/tasks/{task_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/tasks/{task_id}`
- `POST /api/v1/workspaces/{workspace_id}/tasks/{task_id}/assign`
- `POST /api/v1/workspaces/{workspace_id}/tasks/{task_id}/transition`
- `POST /api/v1/workspaces/{workspace_id}/tasks/{task_id}/dependencies`
- `DELETE /api/v1/workspaces/{workspace_id}/tasks/{task_id}/dependencies/{dependency_id}`

**Comments and activity**
- `GET /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments`
- `POST /api/v1/workspaces/{workspace_id}/tasks/{task_id}/comments`
- `PATCH /api/v1/workspaces/{workspace_id}/comments/{comment_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/comments/{comment_id}`
- `GET /api/v1/workspaces/{workspace_id}/activity`

**Notifications**
- `GET /api/v1/notifications`
- `PATCH /api/v1/notifications/{notification_id}`
- `POST /api/v1/notifications/mark-all-read`

**Search and overview**
- `GET /api/v1/workspaces/{workspace_id}/search?q=...`
- `GET /api/v1/workspaces/{workspace_id}/overview`

**Files**
- `POST /api/v1/workspaces/{workspace_id}/files`
- `GET /api/v1/workspaces/{workspace_id}/files/{file_id}`
- `DELETE /api/v1/workspaces/{workspace_id}/files/{file_id}`

**Health**
- `GET /health/live`
- `GET /health/ready`

### 11.4 HTTP status codes

Use conventional status codes:
- `200` successful read/update.
- `201` created.
- `202` accepted for asynchronous work.
- `204` successful deletion with no response body.
- `400` malformed request.
- `401` unauthenticated.
- `403` authenticated but forbidden.
- `404` resource absent or intentionally concealed according to policy.
- `409` conflict or stale version.
- `422` validation/business-rule failure if this convention is selected.
- `429` rate limit.
- `500` unexpected server failure.

Document whether inaccessible resources return 403 or 404 to avoid leaking cross-workspace existence.

---

## 12. Security architecture

Security is a first-class backend module. Implement and test it before exposing workspace data.

### 12.1 Password manager

`PasswordManager` responsibilities:
- Hash passwords using Argon2id.
- Verify password hashes.
- Rehash on login if parameters have changed.
- Enforce password policy based on product/security requirements.
- Never log passwords.
- Never return hashes through DTOs.

Do not write a custom password hashing algorithm.

### 12.2 Session manager

`SessionManager` responsibilities:
- Create sessions after successful authentication.
- Rotate session identifiers on login and privilege changes.
- Enforce expiration.
- Revoke on logout.
- Support revoke-all-sessions on password change or account compromise.
- Store only hashed session identifiers if server-side session tokens are used.
- Set secure cookie attributes.

### 12.3 Authentication

Provide a reusable `login_required`/authentication decorator or Flask integration that:
- Validates the session.
- Loads the active user.
- Rejects disabled/deleted accounts.
- Places a typed principal in request context.
- Does not let controllers trust a user ID supplied by the request body.

### 12.4 Authorization and policies

Implement permission checks through reusable policy classes/functions.

Potential workspace roles:
- `owner`
- `admin`
- `member`
- `guest` (only if product needs it)

Potential permissions:
- View workspace.
- Manage workspace settings.
- Invite members.
- Change member roles.
- Remove members.
- Create/manage teams.
- Create/manage projects.
- Create tasks.
- Edit any task.
- Edit assigned tasks.
- Delete/archive projects.
- Manage files.

Policies should accept an actor and the relevant resource/context, then return an allow/deny decision or raise a known authorization exception.

Do not rely only on frontend-hidden buttons. Every service operation must enforce authorization.

### 12.5 Tenant isolation

This is critical for a multi-workspace application.

For every workspace-scoped request:
1. Authenticate the user.
2. Resolve the requested workspace.
3. Verify active membership and workspace status.
4. Scope repository queries to that workspace.
5. Verify related records belong to the same workspace.
6. Apply resource-level permissions.
7. Return only workspace-authorized DTO fields.

Never fetch a task by ID alone and assume it belongs to the URL workspace. Test attempts to read/update/delete resources belonging to another workspace.

### 12.6 CSRF, CORS, and cookies

- Protect cookie-authenticated state-changing requests with CSRF tokens.
- Use exact allowed CORS origins; never combine credentials with wildcard origin.
- Set Secure, HttpOnly, and appropriate SameSite cookie attributes.
- Validate `Origin`/`Referer` where appropriate as defense in depth.
- Do not disable CSRF globally to make frontend integration easier.
- Document local development origins and proxy behavior.

### 12.7 Rate limiting

Apply rate limits to:
- Login.
- Password reset request.
- Email verification resend.
- Invitation creation/resend.
- Sensitive search endpoints if needed.
- Upload initiation.
- Any expensive report/export endpoint.

Use shared Redis-backed storage in multi-process production deployments. Configure limits by route and identity/IP with privacy and proxy-awareness considered.

### 12.8 Input and output security

- Validate every payload and query parameter.
- Enforce request body and upload size limits.
- Avoid SQL injection by using parameterized SQLAlchemy statements.
- Avoid unsafe dynamic SQL/order-by construction.
- Avoid server-side request forgery in URL-fetch features (prefer not to support arbitrary URL fetching).
- Render user-generated text safely on the frontend; do not return trusted HTML.
- Do not expose secrets, hashes, internal file paths, or exception traces.

---

## 13. Domain workflows and transaction rules

The following operations need explicit service methods and atomic transaction boundaries.

### 13.1 User registration and workspace creation

Possible workflow:
1. Validate user input.
2. Normalize email.
3. Check uniqueness.
4. Hash password.
5. Create user.
6. Create initial workspace if onboarding requires it.
7. Create owner membership.
8. Create email verification/outbox event.
9. Commit atomically.
10. Send email asynchronously after commit through outbox processing.

Decide whether user creation and workspace creation are one operation or separate onboarding steps. Document the decision.

### 13.2 Invitation workflow

Create invitation:
1. Verify inviter permission.
2. Normalize email.
3. Check whether the user is already a member.
4. Apply duplicate invitation policy.
5. Generate cryptographically secure random token.
6. Store only a token hash.
7. Set expiry and role.
8. Create outbox event for email.
9. Commit.

Accept invitation:
1. Validate token and expiry.
2. Ensure authenticated user's email matches invitation email, or verify email first.
3. Lock or conditionally update invitation to prevent double acceptance.
4. Create membership.
5. Mark invitation accepted.
6. Create activity event.
7. Commit atomically.

### 13.3 Project creation

1. Resolve workspace membership.
2. Check permission.
3. Validate team/owner belong to workspace.
4. Validate date rules.
5. Create project.
6. Create activity event.
7. Commit.

### 13.4 Task creation and update

1. Resolve workspace and project.
2. Check permission.
3. Validate assignee is eligible and belongs to workspace.
4. Validate status/priority values.
5. Validate due/start date rules.
6. Create/update task.
7. Record activity event.
8. Create notifications/outbox events if applicable.
9. Commit atomically.

### 13.5 Task status transition

Do not allow arbitrary status changes if the product has a workflow.

Create a `TaskWorkflowService` that:
- Defines valid states and transitions.
- Checks whether the actor can transition the task.
- Validates completion requirements.
- Sets/clears completion timestamp.
- Handles dependent tasks if workflow rules require it.
- Records activity and notification events.
- Commits all changes atomically.

### 13.6 Task assignment

- Verify task and assignee share workspace scope.
- Verify assignee is an active eligible member.
- Check actor permission.
- Update assignment.
- Record activity.
- Create notification through outbox.
- Commit.

### 13.7 Task dependency

- Prevent self-dependency.
- Prevent duplicate edges.
- Detect cycles if dependency semantics require an acyclic graph.
- Validate both tasks belong to the same workspace and permitted project scope.
- Use transaction-safe validation to avoid race conditions where necessary.

### 13.8 Task pool claim / concurrent assignment

If tasks can be claimed from an unassigned pool:
- Use a conditional atomic update or row-level lock.
- Require the task to still be unassigned and claimable.
- Use optimistic versioning or `SELECT ... FOR UPDATE`.
- Return `409 CONFLICT` if another user claimed it first.
- Record activity and notification as part of the same transaction.

Never implement claim as “read unassigned, then update” without concurrency protection.

### 13.9 Comments

- Verify access to task and workspace.
- Validate comment length.
- Store author from authenticated principal, not client payload.
- Record activity.
- Notify relevant recipients according to product rules.
- Support edit/delete policy and audit behavior.

### 13.10 Workspace deletion/archive

Define a deliberate lifecycle:
- Archive vs delete.
- Owner transfer requirements.
- Retention period.
- What happens to projects/tasks/files.
- Whether restoration is possible.
- Whether legal/audit retention applies.

Do not implement cascading destructive deletion until product policy is decided.

---

## 14. Activity, notifications, and transactional outbox

### 14.1 Activity events

Activity should be append-oriented and generated by service workflows, not by controllers or database hooks that lack actor context.

Event fields:
- Workspace.
- Actor.
- Entity type and ID.
- Event type.
- Safe metadata describing the change.
- Timestamp.

Do not store sensitive data in event metadata. Decide retention and visibility rules.

### 14.2 Notifications

Notification service determines recipients and creates notification records. It should not send email synchronously inside a user-facing HTTP request.

Support:
- In-app notification.
- Optional email notification.
- Read/unread state.
- Notification preferences.
- Idempotency for repeated event processing.

### 14.3 Transactional outbox

When a database transaction must trigger an external side effect:
1. Write domain records.
2. Write an outbox event in the same transaction.
3. Commit.
4. Background worker reads pending events.
5. Worker performs email/notification/provider action.
6. Worker marks success or schedules retry.

This avoids committing a task update while silently losing its notification because an email provider was unavailable.

### 14.4 Retry and idempotency

- Use bounded exponential backoff.
- Track attempts and last error safely.
- Make handlers idempotent.
- Move repeatedly failing events to a dead-letter state.
- Provide operational visibility and a replay procedure.

---

## 15. File upload and storage

Do not store arbitrary uploaded file bytes in PostgreSQL unless there is a specific reason.

Recommended approach:
- Store file content in private object storage.
- Store metadata and object key in PostgreSQL.
- Authorize every upload/download.
- Use signed, short-lived URLs only after authorization.
- Enforce maximum file size.
- Validate extension and MIME type; do not trust browser MIME headers.
- Generate server-side storage names.
- Scan files for malware where appropriate.
- Prevent path traversal.
- Track upload status and cleanup incomplete uploads.
- Restrict inline display of risky content.

Keep object storage behind an interface such as `ObjectStorage`. This makes local filesystem development and production S3-compatible storage interchangeable.

---

## 16. Search, dashboards, and reporting

### 16.1 Search

Start with PostgreSQL:
- Search projects, tasks, people, and teams within authorized workspace scope.
- Normalize search input.
- Escape wildcard semantics as needed.
- Use full-text search or trigram indexes when justified.
- Paginate results.
- Do not leak cross-workspace matches.

### 16.2 Overview/dashboard

Build a `DashboardService` or query service that returns a deliberate read model:
- Open tasks assigned to current user.
- Overdue tasks.
- Upcoming deadlines.
- Recent projects.
- Recent activity.
- Team/project summary counts.

Avoid N+1 queries. Prefer aggregate queries and eager loading chosen deliberately. Ensure all counts use the same permission/workspace scope as the underlying lists.

### 16.3 Reporting

Defer complex reporting until core workflows are stable. Add explicit query services and bounded date ranges. Avoid expensive unbounded queries on request threads.

---

## 17. Error handling

`orbit/errors.py` defines known application exceptions and maps them to HTTP responses.

### 17.1 Error taxonomy

Possible domain exceptions:
- `ValidationError`
- `AuthenticationRequired`
- `PermissionDenied`
- `ResourceNotFound`
- `ConflictError`
- `BusinessRuleViolation`
- `RateLimitExceeded`
- `ExternalServiceUnavailable`

Use distinct exception types for expected outcomes. Do not use broad `except Exception` inside services to hide bugs.

### 17.2 Global error handler

- Convert known exceptions to the documented error envelope.
- Include request ID.
- Log unexpected exceptions with stack trace server-side.
- Return generic `500` to clients.
- Do not expose SQL, stack traces, secrets, or provider responses.
- Ensure error handlers work for JSON API routes and any non-API routes separately.

### 17.3 Validation errors

Map Pydantic errors to stable field-level response details. Avoid exposing internal Python type names or raw validation implementation messages.

---

## 18. Logging, monitoring, and operational readiness

### 18.1 Structured logging

Log:
- Request ID.
- Method and route template.
- Response status.
- Duration.
- Authenticated user ID where policy allows.
- Workspace ID where appropriate.
- Background job ID and event type.
- External provider result category.

Never log passwords, session cookies, CSRF tokens, raw reset/invitation tokens, or sensitive file contents.

### 18.2 Health endpoints

- `/health/live`: process is running.
- `/health/ready`: application can reach critical dependencies such as the database.

Do not expose detailed dependency credentials or internal network information in public health responses.

### 18.3 Metrics

Track:
- Request count/latency/error rate.
- Database pool utilization and slow queries.
- Background job queue depth and failures.
- Email provider failures.
- Rate-limit events.
- Authentication failures.
- Outbox backlog.

Add tracing only when the deployment complexity warrants it.

---

## 19. Testing strategy

Use pytest with isolated test databases and factories. Tests must verify behavior through the correct layer boundaries.

### 19.1 Unit tests

Test without Flask where possible:
- Password manager.
- Permission policies.
- Task transition rules.
- Date/business invariants.
- DTO validation.
- Service orchestration with fake repositories.
- Outbox event handlers and idempotency.

### 19.2 Repository/integration tests

Use a real PostgreSQL test database where behavior depends on PostgreSQL constraints or locking.

Test:
- Repository scoping.
- Foreign keys and unique constraints.
- Pagination/filter queries.
- Transaction rollback.
- Optimistic concurrency.
- Row-level locking/atomic claim behavior.
- Migration upgrade/downgrade where practical.

SQLite is not a full substitute for PostgreSQL, especially for concurrency, JSONB, constraints, and query behavior.

### 19.3 API tests

Test:
- Request DTO validation.
- Response DTO shape.
- Correct status codes.
- Authentication required.
- Permission denied.
- Not-found behavior.
- Rate limits.
- CSRF protection.
- Pagination/filter/sort.
- Error envelope consistency.

### 19.4 Security and tenant-isolation matrix

For every workspace resource, test at least:

| Scenario | Expected result |
|---|---|
| Anonymous user requests resource | 401 |
| Authenticated non-member requests workspace data | 403 or concealed 404, per policy |
| Member accesses own workspace resource | Allowed if role permits |
| Member tries admin-only action | 403 |
| User changes workspace ID in URL to another tenant | No data leak |
| User supplies another user's ID as creator/actor | Ignored/rejected |
| User assigns task to non-member | Validation/permission failure |
| User reads attachment from another workspace | Denied |
| Revoked session is reused | 401 |
| Expired invitation is accepted | Conflict/validation failure |

### 19.5 Minimum end-to-end workflows

1. Create account or accept invitation.
2. Authenticate and retrieve current user.
3. Create workspace and owner membership.
4. Invite a user and accept invitation.
5. Create team and add member.
6. Create project.
7. Create task and assign it.
8. Transition task status.
9. Add comment.
10. Read notification and mark it read.
11. Search authorized workspace content.
12. Upload and retrieve authorized attachment.
13. Verify a second workspace cannot access any of the first workspace's data.
14. Logout and verify session revocation.

---

## 20. Migrations and database lifecycle

Use Alembic/Flask-Migrate.

Rules:
- Every schema change gets a migration.
- Review autogenerated migrations manually.
- Give constraints and indexes stable names.
- Test migrations against PostgreSQL.
- Do not edit an already-applied migration in shared environments.
- Prefer expand/migrate/contract for changes requiring zero/low downtime.
- Back up before risky production migrations.
- Do not mix large data backfills with a schema migration if they need separate operational control.
- Seed development data with scripts, not production migrations.

Document how to initialize a database, run migrations, seed development data, and roll back safely.

---

## 21. Deployment and environments

### 21.1 Development

- Flask development server.
- Local PostgreSQL.
- Optional local email sink.
- Local object storage adapter or filesystem.
- `.env` excluded from version control.
- Seed script with clearly fake data.

### 21.2 Production

- Production WSGI server (e.g. Gunicorn).
- PostgreSQL with backups and connection limits.
- TLS termination at trusted proxy/load balancer.
- Correct `ProxyFix` configuration only when behind a trusted proxy.
- Secure cookies.
- Shared rate-limit storage if multiple workers.
- Background worker and scheduler if jobs are enabled.
- Private object storage.
- Centralized logs and monitoring.
- Database migrations as a controlled release step.

### 21.3 Deployment checklist

- [ ] Production secrets configured.
- [ ] Database backup and restore tested.
- [ ] Migrations reviewed and applied.
- [ ] WSGI process configured.
- [ ] HTTPS and trusted proxy configured.
- [ ] Cookie/CSRF/CORS configuration verified.
- [ ] Rate limiting enabled.
- [ ] Upload limits and storage permissions verified.
- [ ] Health/readiness checks configured.
- [ ] Logs redact sensitive values.
- [ ] Background jobs and outbox monitoring configured if used.

---

## 22. Developer workflow and code quality

Use `pyproject.toml` to configure tooling.

Suggested commands (adapt to chosen toolchain):

```bash
# Install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Run app
flask --app app run --debug

# Run tests
pytest

# Lint/format
ruff check .
ruff format .

# Type check (if configured)
mypy orbit

# Create migration
flask --app app db migrate -m "describe change"

# Apply migrations
flask --app app db upgrade
```

Quality requirements:
- Ruff formatting/lint passes.
- Tests pass.
- Type checks pass for agreed scope.
- No secrets in repository.
- No unhandled SQLAlchemy session warnings.
- No circular imports.
- No controller-level database queries.
- No service-level HTTP response construction.

---

## 23. Implementation roadmap

Build the backend incrementally, keeping the application runnable at every milestone.

### Phase 0 — Domain and API contract

Tasks:
- Reconcile backend entities with product/frontend plan.
- Confirm workspace role model.
- Confirm task statuses and allowed transitions.
- Confirm invitation lifecycle.
- Confirm delete/archive/retention behavior.
- Confirm session/authentication strategy.
- Agree API response and error envelopes.
- Create initial ERD and endpoint inventory.

Acceptance:
- Domain decisions are documented.
- API contract is sufficiently clear for frontend integration.
- Security and tenancy assumptions are explicit.

### Phase 1 — Project foundation

Tasks:
- Create package and folder structure.
- Add Flask app factory.
- Add configuration classes.
- Add extensions.
- Add SQLAlchemy base and session lifecycle.
- Add error handling.
- Add health endpoints.
- Configure linting and pytest.

Acceptance:
- App starts in development and testing.
- Test app can be created with isolated config.
- Health endpoint works.
- No feature code is coupled to global app construction.

### Phase 2 — Database foundation

Tasks:
- Add initial models and relationships.
- Add naming conventions.
- Add migrations.
- Add PostgreSQL development/test setup.
- Add seed scripts and factories.

Acceptance:
- Migrations create the schema on PostgreSQL.
- Constraints and indexes are reviewed.
- Tests can create and clean database state reliably.

### Phase 3 — Security and identity

Tasks:
- Password manager.
- Session manager.
- Authentication decorator/principal.
- CSRF.
- Rate limiting.
- User login/logout/current-user endpoints.
- Password reset and verification token flows.

Acceptance:
- Authentication flows pass API tests.
- Passwords are securely hashed.
- Session revocation works.
- CSRF and rate-limit tests pass.

### Phase 4 — Workspaces and memberships

Tasks:
- Workspace repositories/services/controllers/DTOs.
- Membership model and role policy.
- Invitations.
- Workspace-scoped authorization.
- Member listing and role management.

Acceptance:
- Workspace isolation tests pass.
- Invitation accept/revoke/resend works.
- Role restrictions are enforced in services.

### Phase 5 — Teams and projects

Tasks:
- Team CRUD and membership.
- Project CRUD and archive.
- Team/project association.
- Policies and response DTOs.
- Filtering, sorting, and pagination.

Acceptance:
- Teams/projects can be managed through API.
- Cross-workspace references are rejected.
- Permission matrix tests pass.

### Phase 6 — Tasks and workflows

Tasks:
- Task CRUD.
- Assignee and priority changes.
- Status transition service.
- Task dependencies.
- Labels.
- Atomic task claim if required.
- Optimistic concurrency.
- Activity events.

Acceptance:
- Core task lifecycle works.
- Race conditions are tested for claim/transition paths.
- Invalid transitions and assignments are rejected.

### Phase 7 — Collaboration and notifications

Tasks:
- Comments.
- Activity feed.
- Notifications.
- Notification preferences.
- Transactional outbox.
- Email integration/background workers.

Acceptance:
- Domain changes and outbox events commit atomically.
- Notification delivery is retryable/idempotent.
- Activity is correctly scoped.

### Phase 8 — Search, overview, and files

Tasks:
- Search service.
- Dashboard read model.
- Attachment metadata.
- Object storage integration.
- Upload/download authorization.
- File limits and scanning workflow if required.

Acceptance:
- Search cannot leak cross-workspace data.
- Dashboard counts are permission-aware.
- File access is authorized and storage remains private.

### Phase 9 — Hardening and production readiness

Tasks:
- Query performance review.
- Index review.
- Security review.
- Load testing for key endpoints.
- Backup/restore test.
- Logging/metrics.
- Deployment runbook.
- Migration release process.

Acceptance:
- All tests pass against PostgreSQL.
- Security matrix passes.
- Operational procedures are documented.
- Production configuration fails safely when secrets are missing.

---

## 24. Suggested first sprint

The first sprint should create a sound foundation, not a large number of incomplete endpoints.

1. Agree domain model and workspace role definitions.
2. Create the Flask package and application factory.
3. Add configuration and extension initialization.
4. Add SQLAlchemy base and PostgreSQL connection.
5. Add Alembic/Flask-Migrate.
6. Add global error response format.
7. Add health endpoints.
8. Add pytest fixtures and test app.
9. Add the User, Workspace, and WorkspaceMembership models.
10. Create and test the first migration.
11. Add the password/session architecture decision note.

Deliverable: a running, testable Flask application with a migrated PostgreSQL schema foundation and clear boundaries between layers.

---

## 25. Reusable class and component design

Use classes where they encapsulate cohesive dependencies or behavior.

Recommended reusable classes:
- `PasswordManager`
- `SessionManager`
- `TaskPolicy`
- `WorkspacePolicy`
- `TaskRepository`
- `ProjectRepository`
- `TaskService`
- `TaskWorkflowService`
- `WorkspaceService`
- `InvitationService`
- `ObjectStorage` interface/adapter
- `EmailProvider` interface/adapter
- `UnitOfWork`

Do not create classes just to wrap one-line functions. Utility functions are appropriate for pure transformations such as date formatting, normalization, or ID parsing.

### 25.1 Interface example

```python
from typing import Protocol

class EmailProvider(Protocol):
    def send_invitation(
        self,
        *,
        recipient: str,
        workspace_name: str,
        invitation_url: str,
    ) -> None:
        ...
```

A development adapter can log or capture emails in tests; production uses a real provider. Do not let business services depend on a specific vendor SDK.

### 25.2 Avoid generic base classes too early

A generic `BaseRepository` or `BaseService` can become an abstraction that hides useful query details. Add shared base behavior only when several concrete classes genuinely share stable behavior. Keep domain-specific methods explicit.

---

## 26. Decisions that must be confirmed

Do not silently invent product policy. Record answers before implementing the relevant workflows.

1. Can a user belong to multiple workspaces?
2. Can one workspace have multiple owners?
3. Are guests/external collaborators supported?
4. Are team memberships independent of workspace membership?
5. Can projects belong to multiple teams?
6. Can users see all workspace projects or only projects they belong to?
7. Which task statuses and transitions are allowed?
8. Can tasks be assigned to multiple users?
9. Can users claim unassigned tasks?
10. Are task dependencies required in the first release?
11. Are comments editable/deletable, and by whom?
12. What is the retention policy for activity and audit logs?
13. Is workspace deletion reversible?
14. Are attachments required at launch?
15. Which email provider and object storage provider will be used?
16. Is real-time notification delivery required, or is polling sufficient initially?
17. Does the app need a public API for third-party clients?
18. Which timezone and locale preferences are user-configurable?

If a decision is not yet made, isolate it behind a service/policy so it can be changed without rewriting controllers and repositories.

---

## 27. Definition of done

### Architecture
- Controllers contain no direct database queries or business workflows.
- Services contain business rules and own transaction boundaries.
- Repositories contain persistence queries and do not build HTTP responses.
- DTOs validate input and shape output.
- Models contain persistence mapping and constraints.
- Security checks are centralized and tested.
- No circular imports or hidden global session state.

### Data integrity
- Migrations are committed and tested.
- Foreign keys and unique constraints are in place.
- Workspace-scoped queries are tenant-safe.
- Multi-record operations are atomic.
- Concurrent updates are handled where required.

### API
- Endpoints follow documented naming and response conventions.
- All inputs are validated.
- Error responses are stable and useful.
- Pagination/filter/sort behavior is consistent.
- OpenAPI or equivalent API documentation is available.

### Security
- Passwords use a modern password hash.
- Session lifecycle and revocation work.
- CSRF and rate limiting are enabled appropriately.
- Sensitive values are never logged or returned.
- Cross-workspace access tests pass.
- File access is private and authorized.

### Quality and operations
- Unit, integration, API, and security tests pass.
- PostgreSQL is used for database integration tests.
- Lint and type checks pass.
- Logs include request IDs and exclude secrets.
- Backup/restore and migration procedures are documented.
- Production configuration is secure by default.

---

## 28. Final instructions for Claude

Treat this document as the backend implementation contract.

Build the application as a **modular monolith with clear layer boundaries**:

- Controllers: HTTP only.
- Services: business rules and transactions.
- Repositories: database access.
- Models: persistence structure.
- DTOs: validation and response contracts.
- Security: authentication, authorization, password/session handling, CSRF, and rate limiting.
- Policies: reusable domain permission decisions.
- Jobs/integrations: external side effects behind interfaces.

Implement one vertical slice at a time. For example, complete workspace membership from DTO through controller, service, repository, model, migration, and tests before starting a broad collection of unrelated endpoints.

At every milestone:
1. Run lint and type checks.
2. Run unit and integration tests.
3. Run migrations against PostgreSQL.
4. Review tenant isolation and permission behavior.
5. Confirm the frontend API contract remains aligned.
6. Keep the application runnable.

Do not over-engineer a generic framework. Make the boundaries explicit, the workflows testable, and the database rules trustworthy. The result should be easy to extend feature by feature without turning `app.py`, controllers, or service classes into monoliths.
