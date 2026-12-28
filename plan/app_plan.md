# Team & Project Management Platform
## Full-Stack Product and Engineering Plan

**Document type:** Stack-independent product and technical blueprint  
**Status:** Planning baseline  
**Version:** 1.0  
**Scope:** Multi-user team and project management application  
**Technology stance:** Intentionally independent of programming language, framework, database, hosting provider, and vendor.

---

# 1. Executive summary

Build a collaborative workspace where organizations can manage people, teams, projects, tasks, schedules, and conversations in one place.

The product should support three primary workspace roles:

- **Admin:** governs the workspace, membership, teams, configuration, and access.
- **Manager:** organizes teams and projects, assigns work, monitors delivery, and coordinates people.
- **Member:** participates in projects, manages assigned work, communicates, and reports progress.

The application should provide:

1. A workspace dashboard with role-appropriate summaries.
2. Organization and team membership management.
3. Projects with ownership, participants, milestones, and status.
4. Tasks with assignment, status, priority, dates, dependencies, labels, and comments.
5. Multiple task views: Kanban, list, and calendar.
6. A shared task pool for unassigned or claimable work.
7. Project and task discussions, plus workspace communication.
8. Notifications and activity history.
9. Search across the workspace.
10. User preferences, including theme and notification preferences.

The system should be designed around a clear domain model, explicit authorization, auditable state changes, and durable relationships between entities. The first release can be a modular monolith; the domain boundaries should still allow services to be separated later if scale or organizational needs justify it.

---

# 2. Product goals and non-goals

## 2.1 Goals

- Make ownership and status of work visible.
- Reduce coordination overhead between managers and members.
- Make it easy to understand what needs attention today and next.
- Support both structured project delivery and flexible team task intake.
- Preserve a reliable history of important changes.
- Ensure users only see and modify information they are authorized to access.
- Provide a usable experience on desktop and mobile-sized screens.
- Keep the data model portable across relational databases and other persistence technologies.

## 2.2 Non-goals for the initial release

These can be considered later without blocking the core product:

- Billing, subscriptions, and invoicing.
- Public project portals and external client accounts.
- Advanced portfolio financial management.
- Resource capacity optimization and automated workload balancing.
- Native desktop or mobile applications.
- Real-time video or voice meetings.
- Complex workflow automation builders.
- Enterprise single sign-on and advanced directory synchronization.
- AI-generated project plans or task descriptions.
- Full offline editing with conflict-free synchronization.

---

# 3. Product concepts and terminology

| Term | Definition |
|---|---|
| Workspace | A tenant boundary containing users, teams, projects, settings, and workspace-level data. |
| User | A human identity that can access one or more workspaces. |
| Membership | A user's participation in a workspace, including workspace role and status. |
| Team | A group of workspace members that collaborates on work. |
| Project | A time-bounded or ongoing body of work with an owner, participants, tasks, and milestones. |
| Project membership | A user's participation in a project and their project-level role. |
| Task | A unit of work with status, priority, dates, ownership, and optional project association. |
| Task pool | A collection or view of available tasks that are not currently assigned, or are explicitly marked as claimable. |
| Milestone | A meaningful project checkpoint or target date. |
| Comment | A message attached to a task, project, or other discussion context. |
| Conversation | A communication channel, such as a project channel or direct conversation. |
| Activity event | A durable record that something meaningful happened in the workspace. |
| Notification | A user-specific delivery record that alerts a person to an event. |
| Label | A reusable classification that can be applied to tasks and projects. |

**Important distinction:** A user identity is not the same thing as workspace membership. A user may belong to multiple workspaces, with a different role in each.

---

# 4. User roles and authorization model

Use role-based access control as the baseline, with resource-level checks layered on top. Do not rely on hiding buttons in the user interface as an authorization mechanism.

## 4.1 Workspace roles

### Admin

Can:

- View and manage workspace settings.
- Invite, deactivate, and remove workspace members.
- Change workspace roles.
- Create, edit, archive, and delete teams.
- Manage team membership.
- View and manage all workspace projects and tasks, subject to retention and audit policies.
- Configure workspace-wide labels and settings.
- Review workspace activity and administrative audit events.

### Manager

Can:

- Create and manage projects they own or are authorized to manage.
- Add project participants.
- Create and assign tasks within authorized projects.
- Manage team work relevant to their permissions.
- View project and team progress.
- Manage milestones and project-level discussions.
- Reassign work within the scope of their projects.

A manager should not automatically receive workspace-administration powers.

### Member

Can:

- View projects and teams they have access to.
- View and update tasks assigned to them.
- Create tasks where allowed.
- Comment and participate in authorized discussions.
- Claim tasks from a task pool if the task is claimable and policy permits.
- Update their own profile and preferences.
- View relevant team and project calendars.

## 4.2 Resource-level roles

Workspace role alone is not sufficient. Add scoped membership and ownership checks.

| Resource | Possible access rules |
|---|---|
| Team | Team members can view; team leads can manage team work; admins can administer. |
| Project | Project members can view; project owner and authorized managers can manage; admins can administer. |
| Task | Access inherited from its project or team context, with explicit exceptions for workspace-level tasks. |
| Conversation | Only conversation members and authorized workspace administrators can access. |
| File | Access follows the parent resource and file-sharing policy. |

## 4.3 Authorization principles

1. Every request is authenticated before resource access is evaluated.
2. Every resource query is scoped to the active workspace.
3. Every mutation checks both role and resource-level permission.
4. A user cannot gain access by guessing an identifier.
5. Removing a user from a project revokes access to project-only conversations and files unless another valid access path exists.
6. Admin access should be explicit and auditable.
7. Sensitive actions should record actor, target, time, and relevant before/after state.
8. The backend is authoritative; client-side checks are only for usability.

---

# 5. Functional modules

## 5.1 Authentication and account

Capabilities:

- Register or receive an invitation.
- Sign in and sign out.
- Verify email address.
- Recover access.
- Manage profile information.
- Manage password or external identity credentials.
- View and revoke active sessions where supported.
- Select an active workspace.
- Configure language, timezone, theme, and notification preferences.

Key rules:

- Email identity should be unique according to the chosen identity policy.
- Workspace membership is separate from authentication.
- Deactivated membership must prevent workspace access even if the user can still authenticate elsewhere.
- Invitation tokens must be random, single-use, time-limited, and stored securely.

## 5.2 Workspace management

Capabilities:

- Create a workspace.
- Edit workspace name, description, logo, timezone, and preferences.
- Invite members.
- Change member roles.
- Suspend or remove members.
- View workspace directory.
- Configure defaults such as task statuses, priorities, and allowed file types.

## 5.3 Teams and people

Capabilities:

- Create and edit teams.
- Assign a team lead.
- Add and remove team members.
- View team directory and workload.
- View team projects and tasks.
- Search people by name, email, team, or role.
- View a member profile and their relevant work.

Rules:

- A team belongs to exactly one workspace.
- A user may belong to multiple teams in the same workspace.
- A team lead must be an active workspace member and preferably a team member.
- Team membership does not automatically grant access to every project unless the project policy explicitly enables team-based access.

## 5.4 Projects

Project fields:

- Name and description.
- Project key or short code.
- Owner.
- Status.
- Start date and target date.
- Priority or importance.
- Participating teams.
- Project members.
- Progress summary.
- Optional cover image.
- Created and updated timestamps.
- Archive state.

Project statuses should be configurable, but a sensible initial lifecycle is:

`Draft → Planned → Active → On hold → Completed → Archived`

Rules:

- Every project belongs to one workspace.
- Every project has one accountable owner.
- A project can include multiple teams and users.
- Project tasks belong to the same workspace as the project.
- Archiving a project should normally prevent new work while retaining historical access.
- Deletion should be soft deletion or archival by default.

