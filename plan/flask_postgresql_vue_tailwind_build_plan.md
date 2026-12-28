# Complete Build Plan: Team & Project Management Application
## Flask + PostgreSQL + Vue.js + Tailwind CSS

**Version:** 1.0  
**Date:** 2026-12-28  
**Architecture:** API-first modular monolith  
**Backend:** Python / Flask  
**Database:** PostgreSQL  
**Frontend:** Vue 3 / TypeScript / Tailwind CSS

> This plan assumes “PosgreSQL” means **PostgreSQL**. It is intentionally specific to your chosen technologies while keeping hosting-provider choices open.

---

# 1. Executive recommendation

Build the application as a **modular monolith**:

- Flask exposes a versioned REST API and owns authentication, authorization, validation, business rules, and transactions.
- PostgreSQL is the source of truth and enforces relational integrity.
- Vue 3 provides the single-page application.
- Tailwind CSS provides the visual system and responsive styling.
- A background worker handles email, notifications, reminders, file scanning, and other slow operations.
- Private object storage holds uploaded files when attachments are introduced.

Do not start with microservices. A modular monolith is simpler to develop, test, deploy, and operate. Clear module boundaries will make later extraction possible if a genuine scaling or organizational need appears.

The backend is authoritative. Hiding a button in Vue is not authorization. Every read and mutation must be checked by Flask.

## 1.1 Product scope

The target application includes:

1. Accounts, login, logout, and recovery.
2. Multiple workspaces per user.
3. Workspace roles: Admin, Manager, Member.
4. People directory and invitations.
5. Teams and team membership.
6. Projects, owners, participants, and milestones.
7. Tasks, assignment, status, priority, dates, labels, subtasks, and dependencies.
8. Task pool and safe task claiming.
9. Kanban, list, and calendar views.
10. Task and project comments.
11. Conversations and direct/project chat.
12. In-app notifications and optional email notifications.
13. Activity feed and audit log.
14. Global search.
15. User preferences, theme, timezone, and responsive UI.

## 1.2 Recommended MVP

Build these first:

- Authentication and workspace membership.
- Admin/Manager/Member roles.
- Invitations and people directory.
- Teams and membership.
- Projects and project memberships.
- Tasks, assignment, status, priority, and due date.
- Kanban and list views.
- Task pool with atomic claim.
- Task detail and comments.
- In-app notifications.
- Basic dashboards and activity feed.
- Search for people, projects, and tasks.
- User preferences and theme.
- Workspace-scoped authorization and audit events.

Defer full chat, attachments, custom workflows, advanced analytics, and automation until the core workflow is stable. Design the data model so these features can be added without restructuring the foundation.

---

# 2. Technology stack and responsibilities

| Layer | Technology | Responsibility |
|---|---|---|
| Backend language | Python 3, supported stable release | Application logic |
| Backend framework | Flask | HTTP API and app composition |
| API | REST JSON, versioned `/api/v1` | Frontend/backend contract |
| ORM | SQLAlchemy 2.x | Mapping, queries, transactions |
| Migrations | Alembic (often via Flask-Migrate) | Versioned schema changes |
| Validation | Marshmallow or Pydantic | Request/response schemas |
| Authentication | Secure server-side session cookies recommended | User session |
| Password hashing | Argon2id via maintained library | Password security |
| API docs | OpenAPI 3 | Contract and integration |
| Backend tests | pytest | Unit and integration testing |
| Frontend | Vue 3 | UI and interaction |
| Frontend language | TypeScript recommended | Safer contracts and refactoring |
| Build tooling | Vite | Dev server and production build |
| Routing | Vue Router | Page navigation |
| Global client state | Pinia | Session, workspace, preferences |
| Server state | TanStack Query for Vue or disciplined query composables | Fetch/cache/invalidate API data |
| Styling | Tailwind CSS | Layout and design system |
| Frontend tests | Vitest, Vue Test Utils, Playwright | Unit, component, E2E |
| Background jobs | RQ or Celery | Email, reminders, processing |
| Primary database | PostgreSQL | Durable relational data |
| Optional cache/broker | Redis | Add only when useful |
| File storage | Private object storage | Attachments |

Use one backend validation approach consistently. Marshmallow is a natural Flask choice; Pydantic is also reasonable. Do not mix multiple libraries without a clear boundary.

## 2.1 Why PostgreSQL fits this domain

The application has many relationships: users belong to workspaces, teams and projects; projects contain tasks; tasks have assignees, comments, labels, dependencies, and watchers. PostgreSQL gives you foreign keys, transactions, unique constraints, indexes, JSONB for event payloads, and full-text search. Keep core relationships relational rather than embedding them in JSON.

---

# 3. System architecture

```mermaid
flowchart TD
    Browser[Vue 3 SPA + Tailwind]
    Proxy[HTTPS Reverse Proxy]
    API[Flask API]
    Auth[Authentication + Authorization]
    Modules[Domain Modules]
    DB[(PostgreSQL)]
    Outbox[Transactional Outbox]
    Worker[Background Worker]
    Email[Email Provider]
    Files[Private Object Storage]
    Live[Optional SSE / WebSocket]

    Browser --> Proxy
    Proxy --> API
    API --> Auth
    Auth --> Modules
    Modules --> DB
    Modules --> Outbox
    Outbox --> Worker
    Worker --> Email
    Worker --> Files
    API -. optional live events .-> Live
    Live -. updates .-> Browser
```

## 3.1 Request lifecycle

1. Vue sends an HTTPS request to `/api/v1/...`.
2. Flask resolves the authenticated user/session.
3. Flask resolves and validates the active workspace membership.
4. The route parses the request using a schema.
5. An application service checks authorization.
6. Domain logic validates the requested operation.
7. SQLAlchemy executes changes in a transaction.
8. Activity/audit records and an outbox event are inserted where required.
9. Flask returns a documented JSON response.
10. Vue updates or invalidates its cached server state.

## 3.2 Architecture rules

- Keep route handlers thin.
- Keep business rules in application/domain services.
- Keep PostgreSQL as the source of truth.
- Do not expose SQLAlchemy model instances directly as API responses.
- Do not let one domain module casually mutate another module's internal tables.
- Every tenant-owned query must be workspace-scoped.
- Use transactions for multi-entity operations.
- Use background jobs for slow external work.
- Add real-time infrastructure after core request/response workflows work.

---

# 4. Backend architecture and Flask project structure

Suggested repository:

```text
backend/
├── pyproject.toml
├── .env.example
├── wsgi.py
├── migrations/
│   ├── env.py
│   └── versions/
├── app/
│   ├── __init__.py              # create_app factory
│   ├── config.py
│   ├── extensions.py            # SQLAlchemy, migrations, etc.
│   ├── api/
│   │   ├── errors.py
│   │   ├── responses.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── health_routes.py
│   ├── core/
│   │   ├── auth/
│   │   ├── authorization/
│   │   ├── database/
│   │   ├── events/
│   │   ├── exceptions/
│   │   ├── logging/
│   │   ├── pagination/
│   │   └── security/
│   ├── modules/
│   │   ├── identity/
│   │   ├── workspaces/
│   │   ├── teams/
│   │   ├── projects/
│   │   ├── tasks/
│   │   ├── discussions/
│   │   ├── notifications/
│   │   ├── activity/
│   │   ├── files/
│   │   └── search/
│   ├── jobs/
│   │   ├── outbox_jobs.py
│   │   ├── email_jobs.py
│   │   ├── notification_jobs.py
│   │   └── reminder_jobs.py
│   └── templates/                # Email templates if needed
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── authorization/
│   └── factories/
└── scripts/
    ├── seed_dev_data.py
    └── create_admin.py
```