## 5.5 Tasks

Task fields:

- Title and description.
- Workspace.
- Optional project.
- Optional team context.
- Creator.
- Assignee.
- Status.
- Priority.
- Start date and due date.
- Estimate and actual effort, if enabled.
- Labels.
- Parent task.
- Position/order within a view.
- Completion timestamp.
- Created and updated timestamps.
- Archived/deleted state.

Suggested default statuses:

`Backlog → Todo → In progress → In review → Blocked → Done`

The status model should be configurable per workspace or project, while retaining a normalized internal meaning where possible.

Suggested priorities:

`Low → Normal → High → Urgent`

Rules:

- A task can exist without a project, for example in a team task pool.
- A task may have one primary assignee in the first release.
- Multiple collaborators can be added later without changing the primary assignment concept.
- A task due date must not be earlier than its start date unless the product explicitly permits historical corrections.
- Completing a task records a completion timestamp.
- Reopening a task clears or supersedes the prior completion state without deleting history.
- Parent-child relationships must not create cycles.
- A task cannot depend on itself.
- Task dependencies should be checked for cycles if dependency support is enabled.

## 5.6 Task pool

The task pool is a workflow, not necessarily a separate task table.

A task can be available in the pool when:

- It has no assignee, and
- Its pool visibility is enabled, and
- It is not completed, archived, or otherwise unavailable.

Recommended explicit fields:

- `pool_state`: not_in_pool, available, claimed.
- `claim_policy`: manager_assigns, member_can_claim, approval_required.
- `claimed_by_user_id`, optional.
- `claimed_at`, optional.

Claim workflow:

1. A user opens the available task pool.
2. The system checks workspace and resource access.
3. The user requests to claim a task.
4. The backend performs an atomic claim operation.
5. If the task is still available, the assignee and claim state are updated.
6. An activity event is recorded.
7. The task creator, manager, or relevant watchers are notified.
8. If another user claimed it first, the request fails cleanly and the client refreshes the task.

Never implement claiming as a client-only read followed by a separate unprotected write. The claim must be atomic to avoid two users claiming the same task.

## 5.7 Kanban, list, and calendar views

These are projections over the same task data, not separate task stores.

### Kanban

- Columns represent statuses.
- Cards show title, assignee, priority, due date, and labels.
- Dragging a card requests a status update.
- Reordering cards updates a stable position field scoped to the relevant board and column.
- The backend validates allowed status transitions.

### List

- Sort and filter by project, team, assignee, status, priority, label, and date.
- Support pagination or cursor-based loading.
- Allow authorized inline edits.
- Preserve user-selected filters where practical.

### Calendar

- Display tasks with start and due dates.
- Support month, week, and day views.
- Dragging a task to another date updates the relevant date field after permission and validation checks.
- Timezone handling must be explicit.
- All-day dates should be represented as dates rather than ambiguous midnight timestamps.

## 5.8 Milestones

Capabilities:

- Create milestones within a project.
- Set target date and description.
- Link tasks to milestones.
- Mark milestone state.
- Show milestone progress based on linked tasks or manual completion.

Rules:

- A milestone belongs to one project.
- A milestone and its linked tasks must share a workspace and project context.
- Milestone progress calculation must be documented and consistent.
- Do not silently treat a milestone as completed merely because its date has passed.

## 5.9 Comments and discussions

Support comments on tasks and projects in the initial release.

Comment capabilities:

- Create, edit, and delete own comments according to policy.
- Mention workspace users.
- Attach files if file support is enabled.
- Display edit history or an edited indicator.
- Notify mentioned users and relevant subscribers.
- Retain deletion metadata for audit and moderation where required.

A comment should reference one parent context at a time, such as a task or project. Avoid a polymorphic parent reference if the chosen database cannot enforce its integrity cleanly. Separate task comments and project comments, or use a well-designed discussion-thread abstraction with explicit constraints.

## 5.10 Chat and conversations

Recommended initial model:

- Workspace channels.
- Project channels.
- Direct conversations.
- Conversation participants.
- Messages.
- Message attachments.
- Read state per participant.

Capabilities:

- Send and receive messages.
- Show message history.
- Show unread counts.
- Mention people.
- Add attachments.
- Edit or delete own messages according to policy.
- Search messages within authorized conversations.

Rules:

- A user can only read messages in conversations they belong to.
- Project channel access should follow project membership unless explicitly configured otherwise.
- Direct conversations require explicit participants.
- Read state is per participant, not a global property of a message.
- Message ordering should use server-generated timestamps and a stable tie-breaker.

For the first release, ordinary HTTP APIs with periodic refresh may be enough. Add real-time transport later without changing the core message model.

## 5.11 Notifications

Notification categories:

- Task assigned.
- Task reassigned.
- Task due soon or overdue.
- Task status changed.
- Task comment added.
- User mentioned.
- Project member added or removed.
- Project milestone approaching or completed.
- Conversation message received.
- Workspace invitation.
- Administrative action affecting the user.

A notification should include:

- Recipient.
- Event type.
- Actor, when applicable.
- Related resource.
- Created time.
- Read time.
- Optional delivery channel and delivery status.

In-app notifications should be durable. Email or push delivery should be handled separately from the creation of the underlying notification.

## 5.12 Activity and audit history

Activity feed examples:

- Project created.
- Task created.
- Assignee changed.
- Due date changed.
- Status changed.
- Comment added.
- Member invited.
- User role changed.
- Team membership changed.

Distinguish:

- **Activity feed:** useful collaboration history.
- **Audit log:** security- and administration-relevant record, with stricter retention and access rules.

Store structured event data, not only preformatted text. The UI can render human-readable descriptions from event type and payload.

## 5.13 Search

Search across authorized:

- Projects.
- Tasks.
- People.
- Teams.
- Conversations and messages, if enabled.
- Comments, if enabled.

Search must enforce the same access rules as direct resource reads. A search result must never leak the title, snippet, or metadata of an inaccessible resource.

Start with database-native search or indexed fields. Introduce a dedicated search engine only when scale or quality requirements justify it.

## 5.14 Preferences and themes

User preferences:

- Light, dark, or system theme.
- Language.
- Timezone.
- Date format.
- Notification preferences.
- Default landing page.
- Preferred task view.

Workspace preferences:

- Default statuses and priorities.
- Workspace timezone.
- Invitation policy.
- File limits.
- Project visibility defaults.

Theme preference is a user preference, not a workspace permission.

---

# 6. Domain model and data entities

The following model is relational in spirit but can be implemented using any persistence technology that can preserve the required relationships and constraints.

## 6.1 Identity and workspace entities

### User

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary identity key. |
| email | Email address | Unique under identity policy. |
| display_name | Text | Required. |
| avatar_url | Optional URL/reference | Prefer managed file reference. |
| password_credential_ref | Optional reference | Keep secrets in a secure credential system. |
| email_verified_at | Timestamp | Nullable until verified. |
| account_status | Enum | active, pending, suspended, deleted. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

### Workspace

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| name | Text | Required. |
| slug | Text | Unique human-readable key. |
| description | Text | Optional. |
| logo_file_id | Optional identifier | References managed file. |
| timezone | IANA timezone | Workspace default. |
| status | Enum | active, suspended, archived. |
| created_by_user_id | User reference | Creator. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

### WorkspaceMembership

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| user_id | User reference | Required. |
| role | Enum | admin, manager, member. |
| membership_status | Enum | invited, active, suspended, removed. |
| invited_by_user_id | User reference | Nullable for imports/system flows. |
| joined_at | Timestamp | Nullable until accepted. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

Constraints:

- Unique `(workspace_id, user_id)`.
- All workspace-owned entities must reference a valid workspace.
- A workspace must retain at least one active admin.
- Role changes must be audited.

### Invitation

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| email | Email address | Invite target. |
| proposed_role | Enum | admin, manager, member. |
| token_hash | Secure token hash | Never store raw token. |
| invited_by_user_id | User reference | Required. |
| expires_at | Timestamp | Required. |
| accepted_at | Timestamp | Nullable. |
| revoked_at | Timestamp | Nullable. |
| created_at | Timestamp | Server-generated. |

## 6.2 Teams

### Team

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| name | Text | Required. |
| description | Text | Optional. |
| lead_user_id | User reference | Optional; must be an active workspace member. |
| status | Enum | active, archived. |
| created_by_user_id | User reference | Required. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

### TeamMembership

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Enables tenant consistency checks. |
| team_id | Team reference | Required. |
| user_id | User reference | Required. |
| team_role | Enum | lead, member. |
| joined_at | Timestamp | Required. |
| created_at | Timestamp | Server-generated. |

Constraints:

- Unique `(team_id, user_id)`.
- The team and user membership must belong to the same workspace.
- A user must have active workspace membership before joining a team.

## 6.3 Projects

### Project

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| project_key | Text | Unique within workspace. |
| name | Text | Required. |
| description | Rich text/plain text | Define sanitization policy. |
| owner_user_id | User reference | Accountable owner. |
| status | Enum | draft, planned, active, on_hold, completed, archived. |
| priority | Enum | low, normal, high, urgent. |
| start_date | Date | Nullable. |
| target_date | Date | Nullable. |
| visibility | Enum | workspace, members_only, team_scoped. |
| created_by_user_id | User reference | Required. |
| archived_at | Timestamp | Nullable. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

### ProjectMembership

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Tenant consistency. |
| project_id | Project reference | Required. |
| user_id | User reference | Required. |
| project_role | Enum | owner, manager, contributor, viewer. |
| added_by_user_id | User reference | Required. |
| joined_at | Timestamp | Required. |
| created_at | Timestamp | Server-generated. |

Constraints:

- Unique `(project_id, user_id)`.
- Project owner must be an active workspace member.
- Project members must be active workspace members.
- Project owner should also have a project membership record or be treated consistently by the authorization layer.

### ProjectTeam

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Tenant consistency. |
| project_id | Project reference | Required. |
| team_id | Team reference | Required. |
| added_at | Timestamp | Server-generated. |

Constraints:

- Unique `(project_id, team_id)`.
- Project and team must belong to the same workspace.
- Team association does not automatically grant individual access unless the project's access policy says so.

### Milestone

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| project_id | Project reference | Required. |
| name | Text | Required. |
| description | Text | Optional. |
| due_date | Date | Optional. |
| status | Enum | upcoming, at_risk, completed, cancelled. |
| completed_at | Timestamp | Nullable. |
| position | Number | Ordering within project. |
| created_by_user_id | User reference | Required. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |

## 6.4 Tasks

### Task

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| project_id | Optional project reference | Null for workspace/team pool tasks. |
| team_id | Optional team reference | Context or ownership group. |
| milestone_id | Optional milestone reference | Must match project context. |
| parent_task_id | Optional task reference | Subtask hierarchy. |
| title | Text | Required. |
| description | Text | Optional. |
| status_id | Task status reference | Prefer configurable status entity. |
| priority | Enum | low, normal, high, urgent. |
| creator_user_id | User reference | Required. |
| assignee_user_id | Optional user reference | Primary assignee. |
| start_date | Date | Optional. |
| due_date | Date | Optional. |
| estimate_minutes | Integer | Optional. |
| actual_minutes | Integer | Optional. |
| pool_state | Enum | not_in_pool, available, claimed. |
| claim_policy | Enum | manager_assigns, member_can_claim, approval_required. |
| claimed_by_user_id | Optional user reference | Nullable. |
| claimed_at | Timestamp | Nullable. |
| position | Number | Ordering within board/list context. |
| completed_at | Timestamp | Nullable. |
| archived_at | Timestamp | Nullable. |
| created_at | Timestamp | Server-generated. |
| updated_at | Timestamp | Server-generated. |
| version | Integer | Optimistic concurrency control. |

Important constraints:

- `workspace_id` must match project, team, milestone, creator, and assignee workspace context.
- `milestone_id` must belong to `project_id`.
- A task with `pool_state = available` should normally have no assignee.
- A task with `pool_state = claimed` must have a valid claimant and claim timestamp.
- A task cannot be its own parent.
- Parent task hierarchy must not contain cycles.
- `completed_at` should be set when the task enters a completed status.
- Date and effort fields must be validated on the server.

### TaskStatus

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| project_id | Optional project reference | Null for workspace defaults. |
| name | Text | Display name. |
| semantic_category | Enum | backlog, todo, active, review, blocked, done. |
| position | Number | Column order. |
| is_terminal | Boolean | Whether this status represents completion. |
| is_default | Boolean | Default status for new tasks. |
| is_active | Boolean | Retain historical statuses after deactivation. |

A simpler implementation may use a fixed enum for the first release. If statuses are configurable, use a status entity and preserve semantic category for reporting.

### TaskDependency

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| task_id | Task reference | The dependent task. |
| depends_on_task_id | Task reference | The prerequisite task. |
| dependency_type | Enum | blocks, relates_to. |
| created_by_user_id | User reference | Required. |
| created_at | Timestamp | Server-generated. |

Constraints:

- Unique `(task_id, depends_on_task_id, dependency_type)`.
- A task cannot depend on itself.
- Both tasks must belong to the same workspace.
- Blocking dependencies should be cycle-checked.

### TaskLabel and Label

**Label**

- id
- workspace_id
- name
- color_token
- created_by_user_id
- created_at

**TaskLabel**

- workspace_id
- task_id
- label_id
- created_at

Constraints:

- Unique `(task_id, label_id)`.
- Label and task must belong to the same workspace.

### TaskWatcher

- id
- workspace_id
- task_id
- user_id
- created_at

A watcher receives relevant task notifications without being the task's assignee. Unique `(task_id, user_id)`.

### TaskAttachment

- id
- workspace_id
- task_id
- file_id
- uploaded_by_user_id
- created_at

## 6.5 Comments and conversations

### TaskComment

- id
- workspace_id
- task_id
- author_user_id
- body
- edited_at
- deleted_at
- created_at
- updated_at

### ProjectComment

- id
- workspace_id
- project_id
- author_user_id
- body
- edited_at
- deleted_at
- created_at
- updated_at

If a unified comment model is chosen, enforce exactly one valid parent context and validate it at the persistence boundary.

### Conversation

| Field | Type / meaning | Notes |
|---|---|---|
| id | Identifier | Primary key. |
| workspace_id | Workspace reference | Required. |
| conversation_type | Enum | workspace_channel, project_channel, direct. |
| project_id | Optional project reference | Required for project channel. |
| name | Text | Required for named channels. |
| created_by_user_id | User reference | Required. |
| created_at | Timestamp | Server-generated. |
| archived_at | Timestamp | Nullable. |

### ConversationParticipant

- id
- workspace_id
- conversation_id
- user_id
- participant_role
- joined_at
- left_at
- last_read_message_id
- last_read_at

Constraints:

- Unique active membership per `(conversation_id, user_id)`.
- Conversation and participant must belong to the same workspace.

### Message

- id
- workspace_id
- conversation_id
- sender_user_id
- body
- reply_to_message_id
- edited_at
- deleted_at
- created_at
- updated_at
- sequence_number

Use a stable message ordering key. Do not rely exclusively on client clocks.

### MessageAttachment

- id
- workspace_id
- message_id
- file_id
- uploaded_by_user_id
- created_at

## 6.6 Files

### FileObject