## 4.1 Flask application factory

Use `create_app(config_name)` rather than a global app with configuration scattered across files. The factory should:

- Load and validate environment configuration.
- Initialize SQLAlchemy and Alembic/Flask-Migrate.
- Register versioned blueprints.
- Register centralized error handlers.
- Configure structured logging.
- Configure security headers.
- Configure CORS only when origins require it.
- Register health and readiness endpoints.

Separate development, test, staging, and production configuration. Never commit secrets.

## 4.2 Domain module contract

Each module should contain the pieces it owns:

- `models.py`: SQLAlchemy models.
- `schemas.py`: request and response schemas.
- `routes.py`: Flask blueprint/endpoints.
- `services.py`: application use cases.
- `policies.py`: resource authorization.
- `exceptions.py`: module-specific errors.
- Tests.

A route should follow:

`Route → Schema → Application Service → Domain Rules → SQLAlchemy → PostgreSQL`

A service should own the transaction boundary for one business operation. Avoid committing from low-level helpers.

---

# 5. Frontend architecture and Vue project structure

Suggested repository:

```text
frontend/
├── package.json
├── vite.config.ts
├── tsconfig.json
├── index.html
├── public/
└── src/
    ├── main.ts
    ├── App.vue
    ├── app/
    │   ├── router.ts
    │   └── pinia.ts
    ├── assets/
    ├── styles/
    │   ├── main.css
    │   └── tokens.css
    ├── components/
    │   ├── ui/
    │   ├── layout/
    │   ├── forms/
    │   └── feedback/
    ├── layouts/
    │   ├── AuthLayout.vue
    │   └── WorkspaceLayout.vue
    ├── modules/
    │   ├── auth/
    │   ├── dashboard/
    │   ├── workspaces/
    │   ├── people/
    │   ├── teams/
    │   ├── projects/
    │   ├── tasks/
    │   ├── calendar/
    │   ├── discussions/
    │   ├── notifications/
    │   └── settings/
    ├── composables/
    ├── services/
    │   ├── api-client.ts
    │   └── endpoints/
    ├── stores/
    │   ├── auth.ts
    │   ├── workspace.ts
    │   └── ui.ts
    ├── types/
    └── utils/
```

## 5.1 Feature-oriented Vue structure

For example:

```text
modules/tasks/
├── pages/
│   ├── TaskBoardPage.vue
│   ├── TaskListPage.vue
│   └── TaskDetailPage.vue
├── components/
│   ├── TaskCard.vue
│   ├── TaskForm.vue
│   ├── TaskFilters.vue
│   ├── TaskStatusMenu.vue
│   └── TaskPoolList.vue
├── composables/
│   ├── useTasks.ts
│   └── useTaskMutations.ts
├── api/
│   └── tasks.api.ts
├── schemas/
│   └── task.schema.ts
├── types.ts
└── tests/
```

## 5.2 State management

Use Pinia for global client state:

- Authenticated user summary.
- Active workspace.
- User preferences.
- Theme.
- Sidebar/navigation state.

Use a server-state query layer for:

- Projects and tasks.
- Team lists.
- Dashboard data.
- Notifications.
- Messages.

Do not manually copy every API response into Pinia. That creates stale copies and synchronization bugs. Use query caching, invalidation, and mutation responses.

Example query keys:

```text
['workspace', workspaceId, 'projects']
['workspace', workspaceId, 'tasks', filters]
['workspace', workspaceId, 'task', taskId]
['workspace', workspaceId, 'notifications']
```

Clear private cached data on logout and workspace switch. Include workspace identity in every workspace-scoped query key.

## 5.3 Suggested route map

```text
/login
/register
/invitations/:token
/app/:workspaceSlug/dashboard
/app/:workspaceSlug/my-tasks
/app/:workspaceSlug/task-pool
/app/:workspaceSlug/projects
/app/:workspaceSlug/projects/:projectId
/app/:workspaceSlug/projects/:projectId/board
/app/:workspaceSlug/projects/:projectId/list
/app/:workspaceSlug/projects/:projectId/calendar
/app/:workspaceSlug/teams
/app/:workspaceSlug/teams/:teamId
/app/:workspaceSlug/people
/app/:workspaceSlug/chat
/app/:workspaceSlug/notifications
/app/:workspaceSlug/settings
```

Vue route guards are for navigation and UX only. Flask must authorize every API request.

---

# 6. Database model: PostgreSQL

Use UUID primary keys for exposed entities. Use `timestamptz` for instants and `date` for all-day due/start dates. Carry `workspace_id` on tenant-owned tables and enforce workspace consistency.

## 6.1 Identity and workspace

### `users`

- `id UUID PRIMARY KEY`
- `email CITEXT UNIQUE NOT NULL` (or normalized text plus unique index)
- `display_name TEXT NOT NULL`
- `avatar_file_id UUID NULL`
- `password_hash TEXT NULL`
- `email_verified_at TIMESTAMPTZ NULL`
- `account_status TEXT NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`

Use one consistent case-insensitive email strategy. If using `CITEXT`, enable the PostgreSQL extension through a migration.

### `workspaces`

- `id UUID PRIMARY KEY`
- `name TEXT NOT NULL`
- `slug TEXT NOT NULL UNIQUE`
- `description TEXT NULL`
- `timezone TEXT NOT NULL`
- `status TEXT NOT NULL`
- `created_by_user_id UUID NOT NULL REFERENCES users(id)`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`

### `workspace_memberships`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL REFERENCES workspaces(id)`
- `user_id UUID NOT NULL REFERENCES users(id)`
- `role TEXT NOT NULL CHECK (role IN ('admin','manager','member'))`
- `status TEXT NOT NULL` (`invited`, `active`, `suspended`, `removed`)
- `invited_by_user_id UUID NULL REFERENCES users(id)`
- `joined_at TIMESTAMPTZ NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (workspace_id, user_id)`

Ensure each workspace retains at least one active admin. Enforce this with a transactionally safe service rule or carefully designed database trigger; a simple row-level check is insufficient.

### `invitations`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `email CITEXT NOT NULL`
- `proposed_role TEXT NOT NULL`
- `token_hash TEXT NOT NULL UNIQUE`
- `invited_by_user_id UUID NOT NULL`
- `expires_at TIMESTAMPTZ NOT NULL`
- `accepted_at TIMESTAMPTZ NULL`
- `revoked_at TIMESTAMPTZ NULL`
- `created_at TIMESTAMPTZ NOT NULL`

Store only a hash of the invitation token. Never store the raw token.

## 6.2 Teams

### `teams`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `name TEXT NOT NULL`
- `description TEXT NULL`
- `lead_user_id UUID NULL`
- `status TEXT NOT NULL`
- `created_by_user_id UUID NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (workspace_id, id)`