- id
- workspace_id
- storage_key
- original_filename
- media_type
- byte_size
- checksum
- uploaded_by_user_id
- scan_status
- created_at
- deleted_at

Store file content in object storage or an equivalent file service; store metadata and access relationships in the application data store.

Do not expose permanent public storage URLs for private workspace files. Use authorization-controlled downloads or short-lived signed access links.

## 6.7 Notifications, activity, and audit

### Notification

- id
- workspace_id
- recipient_user_id
- event_type
- actor_user_id
- resource_type
- resource_id
- title
- body
- read_at
- created_at
- delivery_state

### ActivityEvent

- id
- workspace_id
- actor_user_id
- event_type
- resource_type
- resource_id
- payload
- occurred_at
- correlation_id

### AuditLog

- id
- workspace_id
- actor_user_id
- action
- target_type
- target_id
- before_state
- after_state
- request_id
- ip_metadata, if policy permits
- occurred_at

Audit logs should be append-only from the application's perspective and access-controlled separately from ordinary activity feeds.

## 6.8 User preferences and configuration

### UserPreference

- id
- user_id
- active_workspace_id
- theme
- locale
- timezone
- date_format
- default_landing_view
- notification_preferences
- updated_at

### WorkspaceSetting

- id
- workspace_id
- setting_key
- setting_value
- updated_by_user_id
- updated_at

Use validated, versioned setting schemas rather than accepting arbitrary unvalidated configuration objects.

---

# 7. Entity relationship overview

## 7.1 Core relationships

| Parent | Relationship | Child | Cardinality |
|---|---|---|---|
| User | has | WorkspaceMembership | 1 to many |
| Workspace | has | WorkspaceMembership | 1 to many |
| Workspace | has | Team | 1 to many |
| Team | has | TeamMembership | 1 to many |
| User | joins | Team | many to many through TeamMembership |
| Workspace | has | Project | 1 to many |
| Project | has | ProjectMembership | 1 to many |
| User | joins | Project | many to many through ProjectMembership |
| Project | associates with | Team | many to many through ProjectTeam |
| Project | has | Milestone | 1 to many |
| Project | contains | Task | 1 to many; task project is optional |
| Team | contextualizes | Task | 1 to many; optional |
| User | creates | Task | 1 to many |
| User | is assigned | Task | 1 to many; optional assignee |
| Task | has | TaskComment | 1 to many |
| Task | has | TaskAttachment | 1 to many |
| Task | has | TaskLabel | 1 to many |
| Task | watches | User | many to many through TaskWatcher |
| Task | depends on | Task | many to many through TaskDependency |
| Conversation | has | Message | 1 to many |
| Conversation | has | ConversationParticipant | 1 to many |
| User | participates in | Conversation | many to many through ConversationParticipant |
| User | receives | Notification | 1 to many |
| Workspace | records | ActivityEvent | 1 to many |

## 7.2 Mermaid ER diagram

The diagram is intentionally focused on the central domain. The full entity inventory above includes supporting tables not shown here.