### `team_memberships`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `team_id UUID NOT NULL`
- `user_id UUID NOT NULL`
- `team_role TEXT NOT NULL` (`lead`, `member`)
- `joined_at TIMESTAMPTZ NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (team_id, user_id)`

Require active workspace membership before a user can join a team. Prefer composite foreign keys or equivalent transactional validation to ensure team and user belong to the same workspace.

## 6.3 Projects

### `projects`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_key TEXT NOT NULL`
- `name TEXT NOT NULL`
- `description TEXT NULL`
- `owner_user_id UUID NOT NULL`
- `status TEXT NOT NULL` (`draft`, `planned`, `active`, `on_hold`, `completed`, `archived`)
- `priority TEXT NOT NULL`
- `start_date DATE NULL`
- `target_date DATE NULL`
- `visibility TEXT NOT NULL` (`workspace`, `members_only`, `team_scoped`)
- `created_by_user_id UUID NOT NULL`
- `archived_at TIMESTAMPTZ NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (workspace_id, project_key)`
- `UNIQUE (workspace_id, id)`

### `project_memberships`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_id UUID NOT NULL`
- `user_id UUID NOT NULL`
- `project_role TEXT NOT NULL` (`owner`, `manager`, `contributor`, `viewer`)
- `added_by_user_id UUID NOT NULL`
- `joined_at TIMESTAMPTZ NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (project_id, user_id)`

### `project_teams`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_id UUID NOT NULL`
- `team_id UUID NOT NULL`
- `added_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (project_id, team_id)`

### `milestones`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_id UUID NOT NULL`
- `name TEXT NOT NULL`
- `description TEXT NULL`
- `due_date DATE NULL`
- `status TEXT NOT NULL`
- `completed_at TIMESTAMPTZ NULL`
- `position INTEGER NOT NULL DEFAULT 0`
- `created_by_user_id UUID NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`

## 6.4 Tasks

### `task_statuses`

For configurable statuses:

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_id UUID NULL`
- `name TEXT NOT NULL`
- `semantic_category TEXT NOT NULL` (`backlog`, `todo`, `active`, `review`, `blocked`, `done`)
- `position INTEGER NOT NULL`
- `is_terminal BOOLEAN NOT NULL DEFAULT FALSE`
- `is_default BOOLEAN NOT NULL DEFAULT FALSE`
- `is_active BOOLEAN NOT NULL DEFAULT TRUE`

For MVP, a fixed status enum is simpler. If configurable, use a status table and preserve semantic categories for reporting.

### `tasks`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `project_id UUID NULL`
- `team_id UUID NULL`
- `milestone_id UUID NULL`
- `parent_task_id UUID NULL`
- `title TEXT NOT NULL`
- `description TEXT NULL`
- `status_id UUID NOT NULL`
- `priority TEXT NOT NULL` (`low`, `normal`, `high`, `urgent`)
- `creator_user_id UUID NOT NULL`
- `assignee_user_id UUID NULL`
- `start_date DATE NULL`
- `due_date DATE NULL`
- `estimate_minutes INTEGER NULL`
- `actual_minutes INTEGER NULL`
- `pool_state TEXT NOT NULL DEFAULT 'not_in_pool'`
- `claim_policy TEXT NOT NULL DEFAULT 'manager_assigns'`
- `claimed_by_user_id UUID NULL`
- `claimed_at TIMESTAMPTZ NULL`
- `position NUMERIC NOT NULL DEFAULT 0`
- `completed_at TIMESTAMPTZ NULL`
- `archived_at TIMESTAMPTZ NULL`
- `version INTEGER NOT NULL DEFAULT 1`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`

Constraints and rules:

- All linked project/team/milestone/user records must belong to the same workspace.
- `milestone_id` must belong to `project_id`.
- Available pool tasks should normally have no assignee.
- Claimed tasks must have claimant and claim timestamp.
- A task cannot be its own parent.
- Parent hierarchy must not contain cycles.
- Estimate and actual minutes must be null or non-negative.
- Completing a task sets `completed_at`.
- Reopening a task clears or supersedes completion state without deleting history.
- Start date should not exceed due date unless an explicit exception is supported.

### `task_dependencies`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `task_id UUID NOT NULL`
- `depends_on_task_id UUID NOT NULL`
- `dependency_type TEXT NOT NULL` (`blocks`, `relates_to`)
- `created_by_user_id UUID NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (task_id, depends_on_task_id, dependency_type)`
- `CHECK (task_id <> depends_on_task_id)`

Prevent cycles for blocking dependencies in the service layer before insert.

### `labels`, `task_labels`, `task_watchers`

`labels`:
- `id`, `workspace_id`, `name`, `color_token`, `created_by_user_id`, `created_at`
- Unique `(workspace_id, name)`.

`task_labels`:
- `workspace_id`, `task_id`, `label_id`, `created_at`
- Primary key `(task_id, label_id)`.

`task_watchers`:
- `id`, `workspace_id`, `task_id`, `user_id`, `created_at`
- Unique `(task_id, user_id)`.

A watcher receives relevant updates but is not the task's assignee.

## 6.5 Comments and conversations

### `task_comments`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `task_id UUID NOT NULL`
- `author_user_id UUID NOT NULL`
- `body TEXT NOT NULL`
- `edited_at TIMESTAMPTZ NULL`
- `deleted_at TIMESTAMPTZ NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`

### `project_comments`

Same pattern, using `project_id` instead of `task_id`.