```mermaid
erDiagram
    USER ||--o{ WORKSPACE_MEMBERSHIP : joins
    WORKSPACE ||--o{ WORKSPACE_MEMBERSHIP : contains

    WORKSPACE ||--o{ TEAM : owns
    TEAM ||--o{ TEAM_MEMBERSHIP : has
    USER ||--o{ TEAM_MEMBERSHIP : joins

    WORKSPACE ||--o{ PROJECT : owns
    USER ||--o{ PROJECT : owns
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

## 7.3 Tenant consistency

Every workspace-owned record should carry `workspace_id`, even when the workspace can be inferred through a parent. This improves query scoping and makes tenant consistency checks explicit.

The backend and persistence layer must enforce that linked records belong to the same workspace. Where possible, use composite foreign keys or equivalent constraints, such as:

- `(workspace_id, project_id)` references a project in that workspace.
- `(workspace_id, user_id)` references an active workspace membership.
- `(workspace_id, team_id)` references a team in that workspace.

This prevents accidental cross-workspace relationships and reduces the impact of identifier-guessing attacks.

---

# 8. Core entity interactions and business workflows

## 8.1 Workspace creation and onboarding

1. A user creates a workspace.
2. The system creates the workspace record.
3. The creator receives an active admin membership.
4. Default settings, task statuses, priorities, and labels are created.
5. The user is redirected to workspace onboarding.
6. The admin invites colleagues.
7. Each invite creates an invitation record and sends an invitation message.
8. Invitee accepts the invitation.
9. The system creates or links the user identity and activates workspace membership.
10. The event is recorded in activity and audit history.

Atomicity requirement: workspace creation and initial admin membership must either both succeed or both fail.

## 8.2 Team creation and membership

1. An authorized admin or manager creates a team.
2. The team is assigned a name and optional lead.
3. The creator adds active workspace members.
4. Team membership records are created.
5. Team members receive notifications if policy enables them.
6. Team activity is recorded.

When a user is removed from a workspace, all team memberships should become inactive or be removed according to the retention policy.

## 8.3 Project creation

1. An authorized user creates a project.
2. The backend validates the user's workspace membership and permissions.
3. The backend assigns a unique project key.
4. The owner is set and project membership is initialized.
5. Optional teams and participants are added.
6. Default project status and task configuration are selected.
7. A project-created activity event is recorded.
8. Participants are notified.

## 8.4 Task creation and assignment

1. An authorized user creates a task.
2. The backend validates project/team context and all referenced users.
3. The task receives a default status and priority.
4. The creator may assign it immediately or add it to the task pool.
5. The task is persisted with an initial version.
6. An activity event is created.
7. The assignee, watchers, or relevant participants receive notifications.

Assignment changes should be explicit events with previous and new assignee values.

## 8.5 Task status transition

1. A user requests a status change.
2. The backend loads the task and checks workspace and resource access.
3. The backend validates the transition against workflow rules.
4. The task version is checked to prevent lost updates.
5. Status, completion timestamp, and updated timestamp are changed.
6. An activity event is appended.
7. Relevant subscribers are notified.
8. Any derived project or milestone summaries are refreshed or recalculated.

## 8.6 Task claim

1. A member requests to claim an available task.
2. The backend checks that the task is visible and claimable.
3. The backend performs a conditional atomic update: only update if the task is still available.
4. If successful, set assignee, claimant, claim timestamp, and pool state.
5. Append an activity event.
6. Notify the task creator or manager.
7. Return the updated task.
8. If the conditional update affects no record, return a conflict response.

## 8.7 Task comment and mention

1. User opens an authorized task.
2. User submits a comment.
3. Backend validates comment length, content, and parent access.
4. Comment is saved.
5. Mentions are parsed and validated against workspace membership and visibility.
6. Activity is recorded.
7. Notifications are created for mentioned users and configured watchers.
8. The comment appears in the task discussion.

## 8.8 Project completion and archival

1. An authorized project owner or manager requests completion.
2. Backend validates required completion conditions, if any.
3. Project status changes to completed.
4. A completion timestamp or status history event is recorded.
5. Participants are notified.
6. Project remains readable according to policy.
7. An authorized user may later archive it.
8. Archiving prevents new work by default but preserves history.

Do not automatically delete project tasks, comments, files, or messages when archiving a project.

## 8.9 Conversation message

1. User submits a message to a conversation.
2. Backend checks active conversation membership.
3. Message is stored with a server-generated ordering key.
4. A message-created event is emitted.
5. Unread state is updated for other participants.
6. Notifications are generated according to user preferences and mention rules.
7. Clients receive the new message through polling or real-time delivery.

## 8.10 Notification lifecycle

1. A domain action emits an event.
2. Notification rules determine recipients.
3. Durable notification records are created.
4. In-app notification count and list are updated.
5. Optional email/push delivery is queued.
6. User opens or marks notification as read.
7. `read_at` is set.
8. Notification remains available until retention policy removes it.

---

# 9. Application architecture

## 9.1 Recommended logical architecture

Start with a **modular monolith**:

- One deployable backend application.
- Clear modules and domain boundaries.
- One primary transactional data store.
- A background job mechanism.
- An object/file storage abstraction.
- A web frontend.
- Optional real-time gateway.

This minimizes early operational complexity while preserving the option to split modules into independent services later.

## 9.2 Logical layers

### Client layer

Responsibilities:

- Render pages and views.
- Manage local UI state.
- Validate basic input for usability.
- Send authenticated requests.
- Display loading, empty, error, and success states.
- Subscribe to real-time updates if supported.

The client is not authoritative for permissions, business rules, or data integrity.

### API/application layer

Responsibilities:

- Authentication and request context.
- Input validation.
- Authorization.
- Application use cases.
- Transaction boundaries.
- Idempotency handling.
- Response shaping.
- Rate limiting.

### Domain layer

Responsibilities:

- Entity invariants.
- Status transition rules.
- Task claim rules.
- Project lifecycle rules.
- Membership rules.
- Domain event definitions.
- Progress calculation policies.

### Persistence layer

Responsibilities:

- Store and retrieve entities.
- Enforce uniqueness and referential integrity.
- Execute transactions.
- Support pagination and filtering.
- Apply tenant scoping.
- Provide concurrency control.

### Background processing layer

Responsibilities:

- Email delivery.
- Notification fan-out.
- Reminder scheduling.
- File scanning.
- Search indexing.
- Data exports.
- Retention and cleanup jobs.

### Infrastructure integrations

- Email provider.
- Object storage.
- Identity provider, if used.
- Real-time transport.
- Search provider, if later needed.
- Observability and error tracking.

## 9.3 Suggested module boundaries

| Module | Owns | Exposes |
|---|---|---|
| Identity | User, credentials, sessions | Authentication and account use cases |
| Workspaces | Workspace, membership, invitation, settings | Workspace lifecycle and access context |
| Teams | Team, team membership | Team management and team directory |
| Projects | Project, project membership, project-team links, milestones | Project lifecycle and participant management |
| Tasks | Task, status, dependencies, labels, watchers | Task creation, assignment, transition, claim |
| Discussions | Comments, conversations, messages | Discussion and messaging use cases |
| Files | File metadata and storage references | Upload, scan, download authorization |
| Notifications | Notification and delivery state | In-app notifications and delivery orchestration |
| Activity | Activity events and audit logs | Activity feed and audit retrieval |
| Search | Search indexes/projections | Authorized search |

A module should not directly mutate another module's internal tables. Use module-level application interfaces and domain events.

---

# 10. API design

The API can be REST, GraphQL, RPC, or another style. The important requirements are stable resource semantics, explicit authorization, validation, versioning, and consistent error handling.

Below is a REST-style example to make the required operations concrete.

## 10.1 API conventions

- Prefix versioned routes, for example `/api/v1`.
- Authenticate every private request.
- Derive the active workspace from a validated workspace context, not an untrusted body field alone.
- Use consistent pagination.
- Use ISO 8601 timestamps and explicit date-only fields.
- Return stable identifiers.
- Use a consistent error envelope.
- Support idempotency keys for retry-prone creation operations.
- Support optimistic concurrency for mutable records.
- Never expose internal secrets or storage credentials.

Example error shape:

```json
{
  "error": {
    "code": "TASK_ALREADY_CLAIMED",
    "message": "This task is no longer available.",
    "request_id": "request-reference",
    "details": {}
  }
}
```

## 10.2 Authentication and account

| Method | Route | Purpose |
|---|---|---|
| POST | `/auth/register` | Register identity, if self-registration is enabled |
| POST | `/auth/login` | Authenticate |
| POST | `/auth/logout` | End session |
| POST | `/auth/refresh` | Refresh session/token where applicable |
| POST | `/auth/password/forgot` | Start recovery |
| POST | `/auth/password/reset` | Complete recovery |
| GET | `/me` | Current user and account summary |
| PATCH | `/me` | Update profile |
| GET | `/me/preferences` | Read preferences |
| PATCH | `/me/preferences` | Update preferences |

## 10.3 Workspace and people

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces` | List user's workspaces |
| POST | `/workspaces` | Create workspace |
| GET | `/workspaces/{workspaceId}` | Read workspace |
| PATCH | `/workspaces/{workspaceId}` | Update workspace |
| GET | `/workspaces/{workspaceId}/members` | List members |
| POST | `/workspaces/{workspaceId}/invitations` | Invite user |
| POST | `/invitations/{token}/accept` | Accept invitation |
| PATCH | `/workspaces/{workspaceId}/members/{userId}` | Change role or membership state |
| DELETE | `/workspaces/{workspaceId}/members/{userId}` | Remove membership |

## 10.4 Teams

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces/{workspaceId}/teams` | List teams |
| POST | `/workspaces/{workspaceId}/teams` | Create team |
| GET | `/teams/{teamId}` | Read team |
| PATCH | `/teams/{teamId}` | Update team |
| POST | `/teams/{teamId}/members` | Add member |
| DELETE | `/teams/{teamId}/members/{userId}` | Remove member |
| PATCH | `/teams/{teamId}/lead` | Set team lead |
| GET | `/teams/{teamId}/workload` | Team work summary |

## 10.5 Projects and milestones

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces/{workspaceId}/projects` | List/filter projects |
| POST | `/workspaces/{workspaceId}/projects` | Create project |
| GET | `/projects/{projectId}` | Read project |
| PATCH | `/projects/{projectId}` | Update project |
| POST | `/projects/{projectId}/members` | Add participant |
| DELETE | `/projects/{projectId}/members/{userId}` | Remove participant |
| POST | `/projects/{projectId}/teams` | Associate team |
| DELETE | `/projects/{projectId}/teams/{teamId}` | Remove team association |
| GET | `/projects/{projectId}/milestones` | List milestones |
| POST | `/projects/{projectId}/milestones` | Create milestone |
| PATCH | `/milestones/{milestoneId}` | Update milestone |
| POST | `/projects/{projectId}/complete` | Complete project |
| POST | `/projects/{projectId}/archive` | Archive project |

## 10.6 Tasks

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces/{workspaceId}/tasks` | Search/filter tasks |
| POST | `/workspaces/{workspaceId}/tasks` | Create task |
| GET | `/tasks/{taskId}` | Read task |
| PATCH | `/tasks/{taskId}` | Update task fields |
| POST | `/tasks/{taskId}/assign` | Assign or reassign |
| POST | `/tasks/{taskId}/transition` | Change status |
| POST | `/tasks/{taskId}/claim` | Atomically claim pool task |
| POST | `/tasks/{taskId}/release` | Return claimed task to pool |
| POST | `/tasks/{taskId}/archive` | Archive task |
| GET | `/tasks/{taskId}/comments` | List comments |
| POST | `/tasks/{taskId}/comments` | Add comment |
| POST | `/tasks/{taskId}/watchers` | Add watcher |
| DELETE | `/tasks/{taskId}/watchers/me` | Stop watching |
| PUT | `/tasks/{taskId}/labels/{labelId}` | Add label |
| DELETE | `/tasks/{taskId}/labels/{labelId}` | Remove label |
| PUT | `/tasks/{taskId}/dependencies/{otherTaskId}` | Add dependency |
| DELETE | `/tasks/{taskId}/dependencies/{otherTaskId}` | Remove dependency |

## 10.7 Conversations and notifications

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces/{workspaceId}/conversations` | List accessible conversations |
| POST | `/workspaces/{workspaceId}/conversations` | Create channel/direct conversation |
| GET | `/conversations/{conversationId}/messages` | Read messages |
| POST | `/conversations/{conversationId}/messages` | Send message |
| PATCH | `/messages/{messageId}` | Edit message |
| DELETE | `/messages/{messageId}` | Delete message |
| POST | `/conversations/{conversationId}/read` | Update read position |
| GET | `/me/notifications` | List notifications |
| POST | `/me/notifications/{notificationId}/read` | Mark one as read |
| POST | `/me/notifications/read-all` | Mark all as read |