### `conversations`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `conversation_type TEXT NOT NULL` (`workspace_channel`, `project_channel`, `direct`)
- `project_id UUID NULL`
- `name TEXT NULL`
- `created_by_user_id UUID NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `archived_at TIMESTAMPTZ NULL`

### `conversation_participants`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `conversation_id UUID NOT NULL`
- `user_id UUID NOT NULL`
- `participant_role TEXT NOT NULL`
- `joined_at TIMESTAMPTZ NOT NULL`
- `left_at TIMESTAMPTZ NULL`
- `last_read_message_id UUID NULL`
- `last_read_at TIMESTAMPTZ NULL`

### `messages`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NOT NULL`
- `conversation_id UUID NOT NULL`
- `sender_user_id UUID NOT NULL`
- `body TEXT NOT NULL`
- `reply_to_message_id UUID NULL`
- `sequence_number BIGINT NOT NULL`
- `edited_at TIMESTAMPTZ NULL`
- `deleted_at TIMESTAMPTZ NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `updated_at TIMESTAMPTZ NOT NULL`
- `UNIQUE (conversation_id, sequence_number)`

Use server-generated ordering, not browser clocks. Conversation participants alone can read the conversation.

## 6.6 Notifications, activity, audit, and outbox

### `notifications`

- `id`, `workspace_id`, `recipient_user_id`, `event_type`
- `actor_user_id`, `resource_type`, `resource_id`
- `title`, `body`, `read_at`, `delivery_state`, `created_at`

### `activity_events`

- `id`, `workspace_id`, `actor_user_id`
- `event_type`, `resource_type`, `resource_id`
- `payload JSONB`, `correlation_id`, `occurred_at`

### `audit_logs`

- `id`, `workspace_id`, `actor_user_id`
- `action`, `target_type`, `target_id`
- `before_state JSONB`, `after_state JSONB`
- `request_id`, `occurred_at`

Audit logs should be append-only from the application's perspective and access-controlled separately from ordinary activity.

### `outbox_events`

- `id UUID PRIMARY KEY`
- `workspace_id UUID NULL`
- `event_type TEXT NOT NULL`
- `payload JSONB NOT NULL`
- `created_at TIMESTAMPTZ NOT NULL`
- `published_at TIMESTAMPTZ NULL`
- `attempt_count INTEGER NOT NULL DEFAULT 0`
- `last_error TEXT NULL`

### `user_preferences`

- `user_id UUID PRIMARY KEY`
- `active_workspace_id UUID NULL`
- `theme TEXT NOT NULL DEFAULT 'system'`
- `locale TEXT NOT NULL DEFAULT 'en'`
- `timezone TEXT NULL`
- `date_format TEXT NULL`
- `default_landing_view TEXT NULL`
- `notification_preferences JSONB NOT NULL DEFAULT '{}'`
- `updated_at TIMESTAMPTZ NOT NULL`

### `files`

- `id`, `workspace_id`, `storage_key`, `original_filename`
- `media_type`, `byte_size`, `checksum`
- `uploaded_by_user_id`, `scan_status`, `created_at`, `deleted_at`

Keep file bytes in private object storage. PostgreSQL stores metadata and attachment relationships.

---

# 7. Entity relationships

| Parent | Relationship | Child | Cardinality |
|---|---|---|---|
| User | joins workspace | WorkspaceMembership | 1:N |
| Workspace | contains members | WorkspaceMembership | 1:N |
| Workspace | owns | Team | 1:N |
| Team | has | TeamMembership | 1:N |
| User | joins team | TeamMembership | M:N |
| Workspace | owns | Project | 1:N |
| Project | has participants | ProjectMembership | 1:N |
| User | joins project | ProjectMembership | M:N |
| Project | includes teams | ProjectTeam | M:N |
| Project | defines | Milestone | 1:N |
| Project | contains | Task | 1:N, optional task project |
| Team | contextualizes | Task | 1:N, optional |
| User | creates | Task | 1:N |
| User | is assigned | Task | 1:N, optional |
| Task | has | TaskComment | 1:N |
| Task | has | TaskLabel | 1:N |
| Task | watches | User | M:N via TaskWatcher |
| Task | depends on | Task | M:N via TaskDependency |
| Conversation | contains | Message | 1:N |
| Conversation | has participants | ConversationParticipant | 1:N |
| User | participates | Conversation | M:N |
| User | receives | Notification | 1:N |
| Workspace | records | ActivityEvent | 1:N |

```mermaid
erDiagram
    USER ||--o{ WORKSPACE_MEMBERSHIP : joins
    WORKSPACE ||--o{ WORKSPACE_MEMBERSHIP : contains
    WORKSPACE ||--o{ TEAM : owns
    TEAM ||--o{ TEAM_MEMBERSHIP : has
    USER ||--o{ TEAM_MEMBERSHIP : joins
    WORKSPACE ||--o{ PROJECT : owns
    PROJECT ||--o{ PROJECT_MEMBERSHIP : has
    USER ||--o{ PROJECT_MEMBERSHIP : joins
    PROJECT ||--o{ PROJECT_TEAM : includes
    TEAM ||--o{ PROJECT_TEAM : participates
    PROJECT ||--o{ MILESTONE : defines
    PROJECT o|--o{ TASK : contains
    TEAM o|--o{ TASK : contextualizes
    USER ||--o{ TASK : creates
    USER o|--o{ TASK : assigned_to
    TASK ||--o{ TASK_COMMENT : has
    TASK ||--o{ TASK_DEPENDENCY : depends
    CONVERSATION ||--o{ MESSAGE : contains
    CONVERSATION ||--o{ CONVERSATION_PARTICIPANT : has
    USER ||--o{ CONVERSATION_PARTICIPANT : participates
    USER ||--o{ NOTIFICATION : receives
    WORKSPACE ||--o{ ACTIVITY_EVENT : records
```

## 7.1 Tenant consistency

Every workspace-owned record should carry `workspace_id`, even when it can be inferred through a parent. Where practical, use composite foreign keys such as `(workspace_id, project_id)` referencing a project in that workspace. This makes cross-workspace relationships harder to create accidentally.

---

# 8. Roles and authorization

## 8.1 Workspace roles

**Admin**
- Manage workspace settings, invitations, members, and roles.
- Create/manage teams.
- Administer projects and workspace configuration.
- Access administrative audit history.

**Manager**
- Create and manage projects they own or are authorized to manage.
- Add project participants.
- Create, assign, and reassign tasks within scope.
- Manage milestones and project discussions.
- View project/team progress.

**Member**
- View authorized projects and teams.
- Update tasks assigned to them.
- Create tasks where policy permits.
- Comment and participate in authorized discussions.
- Claim tasks when the task's policy allows.
- Manage own profile/preferences.

A manager is not automatically a workspace admin. Workspace roles and resource-level roles are separate.

## 8.2 Authorization policy layer

Create reusable policy functions, for example:

- `can_manage_workspace(user, workspace)`
- `can_manage_team(user, team)`
- `can_view_project(user, project)`
- `can_manage_project(user, project)`
- `can_view_task(user, task)`
- `can_update_task(user, task)`
- `can_claim_task(user, task)`
- `can_read_conversation(user, conversation)`

Avoid scattering raw role checks across route handlers.

Every request must check:
1. Authentication.
2. Active workspace membership.
3. Workspace role.
4. Resource membership/ownership.
5. Action-specific policy.

Search, notifications, files, background jobs, and exports must apply the same access model.

## 8.3 Tenant-safe query

Example:

```python
task = db.session.execute(
    select(Task).where(
        Task.id == task_id,
        Task.workspace_id == current_workspace.id,
        Task.archived_at.is_(None),
    )
).scalar_one_or_none()
```

Never fetch by resource ID alone and assume permission. PostgreSQL Row-Level Security can later add defense in depth, but it requires careful connection-pool/session-context design. Application-level scoped queries and tests are mandatory either way.

---

# 9. Flask API specification

Base path: `/api/v1`.

Use UUID identifiers, ISO 8601 timestamps, `YYYY-MM-DD` for date-only values, consistent pagination, stable error codes, and explicit response DTOs.

## 9.1 Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/auth/register` | Register, if enabled |
| POST | `/auth/login` | Sign in |
| POST | `/auth/logout` | Sign out |
| GET | `/auth/session` | Current session |
| POST | `/auth/password/forgot` | Start recovery |
| POST | `/auth/password/reset` | Complete recovery |
| GET | `/me` | Current user |
| PATCH | `/me` | Update profile |
| GET/PATCH | `/me/preferences` | User preferences |

## 9.2 Workspace and people

| Method | Endpoint | Purpose |
|---|---|---|
| GET/POST | `/workspaces` | List/create workspaces |
| GET/PATCH | `/workspaces/{id}` | Read/update workspace |
| GET | `/workspaces/{id}/members` | List members |
| POST | `/workspaces/{id}/invitations` | Invite |
| POST | `/invitations/{token}/accept` | Accept invite |
| PATCH | `/workspaces/{id}/members/{user_id}` | Change role/status |
| DELETE | `/workspaces/{id}/members/{user_id}` | Remove member |

## 9.3 Teams and projects

| Method | Endpoint | Purpose |
|---|---|---|
| GET/POST | `/workspaces/{id}/teams` | List/create teams |
| GET/PATCH | `/teams/{id}` | Read/update team |
| POST | `/teams/{id}/members` | Add member |
| DELETE | `/teams/{id}/members/{user_id}` | Remove member |
| PATCH | `/teams/{id}/lead` | Set lead |
| GET/POST | `/workspaces/{id}/projects` | List/create projects |
| GET/PATCH | `/projects/{id}` | Read/update project |
| POST | `/projects/{id}/members` | Add participant |
| DELETE | `/projects/{id}/members/{user_id}` | Remove participant |
| POST | `/projects/{id}/teams` | Associate team |
| GET/POST | `/projects/{id}/milestones` | List/create milestones |
| PATCH | `/milestones/{id}` | Update milestone |
| POST | `/projects/{id}/archive` | Archive project |

## 9.4 Tasks

| Method | Endpoint | Purpose |
|---|---|---|
| GET/POST | `/workspaces/{id}/tasks` | List/create tasks |
| GET/PATCH | `/tasks/{id}` | Read/update task |
| POST | `/tasks/{id}/assign` | Assign/reassign |
| POST | `/tasks/{id}/transition` | Change status |
| POST | `/tasks/{id}/claim` | Atomically claim pool task |
| POST | `/tasks/{id}/release` | Return to pool |
| POST | `/tasks/{id}/archive` | Archive |
| GET/POST | `/tasks/{id}/comments` | Read/create comments |
| PUT/DELETE | `/tasks/{id}/labels/{label_id}` | Add/remove label |
| PUT/DELETE | `/tasks/{id}/watchers/me` | Watch/unwatch |
| PUT/DELETE | `/tasks/{id}/dependencies/{other_id}` | Add/remove dependency |

## 9.5 Dashboard and collaboration

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/workspaces/{id}/dashboard` | Role-aware dashboard |
| GET | `/me/dashboard` | Personal dashboard |
| GET | `/workspaces/{id}/activity` | Activity feed |
| GET | `/search` | Authorized global search |
| GET | `/me/notifications` | List notifications |
| POST | `/me/notifications/{id}/read` | Mark read |
| POST | `/me/notifications/read-all` | Mark all read |
| GET/POST | `/workspaces/{id}/conversations` | List/create conversations |
| GET/POST | `/conversations/{id}/messages` | Read/send messages |
| POST | `/conversations/{id}/read` | Update read position |

Example error envelope:

```json
{
  "error": {
    "code": "TASK_ALREADY_CLAIMED",
    "message": "This task is no longer available.",
    "request_id": "req_123",
    "details": {}
  }
}
```

Example collection response:

```json
{
  "data": [],
  "meta": {
    "next_cursor": null,
    "has_more": false
  }
}
```

Use cursor pagination for frequently changing task, message, and activity feeds.

---

# 10. Critical business operations

## 10.1 Atomic task claim

A task pool claim must be a single conditional database update. Do not read availability in one request and then perform an unconditional update.

Conceptual SQL:

```sql
UPDATE tasks
SET
    assignee_user_id = :user_id,
    claimed_by_user_id = :user_id,
    claimed_at = NOW(),
    pool_state = 'claimed',
    version = version + 1,
    updated_at = NOW()
WHERE
    id = :task_id
    AND workspace_id = :workspace_id
    AND pool_state = 'available'
    AND assignee_user_id IS NULL
    AND archived_at IS NULL
RETURNING *;
```

If no row is returned, the task is no longer claimable (or access is invalid). In the same transaction:
- Insert activity event.
- Insert outbox event.
- Commit.

Only one concurrent claimant can succeed.

## 10.2 Optimistic concurrency

Add `version` to tasks and optionally projects. The client submits the version it last read. The update succeeds only if the stored version still matches. Otherwise return `409 Conflict` or `412 Precondition Failed`; Vue refreshes and lets the user reconcile.

## 10.3 Status transition

A transition service should:
1. Load task within workspace scope.
2. Check permission.
3. Check version.
4. Validate transition policy.
5. Update status and completion timestamp.
6. Increment version.
7. Insert activity and outbox records.
8. Commit.

## 10.4 Project progress

Define one central formula, for example:

`completed eligible tasks / all eligible non-archived tasks × 100`

Decide how subtasks, cancelled tasks, blocked tasks, and archived tasks count. Do not implement different formulas in different Vue widgets.

---

# 11. Authentication and session security

For a first-party Vue app and Flask API, a secure server-side session cookie is a good default.

- Use `HttpOnly`, `Secure` in production, and suitable `SameSite` settings.
- Use CSRF protection for state-changing requests when using cookie authentication.
- Prefer serving frontend and API on the same site through a reverse proxy.
- If origins differ, use explicit CORS origins and credentials; never wildcard origins with credentials.
- Rotate session identifiers after login and privilege changes.
- Revoke sessions on logout and sensitive account changes.
- Store minimal session data and resolve membership/permissions server-side.

If JWT is chosen instead, define expiry, refresh rotation, revocation, and secure token storage. JWT does not replace server-side authorization.

Passwords should be hashed using Argon2id. Invitation and recovery tokens must be random, single-use, time-limited, and stored as hashes.

---

# 12. Vue and Tailwind implementation plan

## 12.1 Design system

Before building all pages, define:
- Typography and spacing scales.
- Surface/background/text/border tokens.
- Primary, success, warning, and danger tokens.
- Light/dark/system theme.
- Button, input, select, badge, avatar, and modal variants.
- Table, card, menu, toast, and empty-state patterns.
- Responsive breakpoints and mobile navigation.

Use semantic CSS variables with Tailwind utilities rather than scattering arbitrary colors. Suggested tokens:

```css
:root {
  --color-background: ...;
  --color-surface: ...;
  --color-surface-muted: ...;
  --color-text: ...;
  --color-text-muted: ...;
  --color-border: ...;
  --color-primary: ...;
  --color-danger: ...;
  --color-success: ...;
  --color-warning: ...;
}
```

Define the actual values in the design phase.

## 12.2 Shared layout

Build:
- Auth layout.
- Workspace shell.
- Sidebar.
- Header and workspace switcher.
- Global search.
- Notification menu.
- User menu.
- Responsive mobile navigation.
- Main content container.

## 12.3 Reusable components

Build:
- Button, input, textarea, select, date picker.
- Checkbox and radio group.
- Badge and avatar.
- Dropdown, modal, drawer, tabs, tooltip.
- Toast and confirmation dialog.
- Data table and pagination.
- Skeleton, empty, and error states.

Keep components focused. Avoid a giant generic component with dozens of props.

## 12.4 Feature page order

1. Login/register/recovery.
2. Workspace onboarding and switcher.
3. Dashboard.
4. People directory.
5. Team list/detail.
6. Project list/detail.
7. Task board.
8. Task list.
9. Task detail modal/drawer.
10. Task pool.
11. Calendar.
12. Notifications.
13. Settings.
14. Comments/chat.
15. Global search and reporting.

## 12.5 Kanban interactions

- Columns represent task statuses.
- Cards show title, assignee, priority, due date, and labels.
- Drag/drop requests a status transition.
- Reordering updates a stable position.
- Backend validates permission and transition.
- Vue may update optimistically but must roll back on failure.
- Provide a keyboard-accessible move menu; drag/drop cannot be the only way to change status.
- Handle conflicts if another user changes the task concurrently.

## 12.6 Forms

Every form should:
- Have a typed model and validation schema.
- Show field-level errors.
- Prevent duplicate submissions.
- Preserve user input after recoverable errors.
- Handle backend validation errors.
- Close/reset only after confirmed success.
- Show clear success feedback.

## 12.7 Global UI states

Every data-driven page must define:
- Loading.
- Empty.
- Error.
- Permission denied.
- Stale data/conflict.
- Success.
- Confirmation for destructive/high-impact actions.

---

# 13. API contract and TypeScript types

Use OpenAPI 3 as the API contract.

Process:
1. Define Flask request/response schemas.
2. Publish OpenAPI document.
3. Validate response shapes in tests.
4. Generate TypeScript types/client where practical.
5. Keep frontend types aligned with API DTOs.
6. Never serialize SQLAlchemy models directly.

Explicit DTOs prevent leaking password hashes, invitation token hashes, internal audit metadata, and other non-public fields.

---

# 14. Background jobs, notifications, and events

## 14.1 Worker responsibilities

Use RQ or Celery (with an appropriate broker) for:
- Invitation and recovery email.
- Assignment and mention notifications.
- Due-date reminders.
- File malware scanning.
- Search indexing.
- Exports.
- Retention/cleanup.

Do not send email synchronously inside a task update request.

## 14.2 Transactional outbox

When a domain update must trigger an external or asynchronous action:

1. Update the entity.
2. Insert an outbox event in the same PostgreSQL transaction.
3. Commit.
4. Worker reads unpublished events.
5. Worker processes/publishes the event.
6. Consumers use event IDs for idempotency.
7. Mark event processed or retry.

This avoids losing notifications when a database commit succeeds but an external call fails.

Example events:
- `workspace.member_invited`
- `team.member_added`
- `project.created`
- `project.member_added`
- `task.created`
- `task.assigned`
- `task.status_changed`
- `task.claimed`
- `comment.created`
- `message.created`
- `notification.created`

Notifications should be durable in-app records. Email is a separate delivery channel. Respect user preferences and deduplicate retries.

---

# 15. Real-time updates

Do not make real-time infrastructure a blocker.

- **MVP:** normal API requests and periodic refresh for notifications/messages.
- **Next:** Server-Sent Events (SSE) for one-way notifications, activity, and task changes.
- **Later:** WebSockets for presence, typing indicators, and richer collaboration.

Events should identify the resource and event type. Vue should refetch authorized state rather than treating event payloads as an authorization bypass.

---

# 16. Search, dashboards, and reporting

## Search

Start with PostgreSQL full-text search:
- Projects: name and description.
- Tasks: title and description.
- People: normalized name/email.
- Teams.
- Later: comments and messages.

Use `tsvector` and GIN indexes when appropriate. Apply workspace and resource authorization before returning search results. Search snippets and counts must not reveal inaccessible resources.

## Dashboard

Admin:
- Member count.
- Teams and active projects.
- Open/overdue task summaries.
- Pending invitations.
- Recent activity.

Manager:
- Managed projects.
- Tasks requiring attention.
- Overdue tasks.
- Team workload.
- Upcoming milestones.

Member:
- My tasks.
- Due soon and overdue tasks.
- Recently assigned/updated work.
- Calendar items.
- Unread messages/notifications.

Define metrics centrally. Avoid simplistic employee rankings based on task counts; metrics are planning signals, not a measure of personal worth.

---

# 17. File attachments

Add after core workflows.

Upload flow:
1. Vue requests an upload session.
2. Flask checks workspace and parent-resource permission.
3. File uploads to private object storage.
4. Metadata is saved in PostgreSQL.
5. Worker scans the file.
6. File becomes downloadable after passing configured checks.
7. Downloads are authorized by Flask or short-lived signed URLs.

Controls:
- Size and type limits.
- Content inspection, not just extension checks.
- Malware scanning.
- Safe filenames.
- Private storage.
- Rate limits and quotas.
- Audit events where appropriate.

Never expose permanent public URLs for private workspace files.

---

# 18. PostgreSQL indexes and integrity

Start with indexes supporting common filters. Adjust after measuring query plans.

```sql
CREATE INDEX ix_memberships_user_status
    ON workspace_memberships (user_id, status);

CREATE INDEX ix_projects_workspace_status
    ON projects (workspace_id, status)
    WHERE archived_at IS NULL;

CREATE INDEX ix_tasks_workspace_status
    ON tasks (workspace_id, status_id)
    WHERE archived_at IS NULL;

CREATE INDEX ix_tasks_project_status
    ON tasks (project_id, status_id)
    WHERE archived_at IS NULL;

CREATE INDEX ix_tasks_assignee_due
    ON tasks (workspace_id, assignee_user_id, due_date)
    WHERE archived_at IS NULL;

CREATE INDEX ix_tasks_pool
    ON tasks (workspace_id, pool_state, created_at)
    WHERE archived_at IS NULL;

CREATE INDEX ix_activity_workspace_time
    ON activity_events (workspace_id, occurred_at DESC);

CREATE INDEX ix_notifications_unread
    ON notifications (recipient_user_id, created_at DESC)
    WHERE read_at IS NULL;

CREATE INDEX ix_messages_conversation_sequence
    ON messages (conversation_id, sequence_number DESC);
```

Also:
- Index foreign keys used in joins.
- Use partial indexes for active/unarchived rows when useful.
- Use GIN for full-text vectors or selected JSONB queries.
- Do not index every column.
- Review `EXPLAIN (ANALYZE, BUFFERS)` for slow queries.
- Define `ON DELETE` behavior intentionally; prefer archive/restrict over cascading deletion for business records.

---

# 19. Testing strategy

## 19.1 Backend

Use pytest.

**Unit tests**
- Permission policies.
- Task status transitions.
- Claim eligibility.
- Project lifecycle.
- Progress calculations.
- Mention parsing.
- Notification recipient rules.
- Date validation.

**Integration tests**
- Authentication/session.
- Workspace creation.
- Invitation acceptance.
- Team membership.
- Project creation.
- Task create/update/assign.
- Concurrent task claims.
- Status transition and audit event.
- Comment and mention.
- Notification lifecycle.
- Search authorization.
- File authorization.

Use a real PostgreSQL test database for behavior involving PostgreSQL constraints, JSONB, locking, indexes, or SQL semantics. SQLite is not a full substitute.

## 19.2 Authorization matrix tests

Test both allowed and denied access for:
- Admin, manager, member.
- Workspace member and non-member.
- Project member and non-member.
- Team member and non-member.
- Assignee and non-assignee.
- Conversation participant and non-participant.
- Active and removed membership.

Test reads, writes, search, files, notifications, and background operations.

## 19.3 Frontend

Use:
- Vitest for utilities and composables.
- Vue Test Utils for components.
- Playwright for E2E.

Test forms, route guards, workspace switching, permission-aware UI, Kanban rollback, modal behavior, loading/error/empty states, responsive navigation, and theme persistence.

## 19.4 Critical end-to-end journeys

1. Admin creates workspace.
2. Admin invites manager and member.
3. Invitees accept invitations.
4. Manager creates team and adds members.
5. Manager creates project and participants.
6. Manager creates and assigns tasks.
7. Member updates assigned task.
8. Member claims pool task.
9. User comments and mentions colleague.
10. Notification appears and is marked read.
11. User switches workspace.
12. Removed member loses access.
13. Unauthorized user cannot read task, project, search result, or file.
14. Two users claim one task; exactly one succeeds.

---

# 20. Security requirements

## Authentication
- Argon2id password hashing.
- Secure session cookies.
- CSRF protection for cookie-authenticated mutations.
- Rate limiting on login, recovery, invitation acceptance, and sensitive endpoints.
- Email verification.
- Session revocation.
- Generic recovery responses that do not reveal account existence.

## Authorization
- Workspace scope on every tenant-owned query.
- Resource-level permission checks on every read/write.
- Protection against insecure direct object references.
- Access revocation on membership removal.
- Explicit workspace context in background jobs.
- Restricted audit-log access.

## Input and content
- Server-side validation.
- Output encoding.
- Rich-text sanitization.
- Protection against SQL injection, XSS, CSRF, unsafe redirects, and path traversal.
- Upload size/type limits and content inspection.

## Operations
- Secrets outside source control and frontend bundles.
- Separate environments and credentials.
- Dependency patching/scanning.
- Encrypted connections and backups.
- Least-privilege database account.
- Security-relevant audit events.

Never log passwords, cookies, tokens, invitation secrets, or private message bodies by default.

---

# 21. Deployment and environments

Maintain:
- Local development.
- Automated test.
- Staging.
- Production.

Each environment has separate database, secrets, email configuration, storage, allowed origins, and logs.

Production processes:
- Flask API behind a production WSGI server such as Gunicorn.
- Vue static build served by a web server/CDN/reverse proxy.
- PostgreSQL managed or self-hosted.
- Background worker.
- Scheduler for periodic reminders/cleanup.
- Private object storage when attachments are enabled.

Do not use Flask's development server in production.

## CI/CD pipeline

1. Install pinned dependencies.
2. Run formatting and linting.
3. Run backend unit tests.
4. Run frontend unit/component tests.
5. Run PostgreSQL integration tests.
6. Build Vue.
7. Run dependency/security checks.
8. Build deployment artifacts.
9. Deploy staging.
10. Run smoke tests.
11. Apply reviewed migrations.
12. Deploy production.
13. Verify health, latency, and error rates.
14. Roll back application if health checks fail.

Use backward-compatible database migrations when old and new application versions may overlap.

## Backups

- Automated PostgreSQL backups.
- Point-in-time recovery where available.
- Encrypted backups.
- Separate backup access.
- Regular restore drills.
- Documented recovery procedure and RPO/RTO.

---

# 22. Observability and performance

Implement early:
- Structured logs.
- Request/correlation IDs.
- Safe user/workspace context.
- Error tracking.
- API latency and error metrics.
- Database connection and slow-query metrics.
- Worker backlog and failure metrics.
- Email delivery failures.
- Storage usage.
- Health and readiness endpoints.

Performance optimization order:
1. Correct query scoping and indexes.
2. Avoid N+1 queries.
3. Paginate large collections.
4. Aggregate dashboard data server-side.
5. Cache stable configuration carefully.
6. Move slow work to background jobs.
7. Add materialized summaries if measured need exists.
8. Add Redis if justified.
9. Add dedicated search if PostgreSQL search is insufficient.
10. Split services only when justified.

A modular monolith plus PostgreSQL should be sufficient for an early product when queries and indexes are sound.

---

# 23. Implementation roadmap

Timeline depends on team size and experience. Deliver vertical slices, not isolated layers that cannot be tested end to end.

## Phase 0 — Product definition

- Confirm roles and permissions.
- Confirm project visibility rules.
- Define task lifecycle and pool claim policy.
- Define membership lifecycle.
- Define timezone/date rules.
- Finalize MVP.
- Create wireframes and user journeys.
- Finalize ERD and API conventions.
- Record architecture decisions.

**Exit:** no unresolved high-impact ambiguity about tenant access or task lifecycle.

## Phase 1 — Repository and technical foundation

Backend:
- Flask app factory.
- Configuration.
- SQLAlchemy.
- Alembic.
- Health endpoint.
- Error handling and logging.
- pytest setup.

Frontend:
- Vue 3 + Vite + TypeScript.
- Tailwind.
- Router and Pinia.
- API client.
- Base layout and design tokens.
- Vitest/Playwright setup.

Database:
- Local PostgreSQL.
- Initial migration.
- Seed script.

**Exit:** Vue calls Flask health endpoint; CI builds frontend and runs tests; fresh DB can be migrated.

## Phase 2 — Authentication and workspaces

Backend:
- User model and password hashing.
- Login/logout/session.
- Workspace and membership.
- Invitations and acceptance.
- `/me` endpoint.
- Workspace context and authorization policies.

Frontend:
- Login/register/recovery.
- Invitation acceptance.
- Workspace creation and switcher.
- User menu and protected navigation.

**Exit:** user can create workspace and invite colleague; non-members cannot access workspace data.

## Phase 3 — People and teams

Backend:
- Member list/search.
- Role changes/removal.
- Team CRUD and memberships.
- Team lead.
- Audit events.

Frontend:
- People directory.
- Invite modal.
- Member detail and role UI.
- Team list/detail.
- Team builder/member management.

**Exit:** team membership requires active workspace membership; removed users lose access.

## Phase 4 — Projects

Backend:
- Project CRUD and unique keys.
- Owner and project membership.
- Project-team associations.
- Visibility policies.
- Lifecycle and archive behavior.

Frontend:
- Project list and filters.
- Project create/edit.
- Project overview.
- Members/teams management.
- Activity summary.

**Exit:** project access is enforced by API and tested.

## Phase 5 — Tasks and execution

Backend:
- Task CRUD.
- Status, priority, assignment.
- Due dates, labels, subtasks.
- Task pool and atomic claim.
- Version concurrency.
- Activity events.

Frontend:
- My Tasks.
- Task list and Kanban.
- Task card/detail modal.
- Create/edit forms.
- Filters.
- Task pool and claim/release.

**Exit:** task lifecycle works in list/board; concurrent claim test passes; unauthorized updates fail.

## Phase 6 — Calendar and milestones

Backend:
- Milestones.
- Calendar query endpoints.
- Date validation.
- Optional dependencies.
- Progress aggregates.

Frontend:
- Month/week calendar.
- Milestone list/timeline.
- Date edit/drag.
- Project progress view.

**Exit:** timezone rules and progress calculations are consistent.

## Phase 7 — Collaboration

Backend:
- Task/project comments.
- Mentions.
- Notification records.
- Outbox processor.
- Email jobs.
- Conversation/message APIs if in scope.

Frontend:
- Comment thread.
- Mention autocomplete.
- Notification menu/page.
- Unread counts.
- Chat UI if included.

**Exit:** notifications are durable, retries do not duplicate them, private discussions do not leak.

## Phase 8 — Search, reporting, attachments

Backend:
- PostgreSQL full-text search.
- Dashboard aggregates.
- Activity pagination.
- File upload/download authorization and scanning.

Frontend:
- Global search.
- Dashboard widgets.
- Activity timeline.
- File upload/list/preview.

**Exit:** search and files enforce permissions; dashboard metrics documented.

## Phase 9 — Hardening and launch

- Authorization audit.
- Security review.
- Load tests.
- Accessibility review.
- Browser/responsive tests.
- Backup restore drill.
- Production deployment.
- Monitoring/alerts.
- Runbooks and user documentation.

**Exit:** critical journeys pass, no known critical/high security issues, restore demonstrated, production alerts active.

---

# 24. First sprint: exact priorities

Do not attempt the full product in sprint one.

### Backend
1. Create Flask app factory.
2. Configure PostgreSQL and SQLAlchemy.
3. Configure Alembic migrations.
4. Add health endpoint.
5. Add centralized error handling.
6. Add structured logging.
7. Configure pytest with PostgreSQL test database.
8. Create initial users/workspaces/memberships migration.

### Frontend
1. Create Vue 3 + Vite + TypeScript app.
2. Configure Tailwind.
3. Configure Router and Pinia.
4. Create API client with centralized error handling.
5. Create auth layout and workspace shell.
6. Build sidebar, header, user menu, responsive navigation.
7. Define design tokens and basic UI components.

### Integration
1. Configure local environment variables.
2. Connect Vue to Flask.
3. Verify cookie/CORS behavior for local topology.
4. Add CI build and tests.
5. Document local startup.
6. Verify fresh database migration.

**Sprint exit:** a developer can clone the project, configure local variables, start PostgreSQL, Flask, and Vue, and use the health endpoint. CI passes. No secrets are committed.

---

# 25. Environment configuration

Backend `.env.example`:

```dotenv
APP_ENV=development
SECRET_KEY=replace-me
DATABASE_URL=postgresql+psycopg://app_user:replace-me@localhost:5432/team_app
SESSION_COOKIE_SECURE=false
SESSION_COOKIE_HTTPONLY=true
SESSION_COOKIE_SAMESITE=Lax
FRONTEND_ORIGIN=http://localhost:5173
MAIL_FROM=noreply@example.test
MAIL_PROVIDER_API_KEY=
OBJECT_STORAGE_BUCKET=
OBJECT_STORAGE_ENDPOINT=
```

Frontend `.env.example`:

```dotenv
VITE_API_BASE_URL=http://localhost:5000/api/v1
```

Never commit real `.env` files. Validate required settings at startup. Use separate secrets per environment. In production, inject secrets from a secret manager or deployment environment. If frontend and API share a site behind a reverse proxy, use relative `/api/v1` requests where practical.

## Developer workflow

Document these steps:

1. Install supported Python and Node versions.
2. Create/activate Python virtual environment.
3. Install backend dependencies.
4. Install frontend dependencies.
5. Start PostgreSQL.
6. Configure local environment variables.
7. Run migrations.
8. Seed development data.
9. Start Flask.
10. Start Vite.
11. Run backend and frontend tests.

Provide task shortcuts for `dev`, `test`, `lint`, `format`, `db-upgrade`, and `seed`.

---

# 26. Non-functional requirements

Suggested initial targets; refine them for the expected usage and budget.

| Area | Initial target |
|---|---|
| Availability | 99.5% monthly early-production target |
| API latency | p95 under 500 ms for common reads |
| Data integrity | No acknowledged mutation lost under normal operation |
| Recovery point | 24 hours or better initially |
| Recovery time | 8 hours or better initially |
| Accessibility | WCAG 2.2 AA target |
| Browser support | Current and previous major versions of major browsers |
| Responsive | Desktop, tablet, mobile |
| Observability | Logs, metrics, request IDs, error tracking |
| Security | Threat model, dependency checks, authorization test coverage |

Accessibility requirements:
- Keyboard navigation and visible focus.
- Semantic controls and labels.
- Screen-reader-friendly status updates.
- Never communicate status only through color.
- Accessible alternative to drag-and-drop.
- Adequate contrast in light and dark themes.

---

# 27. Product decisions to confirm

| Decision | Recommended starting point |
|---|---|
| Project visibility | Explicit policy; members-only for sensitive projects |
| Project owner | One accountable owner plus project managers |
| Task assignee | One primary assignee; watchers separate |
| Task pool | Per-task claim policy; manager-controlled default |
| Task statuses | Fixed semantic statuses for MVP; configurable later |
| Team access | Team membership does not automatically grant project access |
| Tasks outside projects | Yes, for team/workspace work |
| Comments | Author can edit; deletion is soft and audited |
| Chat | Project channels and direct messages first |
| Notifications | Durable in-app first; email as background delivery |
| Timezone | Store instants in UTC; use user timezone for display |
| Deletion | Archive by default; controlled permanent deletion |
| Progress | Count eligible non-archived tasks; define exclusions |
| Subtasks | Full tasks with parent relationship if they need assignment/reporting |
| Dependencies | Defer unless required for first release |
| Real-time | Polling first, SSE/WebSockets later |

---

# 28. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Route handlers become huge | Application services and domain modules |
| Frontend state duplicated | Server-state cache; Pinia only for global client state |
| Cross-workspace data leak | Workspace-scoped queries, composite constraints, authorization tests |
| Internal fields leak through API | Explicit response schemas/DTOs |
| Double task claim | Atomic conditional update and concurrency test |
| Lost concurrent edits | Version/ETag optimistic concurrency |
| Notifications lost | Transactional outbox and idempotent consumers |
| Migration breaks deployment | Backward-compatible migrations and staging |
| Scope becomes too large | Vertical slices and explicit MVP |
| Inconsistent visual design | Design tokens and shared components |
| Slow dashboards | Aggregates, indexes, pagination, measured caching |
| Private file exposure | Private storage and per-download authorization |
| Premature microservices | Keep modular monolith until justified |

---

# 29. Definition of done

A feature is not done just because its screen renders. It must include:

- User story and acceptance criteria.
- Database migration.
- Backend model and validation.
- Application service and business rules.
- Authorization policy.
- API endpoint and documented schema.
- Frontend page/components.
- Loading, empty, error, and success states.
- Activity/audit behavior where relevant.
- Notification behavior where relevant.
- Unit and integration tests.
- E2E coverage for critical workflows.
- Accessibility check.
- Logging/observability.
- Updated documentation.

---

# 30. Final implementation order

1. **Foundation:** Flask app factory, Vue/Vite, Tailwind, PostgreSQL, migrations, CI.
2. **Identity:** users, sessions, workspaces, memberships, invitations.
3. **Organization:** people, teams, team membership.
4. **Planning:** projects, owners, participants, milestones.
5. **Execution:** tasks, statuses, assignment, task pool, Kanban/list/calendar.
6. **Collaboration:** comments, notifications, activity, chat.
7. **Discovery:** search and dashboards.
8. **Production readiness:** security, observability, backups, performance, accessibility.

The separation of responsibilities should remain stable:

- **Flask** owns business rules, API contracts, and authorization.
- **PostgreSQL** owns durable data and relational integrity.
- **Vue** owns presentation, navigation, and user interaction.
- **Tailwind** owns styling and responsive visual consistency.
- **Background workers** own slow/retryable side effects.

This gives you a maintainable foundation without locking you into a cloud provider or premature distributed architecture.