## 10.8 Dashboard and search

| Method | Route | Purpose |
|---|---|---|
| GET | `/workspaces/{workspaceId}/dashboard` | Workspace dashboard |
| GET | `/me/dashboard` | Personal dashboard |
| GET | `/workspaces/{workspaceId}/activity` | Workspace activity |
| GET | `/search` | Search authorized resources |

Dashboard endpoints should return aggregates, not require the client to make dozens of unrelated requests.

---

# 11. Important interaction contracts

## 11.1 Task update contract

A task update should support:

- Partial field updates.
- Version or ETag checking.
- Server-side validation.
- Permission checks.
- A single transaction for the task mutation and event/outbox record.

Example conceptual request:

```json
{
  "title": "Prepare release notes",
  "due_date": "2026-10-15",
  "priority": "high",
  "version": 7
}
```

If the stored version is no longer 7, return a conflict response and let the client refresh or resolve the conflict.

## 11.2 Drag-and-drop contract

For Kanban or calendar drag-and-drop:

- The client sends the target status/date and optional position.
- The server validates the target.
- The server validates permissions and allowed transitions.
- The server updates the task atomically.
- The server returns the canonical updated task.
- The client rolls back optimistic UI if the request fails.

Never assume a drag gesture means the backend accepted the change.

## 11.3 Search contract

Search results must be permission-filtered before being returned. If a resource becomes inaccessible, it must disappear from subsequent search results and cached projections.

## 11.4 Real-time event contract

If real-time updates are added, publish events such as:

- `task.created`
- `task.updated`
- `task.assigned`
- `task.status_changed`
- `task.claimed`
- `project.updated`
- `comment.created`
- `message.created`
- `notification.created`

Events should include:

- Event identifier.
- Workspace identifier.
- Event type.
- Resource identifier.
- Actor identifier, when applicable.
- Server timestamp.
- Schema version.
- Minimal payload.

Clients should treat events as signals to update or refetch authorized state, not as permission to trust arbitrary event payloads.

---

# 12. Event-driven interactions and consistency

## 12.1 Domain events

Use domain events to decouple workflows.

Examples:

| Event | Produced by | Consumers |
|---|---|---|
| WorkspaceCreated | Workspaces | Default configuration initializer, activity |
| MemberInvited | Workspaces | Email delivery, activity |
| MemberJoined | Workspaces | Activity, onboarding |
| TeamMemberAdded | Teams | Activity, optional notification |
| ProjectCreated | Projects | Activity, notification |
| ProjectMemberAdded | Projects | Notification, activity |
| TaskCreated | Tasks | Activity, notification, search index |
| TaskAssigned | Tasks | Notification, activity |
| TaskStatusChanged | Tasks | Activity, notification, project summary |
| TaskClaimed | Tasks | Activity, notification |
| CommentCreated | Discussions | Mention processor, notification, activity |
| MessageCreated | Discussions | Unread state, notification, real-time delivery |
| FileUploaded | Files | Malware scan, preview generation |
| NotificationRead | Notifications | Unread aggregate |

## 12.2 Transactional outbox

When a database mutation must reliably trigger downstream work:

1. Update the domain entity.
2. Insert an outbox event in the same transaction.
3. Commit.
4. A background publisher reads unsent outbox events.
5. It publishes the event to internal consumers.
6. Consumers process idempotently.
7. The publisher marks the event as delivered or retries.

This avoids the failure case where the database update succeeds but notification or event publication is lost.

## 12.3 Idempotency

Background jobs and event consumers may run more than once. Use event IDs and idempotency keys to prevent duplicate:

- Notifications.
- Emails.
- Activity entries.
- Search indexing side effects.
- File processing results.

## 12.4 Derived data

Potential derived data:

- Project completion percentage.
- Open task count.
- Overdue task count.
- Member workload.
- Unread notification count.
- Conversation unread count.

Define each metric precisely. For example:

`Project completion percentage = completed non-archived project tasks / all non-archived project tasks × 100`

Decide how subtasks, cancelled tasks, blocked tasks, and tasks without a project affect the calculation. Do not let different screens calculate progress differently.

Derived data may be calculated on demand initially, then materialized or cached when performance requires it.

---

# 13. Data lifecycle and deletion policies

## 13.1 Prefer archive over destructive deletion

For projects, tasks, teams, and conversations:

- Archive by default.
- Preserve references and activity history.
- Hide archived items from normal views unless requested.
- Permit restoration where policy allows.

## 13.2 User removal

When a user leaves a workspace:

- Deactivate or remove workspace membership.
- Remove active team memberships.
- Remove or revoke project memberships.
- Reassign owned projects where necessary.
- Reassign or unassign tasks according to an explicit policy.
- Preserve authored comments and messages where legally and operationally appropriate.
- Retain audit history.
- Revoke active workspace sessions and access tokens.

## 13.3 Account deletion

Define a separate account deletion process:

- Confirm identity and request.
- Determine workspace ownership/admin transfer requirements.
- Remove or anonymize personal data according to applicable law and policy.
- Preserve business records where legally required.
- Ensure deletion propagates to search indexes, caches, exports, and backups according to retention rules.

## 13.4 Retention configuration

Define retention periods for:

- Audit logs.
- Activity events.
- Notifications.
- Deleted comments/messages.
- File objects.
- Invitation records.
- Authentication sessions.
- Backups.

Retention should be configurable by policy and jurisdiction where necessary.

---

# 14. Security and privacy requirements

Security is a foundational requirement, not a later feature.

## 14.1 Authentication

- Use a well-reviewed authentication mechanism.
- Store passwords only using a modern password hashing scheme.
- Protect sessions with secure, HTTP-only cookies when cookie sessions are used.
- Apply CSRF protection where relevant.
- Rate-limit login, password recovery, invitation acceptance, and other sensitive endpoints.
- Support email verification.
- Provide session revocation.
- Avoid revealing whether an email address exists during recovery flows.

## 14.2 Authorization

- Enforce workspace scoping on every query.
- Enforce resource-level permissions on every read and write.
- Prevent insecure direct object reference vulnerabilities.
- Test access after membership removal.
- Test cross-workspace identifiers.
- Ensure background jobs use explicit workspace context.
- Restrict audit-log access.

## 14.3 Input and content security

- Validate all inputs on the server.
- Encode output according to rendering context.
- Sanitize rich text and HTML.
- Protect against SQL/NoSQL injection.
- Protect against cross-site scripting.
- Protect against request forgery and unsafe redirects.
- Limit payload size and upload size.
- Validate file type using content inspection, not only filename extension.

## 14.4 File security

- Store private files outside the public web root.
- Scan uploads for malware.
- Apply access checks on every download.
- Use short-lived signed URLs where appropriate.
- Prevent path traversal.
- Set download content disposition safely.
- Keep file metadata separate from storage credentials.

## 14.5 Privacy

- Collect only necessary personal information.
- Provide clear workspace visibility settings.
- Do not expose private conversations to unrelated workspace members.
- Avoid leaking sensitive resource metadata in notifications, search snippets, or logs.
- Document data export and deletion processes.
- Define data residency and backup policies before enterprise deployment.

## 14.6 Operational security

- Keep secrets out of source control and client bundles.
- Rotate credentials.
- Separate development, test, staging, and production environments.
- Patch dependencies.
- Maintain backups and test restoration.
- Record security-relevant administrative events.
- Monitor unusual authentication and authorization failures.

---

# 15. Non-functional requirements

Set measurable targets before production. Suggested initial targets:

| Area | Initial target |
|---|---|
| Availability | 99.5% monthly for an early production release |
| API latency | p95 under 500 ms for common reads, excluding large searches/exports |
| UI performance | Core workspace view usable within a few seconds on a typical broadband connection |
| Data integrity | No acknowledged task/project mutation lost under normal operation |
| Recovery point objective | 24 hours or better initially |
| Recovery time objective | 8 hours or better initially |
| Accessibility | WCAG 2.2 AA target |
| Browser support | Current and previous major versions of major browsers |
| Responsive design | Desktop, tablet, and mobile layouts |
| Observability | Centralized logs, metrics, tracing/correlation IDs, and error reporting |
| Security | Threat model, dependency scanning, and authorization test coverage |

These are starting targets, not guarantees. Adjust them to product criticality and operating budget.

## 15.1 Performance

- Paginate large task, message, and activity collections.
- Avoid N+1 queries.
- Index common filters and relationship lookups.
- Use server-side dashboard aggregates.
- Cache carefully and invalidate on relevant events.
- Avoid loading full conversation history by default.
- Use cursor pagination for frequently changing feeds.

## 15.2 Reliability

- Use database transactions for multi-entity operations.
- Use optimistic concurrency for collaborative editing.
- Use idempotent background jobs.
- Retry transient integration failures with backoff.
- Provide graceful handling of partial service outages.
- Back up data and regularly test restoration.

## 15.3 Accessibility

- Full keyboard navigation.
- Visible focus states.
- Semantic controls and labels.
- Screen-reader-friendly status and notification updates.
- Do not communicate status only through color.
- Accessible drag-and-drop alternatives, such as move menus.
- Adequate contrast in light and dark themes.

---

# 16. User interface and navigation plan

Suggested primary navigation:

1. **Dashboard**
2. **My Tasks**
3. **Projects**
4. **Task Pool**
5. **Calendar**
6. **Teams**
7. **People**
8. **Chat**
9. **Notifications**
10. **Workspace Settings** (authorized roles only)

## 16.1 Dashboard

Admin dashboard:

- Workspace member count.
- Active teams.
- Active projects.
- Workload and overdue summaries.
- Recent activity.
- Pending invitations.
- Administrative alerts.

Manager dashboard:

- Owned or managed projects.
- Tasks requiring attention.
- Overdue tasks.
- Team workload.
- Upcoming milestones.
- Recent project activity.

Member dashboard:

- My tasks.
- Tasks due soon.
- Overdue tasks.
- Tasks recently assigned or updated.
- Upcoming calendar items.
- Unread messages and notifications.

## 16.2 Project detail

Tabs or sections:

- Overview.
- Board.
- List.
- Calendar.
- Milestones.
- Members and teams.
- Discussion.
- Files.
- Activity.

## 16.3 Task detail

Include:

- Title and description.
- Status and priority.
- Assignee and creator.
- Project and team context.
- Start and due dates.
- Labels.
- Dependencies and subtasks.
- Comments.
- Attachments.
- Activity history.
- Watcher controls.

## 16.4 People and team views

People directory:

- Search and filters.
- Name, role, teams, and status.
- Profile summary.
- Relevant workload, subject to permission.

Team detail:

- Team lead.
- Members.
- Projects.
- Tasks.
- Workload.
- Team activity.

## 16.5 Global interaction states

Every data-driven screen should define:

- Loading state.
- Empty state.
- Error state.
- Permission-denied state.
- Stale-data/conflict state.
- Success feedback.
- Confirmation for destructive or high-impact actions.

---

# 17. Reporting and metrics

Start with a small set of transparent metrics.

## Workspace metrics

- Active members.
- Active teams.
- Active projects.
- Open tasks.
- Overdue tasks.
- Tasks completed over a selected period.

## Project metrics

- Task completion percentage.
- Open, blocked, and overdue task counts.
- Milestone status.
- Tasks by status.
- Recent activity.

## Team metrics

- Tasks assigned by member.
- Open tasks by status.
- Overdue tasks.
- Work completed over a period.

## Personal metrics

- My open tasks.
- My overdue tasks.
- My upcoming due dates.
- Recently completed tasks.

Avoid using simplistic productivity metrics to rank employees. Counts and completion rates are context-dependent and can create harmful incentives. Present operational indicators as planning information, not as a measure of personal worth.

---

# 18. Testing strategy

## 18.1 Unit tests

Test domain rules:

- Role permissions.
- Project lifecycle transitions.
- Task status transitions.
- Task claim eligibility.
- Due-date validation.
- Parent-task cycle prevention.
- Dependency cycle prevention.
- Progress calculations.
- Notification recipient rules.

## 18.2 Integration tests

Test:

- Workspace creation with initial admin membership.
- Invitation acceptance.
- Team membership changes.
- Project creation with participants.
- Task assignment and reassignment.
- Task claiming under concurrency.
- Task status transition and activity event.
- Comment creation and mentions.
- Message creation and unread state.
- Notification creation and read state.
- File upload, scan, and authorized download.

## 18.3 Authorization tests

Create a matrix across:

- Admin, manager, and member.
- Workspace member and non-member.
- Project member and non-member.
- Team member and non-member.
- Task assignee and non-assignee.
- Conversation participant and non-participant.
- Active and removed membership.

Test both allowed and denied access for reads, writes, search, files, and background operations.

## 18.4 End-to-end tests

Critical journeys:

1. Create workspace and invite member.
2. Accept invitation and sign in.
3. Create team and add members.
4. Create project and add participants.
5. Create tasks and assign work.
6. Move tasks across Kanban statuses.
7. Claim an available pool task.
8. Add comments and mention users.
9. Send a conversation message.
10. Receive and mark notifications read.
11. View calendar and update a due date.
12. Archive a project.
13. Remove a member and verify access revocation.

## 18.5 Non-functional tests

- Load and stress tests.
- Concurrent task claims.
- Concurrent task edits.
- Large workspace pagination.
- Search authorization.
- File upload limits.
- Backup restoration.
- Accessibility audits.
- Cross-browser and responsive testing.

---

# 19. Delivery roadmap

Build in vertical slices so every phase produces a usable, testable application.

## Phase 0 — Product definition and foundations

Deliverables:

- Confirm product terminology and policies.
- Finalize role/permission matrix.
- Define task lifecycle and project lifecycle.
- Define workspace visibility model.
- Define initial data model and migration strategy.
- Establish design system and navigation.
- Threat model and privacy baseline.
- Choose stack only after the domain and operational requirements are clear.

Exit criteria:

- Major workflows and authorization rules are documented.
- Entity relationships are reviewed.
- No unresolved ambiguity about workspace and project access.

## Phase 1 — Identity and workspace foundation

Deliverables:

- User identity and authentication.
- Workspace creation.
- Workspace membership.
- Invitations.
- Role management.
- User profile and preferences.
- Basic audit events.

Exit criteria:

- A user can create a workspace, invite a colleague, accept the invite, and access the correct workspace.
- Non-members cannot access workspace resources.

## Phase 2 — Teams and projects

Deliverables:

- Team CRUD.
- Team membership.
- Team leads.
- Project CRUD.
- Project owners and members.
- Project-team associations.
- Project lifecycle and archive behavior.
- Project overview page.

Exit criteria:

- Authorized users can organize people into teams and projects.
- Access rules work for team and project members.

## Phase 3 — Tasks and work management

Deliverables:

- Task CRUD.
- Assignment and reassignment.
- Status and priority.
- Labels.
- Due dates.
- Kanban board.
- List view.
- Task detail.
- Task pool and atomic claim.
- Activity events.

Exit criteria:

- Users can create, assign, update, and claim tasks.
- Concurrent claims cannot assign one task to two users.
- All important mutations are recorded.

## Phase 4 — Calendar and project planning

Deliverables:

- Calendar view.
- Milestones.
- Task dependencies.
- Subtasks.
- Project progress summaries.
- Team workload summary.

Exit criteria:

- Calendar dates remain consistent across views.
- Milestone and dependency rules are enforced.

## Phase 5 — Collaboration

Deliverables:

- Task comments.
- Project discussions.
- Mentions.
- Conversations and direct messages.
- Message history.
- Unread state.
- Notifications.
- Email notification delivery.

Exit criteria:

- Users can collaborate in authorized contexts.
- Notifications are durable and do not leak private resource details.

## Phase 6 — Search, reporting, and hardening

Deliverables:

- Global search.
- Dashboard aggregates.
- Reporting filters.
- File attachments and scanning.
- Performance tuning.
- Accessibility review.
- Security review.
- Backup/restore test.
- Monitoring and alerting.

Exit criteria:

- Core user journeys meet agreed performance and reliability targets.
- Search and file access enforce permissions.
- Production operations are documented.

## Phase 7 — Advanced capabilities

Potential additions:

- Custom workflows.
- Automation rules.
- Workload planning.
- Recurring tasks.
- Time tracking.
- Advanced reporting.
- External guest access.
- SSO and directory sync.
- Native mobile clients.
- Integrations with calendars and external work tools.

---

# 20. Stack selection criteria (deferred)

When selecting a stack, evaluate it against requirements rather than choosing based only on popularity.

## Frontend criteria

- Component architecture and maintainability.
- Accessibility support.
- Routing and data-fetching patterns.
- Form and validation ecosystem.
- Real-time update support.
- Test tooling.
- Long-term ecosystem health.

## Backend criteria

- Strong validation and authorization patterns.
- Transaction support.
- Background job support.
- API documentation and versioning.
- Observability.
- Mature security ecosystem.
- Ease of modular architecture.

## Persistence criteria

- Referential integrity.
- Transactions.
- Unique and composite constraints.
- Efficient filtering and pagination.
- JSON support for structured event payloads.
- Migration tooling.
- Backup and restore options.

A relational database is a natural default for the core domain because the model contains many important relationships and integrity constraints. This is a recommendation, not a stack requirement; a different persistence model is acceptable if it can enforce equivalent consistency.

## Infrastructure criteria

- Deployment simplicity.
- Environment isolation.
- Secret management.
- Managed backups.
- Object storage.
- Background processing.
- Monitoring and alerting.
- Data residency and compliance needs.
- Cost at expected scale.

---

# 21. Suggested initial release scope

To avoid building too much before validating the core product, the first usable release should include:

- Authentication and workspace membership.
- Admin, manager, and member roles.
- People directory.
- Teams and team membership.
- Projects and project membership.
- Tasks with assignment, status, priority, and due date.
- Kanban and list views.
- Task pool with safe claiming.
- Task comments.
- In-app notifications.
- Basic activity history.
- Personal and role-based dashboards.
- Search for people, projects, and tasks.
- Theme and user preferences.
- Responsive layout.
- Workspace-scoped authorization and audit logging.

Defer full chat, advanced reporting, file attachments, custom workflows, and automation if delivery speed is important. The data model should leave room for them without forcing their implementation into the first release.

---

# 22. Key product decisions to resolve before implementation

These decisions materially affect the data model and permissions. Record the selected policy in a product decision log.

| Decision | Options / questions | Recommended starting point |
|---|---|---|
| Workspace visibility | Are projects visible to all workspace members or only invited members? | Explicit project visibility; default to members-only for sensitive work. |
| Project ownership | One owner or multiple co-owners? | One accountable owner plus project managers. |
| Task assignment | One assignee or multiple assignees? | One primary assignee; watchers/collaborators separately. |
| Task pool | Can any member claim tasks? Does a manager approve? | Per-task claim policy, default manager-controlled. |
| Task status | Fixed statuses or custom workflow? | Fixed semantic categories initially; allow configurable labels later. |
| Team access | Does team membership grant project access? | No, unless project policy explicitly enables it. |
| Task scope | Can tasks exist outside projects? | Yes, for team and workspace-level work. |
| Comments | Editable/deletable? | Author can edit; deletion is soft and audited. |
| Chat | Workspace channels, project channels, direct messages? | Project channels and direct messages first; workspace channels later. |
| Notifications | In-app only or email too? | Durable in-app first; email as a background delivery channel. |
| Timezone | Workspace or per-user? | Store timestamps in UTC; use user timezone for display and date interpretation. |
| Deletion | Hard delete or archive? | Archive by default; controlled permanent deletion. |
| Progress | Count tasks, weighted effort, or manual progress? | Count non-archived tasks initially; document exclusions. |
| Subtasks | Full independent tasks or lightweight checklist items? | Full tasks with parent relationship if they need assignment and reporting. |
| Dependencies | Required in first release? | Defer unless project planning depends on them. |

---

# 23. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| Unclear workspace/project visibility | Data exposure or confusing UX | Decide access rules before implementation; test authorization matrix. |
| Cross-workspace relationships | Tenant data leakage | Carry workspace IDs and enforce composite integrity. |
| Overly broad manager permissions | Privilege escalation | Separate workspace role from resource-level permissions. |
| Task pool race conditions | Duplicate claims | Atomic conditional update and concurrency tests. |
| Concurrent edits | Lost updates | Version field or ETag-based optimistic concurrency. |
| Notification duplication | User distrust and noise | Transactional outbox and idempotent consumers. |
| Inconsistent progress metrics | Misleading dashboards | Centralize and document metric definitions. |
| Unbounded activity/message queries | Slow application | Pagination, indexes, retention, and summary projections. |
| Private file URL leakage | Data exposure | Authorized downloads and short-lived links. |
| Excessive initial scope | Delayed release | Deliver vertical slices and defer advanced modules. |
| Unclear deletion semantics | Data loss or compliance issues | Define archive, deletion, retention, and export policies. |
| Real-time complexity too early | Operational overhead | Start with request/refresh model; add real-time after core workflows stabilize. |

---

# 24. Definition of done

A feature is not complete merely because its main screen works.

Every feature should include:

- User story and acceptance criteria.
- Data model and migration.
- Server-side validation.
- Authorization checks.
- Error and conflict handling.
- Loading, empty, and failure UI states.
- Activity/audit behavior where appropriate.
- Notification behavior where appropriate.
- Unit and integration tests.
- End-to-end coverage for critical workflows.
- Accessibility review.
- Logging and observability.
- Documentation for operational behavior.

---

# 25. Final architecture recommendation

The most robust starting point is:

1. **A modular monolith** with explicit domain modules.
2. **A relational core data model** with strong tenant and referential integrity.
3. **A versioned API** with consistent validation and error semantics.
4. **A separate background-processing mechanism** for notifications, email, file scanning, and indexing.
5. **Private object storage** for attachments.
6. **An append-oriented activity and audit model** for traceability.
7. **Resource-level authorization** layered on top of workspace roles.
8. **A transactional outbox** for reliable event-driven side effects.
9. **Optimistic concurrency and atomic task claiming** for collaborative editing.
10. **A phased delivery plan** that prioritizes identity, workspaces, teams, projects, and tasks before advanced collaboration.

This plan deliberately separates product behavior and domain rules from implementation technology. A future stack decision should map each module and responsibility to concrete tools without changing the core business concepts or weakening the integrity and authorization rules described here.
