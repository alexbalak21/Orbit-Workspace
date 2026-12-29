# Frontend Implementation Plan — Team & Project Management App

> **Purpose:** Blueprint for Claude to build the complete frontend using Vue 3, TypeScript, Vite, and Tailwind CSS.
>
> **Visual direction:** The finished application must feel like the existing `index.html` prototype. Treat that file as the visual and interaction reference—not as loose inspiration. Preserve its visual language, layout logic, density, navigation model, spacing, colors, borders, typography, and interaction patterns wherever present. Do not replace it with a generic SaaS dashboard or a new design system.

---

## 1. Instructions to the implementer

Before writing application code:

1. Locate and inspect the existing `index.html` prototype and every asset, stylesheet, icon, font, and script it uses.
2. Run the prototype in a browser if possible. Inspect it at desktop and mobile widths.
3. Inventory every visible screen, navigation item, modal, dropdown, tab, menu, button, form, table, card, empty state, and interaction.
4. Record the prototype's visual tokens: page background, surface colors, text colors, muted text, accent colors, border colors, radii, shadows, spacing, font sizes, font weights, icon style, and component heights.
5. Identify reusable components and page-specific elements.
6. Build the Vue application to reproduce the prototype faithfully, then extend it into a complete, consistent product.

**Non-negotiable requirements**

- `index.html` is the design reference. Do not invent a different visual identity.
- Do not use a generic admin template, dashboard theme, or unrelated component-library styling.
- Do not arbitrarily change the prototype's information architecture.
- Do not replace custom-looking controls with browser-default controls.
- Do not create dead buttons. Every visible interactive control must work, or be clearly disabled with an explanation.
- Do not use placeholder pages for major navigation destinations.
- Do not put the entire application in one giant Vue component.
- Do not hard-code realistic-looking user, project, task, or activity data throughout components. Use typed fixtures and API services.
- Keep layout, state, business rules, and API access separate.
- Make the application responsive and keyboard accessible.
- If the prototype and this plan disagree, preserve the prototype's established visual behavior and document the discrepancy rather than silently redesigning it.

## 2. Product and frontend goals

Build a polished team/project management interface where users can navigate workspaces and teams; see an overview of current work; create, browse, filter, search, and manage projects; create, assign, prioritize, schedule, and update tasks; view tasks in list, board, and detail views; manage people, teams, and invitations; collaborate through comments and activity history; receive notifications; and configure personal and workspace settings.

The frontend should feel like one coherent application. Shared navigation, page headers, typography, controls, menus, and interaction feedback must behave consistently across every route.

### 2.1 Experience principles

1. Clarity over decoration: users should immediately understand where they are and what needs attention.
2. High information value: use the same visual density as the prototype. Avoid oversized cards and excessive whitespace unless the reference uses them.
3. Fast navigation: common destinations and actions should be reachable in one or two interactions.
4. Progressive disclosure: show important information first; expose secondary options in menus, drawers, and detail panels.
5. Predictability: similar controls should look and behave the same throughout the app.
6. Useful feedback: every save, error, loading state, and destructive action must be communicated.
7. Responsive continuity: mobile is an adaptation of the same product, not a separate design.

## 3. Technology choices

| Area | Choice | Notes |
|---|---|---|
| UI framework | Vue 3 | Composition API and Single File Components |
| Language | TypeScript | Strict typing; avoid `any` |
| Build tool | Vite | Development and production build |
| Styling | Tailwind CSS | Utility-first styling with project tokens |
| Routing | Vue Router | Route-level lazy loading |
| Server state | TanStack Query for Vue, or a small typed API/query layer | Choose one approach and use it consistently |
| Local/shared UI state | Pinia | Auth/session, workspace context, global UI state |
| Forms | vee-validate + Zod, or typed composables with Zod | Consistent validation |
| Icons | Exact icon set/style used by `index.html` | Do not mix icon families |
| Dates | date-fns | Consistent date formatting |
| Tests | Vitest, Vue Test Utils, Playwright | Unit, component, and end-to-end coverage |

Use versions compatible with the repository. Do not add dependencies without a clear need.

### 3.1 Vue conventions

- Use `<script setup lang="ts">` and Composition API.
- Use typed props and emits; avoid `any`.
- Prefer composables for reusable stateful logic.
- Use `computed` for derived UI state.
- Avoid watchers where a computed property or explicit event is clearer.
- Keep API calls out of templates and low-level presentational components.
- Keep business rules out of page templates.
- Do not manipulate the DOM directly unless a component genuinely requires it.

## 4. Reverse-engineer the reference design first

Claude must complete this section before building the full UI.

### 4.1 Visual inventory

Inspect and record:

- Overall app shell dimensions and behavior.
- Sidebar width, collapse behavior, background, border, and active navigation style.
- Header/topbar height and contents.
- Main content width and horizontal padding.
- Page title and subtitle treatment.
- Button styles and sizes.
- Input, search, select, and textarea styles.
- Tabs, segmented controls, filters, and badges.
- Table/list row heights and hover behavior.
- Card padding, borders, radii, and shadows.
- Modal and dropdown dimensions and positioning.
- Empty, loading, error, and success states.
- Responsive breakpoints and mobile navigation.
- Hover, focus, active, selected, disabled, and pressed states.

### 4.2 Reference component catalogue

Create an implementation note with a table like this, adapted to the actual prototype:

| Reference element | Where it appears | Reusable component | Interaction |
|---|---|---|---|
| App sidebar | Main app | `AppSidebar.vue` | Navigation, collapse |
| Top header | Main app | `AppHeader.vue` | Search, profile, notifications |
| Page heading | Most pages | `PageHeader.vue` | Optional actions |
| Primary button | Forms and pages | `BaseButton.vue` | Click/loading/disabled |
| Search field | Lists and header | `BaseSearch.vue` | Query and clear |
| Status badge | Projects/tasks | `StatusBadge.vue` | Display |
| Modal | Create/edit flows | `BaseModal.vue` | Open/close/confirm |
| Dropdown | Menus and selectors | `BaseDropdown.vue` | Open/select |
| Data list | People/projects/tasks | Feature-specific list | Sort/select/row action |

The catalogue must reflect the actual prototype. Add, remove, or rename elements as needed.

### 4.3 Extract design tokens

Record measured or visually sampled values rather than guessing:

- Colors: app background, primary surface, elevated surface, primary text, secondary text, muted text, border, accent, accent hover, success, warning, danger, info.
- Typography: font family, sizes, line heights, weights, letter spacing.
- Spacing: compact, small, medium, large, page gutters, section gaps.
- Radius: small, medium, large, pill.
- Shadows: subtle, menu, modal.
- Layout: sidebar width, collapsed sidebar width, header height, content max width.
- Interaction: transition duration, focus ring, hover surface.

If the prototype uses a particular font or icon library, reuse it. If assets are missing, select the closest available equivalent and document the choice.

## 5. Visual system and Tailwind architecture

### 5.1 Centralized tokens

Define tokens centrally. Do not scatter one-off hex values and arbitrary spacing values throughout templates.

Example conceptual configuration (replace all values with values extracted from `index.html`):

```ts
// tailwind.config.ts — illustrative structure, not final visual values
theme: {
  extend: {
    colors: {
      app: {
        background: "var(--color-app-background)",
        surface: "var(--color-surface)",
        elevated: "var(--color-surface-elevated)",
        border: "var(--color-border)",
        text: "var(--color-text)",
        muted: "var(--color-text-muted)",
        accent: "var(--color-accent)",
      },
    },
    borderRadius: {
      control: "var(--radius-control)",
      panel: "var(--radius-panel)",
    },
    boxShadow: {
      panel: "var(--shadow-panel)",
      popover: "var(--shadow-popover)",
    },
  },
}
```

Use CSS variables in `src/styles/tokens.css` so themes and visual refinements are centralized.

### 5.2 Global styles

Create:
- `src/styles/tokens.css` — CSS variables from the reference.
- `src/styles/base.css` — reset, body, typography, focus defaults.
- `src/styles/tailwind.css` — Tailwind directives/imports.
- `src/styles/utilities.css` — only genuinely shared custom utilities.

Avoid broad selectors that unexpectedly style every `button`, `input`, or `table`. Prefer component-level classes.

### 5.3 Styling rules

- Use Tailwind utilities for layout and common styling.
- Use component classes for repeated complex patterns.
- Keep class strings readable; extract repeated patterns into components.
- Use semantic variants such as `primary`, `secondary`, `danger`, `ghost`, `outline`.
- Never use color alone to communicate status; pair color with text or an icon.
- Ensure hover/focus/disabled states match the reference.
- Use consistent transitions and respect reduced-motion preferences.
- Avoid decorative animation that is not present in the reference.

### 5.4 Typography

Reproduce the prototype's hierarchy: page title, section heading, card/panel heading, body text, secondary/help text, metadata, and compact table text. Avoid too many font sizes. Keep labels and metadata readable at smaller widths.

## 6. Application shell and global layout

The shell is the most important shared part of the interface. Implement and visually verify it before individual pages.

### 6.1 Main shell

Suggested structure, to be adapted to the prototype:

```text
App
└── AppShell
    ├── AppSidebar
    │   ├── Brand / workspace switcher
    │   ├── Primary navigation
    │   ├── Workspace/team navigation
    │   └── Bottom utility navigation
    ├── MainRegion
    │   ├── AppHeader
    │   │   ├── Breadcrumbs or context title
    │   │   ├── Global search
    │   │   ├── Create action
    │   │   ├── Notifications
    │   │   └── User menu
    │   └── RouterView
    └── GlobalOverlayHost
        ├── ModalHost
        ├── ToastHost
        └── CommandPalette (if appropriate)
```

Adapt this structure to the prototype's actual shell. Do not add a topbar or sidebar element if the reference does not have it.

### 6.2 Sidebar behavior

Implement:
- Active route styling.
- Navigation with keyboard support.
- Expand/collapse if present in the prototype.
- Persist collapsed state in local preferences if appropriate.
- Tooltips for icon-only collapsed navigation.
- Workspace/team switcher if present.
- Clear distinction between primary navigation and utility links.
- Mobile drawer/slide-over behavior.
- Close mobile navigation after selecting a route.

The People & Teams destination must be a real route and a real clickable navigation item. Avoid brittle event delegation tied to a specific container. Use Vue Router links or explicit router navigation.

### 6.3 Header behavior

Implement the exact header structure from the prototype. Potential controls include global search, create button, notifications, help, profile/avatar menu, and workspace context. Every control must have a working interaction and accessible name. Menus close on Escape and outside click.

### 6.4 Content region

- Preserve reference content width and alignment.
- Keep page gutters consistent.
- Avoid horizontal overflow.
- Give tables and boards deliberate overflow behavior.
- Use a shared `PageContainer` only if it reflects the prototype's layout.

## 7. Information architecture and routes

Implement the route map below, adjusting labels and nesting to match the prototype and backend API.

| Route | Page | Purpose |
|---|---|---|
| `/login` | Login | Sign in |
| `/forgot-password` | Forgot password | Request reset |
| `/reset-password/:token` | Reset password | Set new password |
| `/app` | Redirect | Default workspace/overview |
| `/app/overview` | Overview | Workspace summary |
| `/app/my-tasks` | My Tasks | Current user's assigned work |
| `/app/inbox` | Inbox | Notifications and updates |
| `/app/projects` | Projects | Project directory |
| `/app/projects/:projectId` | Project detail | Project overview |
| `/app/projects/:projectId/tasks` | Project tasks | List/board tasks |
| `/app/projects/:projectId/settings` | Project settings | Project configuration |
| `/app/people` | People & Teams | People and team directory |
| `/app/people/:userId` | Person detail | Profile and assigned work |
| `/app/teams/:teamId` | Team detail | Team overview and members |
| `/app/calendar` | Calendar | Due dates and milestones |
| `/app/search` | Search results | Global search |
| `/app/settings/profile` | Profile settings | Personal preferences |
| `/app/settings/workspace` | Workspace settings | Workspace configuration |
| `/app/settings/members` | Member management | Invitations and roles |

If the prototype uses different navigation labels or route structure, preserve its language and map the routes accordingly.

### 7.1 Router requirements

- Use route-level lazy loading.
- Add authentication guards.
- Add workspace membership/permission guards where needed.
- Preserve intended destination after login.
- Handle unknown routes with a designed not-found page.
- Handle deleted or inaccessible resources with clear feedback.
- Update page title per route.
- Support browser back/forward correctly.
- Backend authorization remains authoritative.

## 8. Page-by-page UI specifications

Build every page with consistent loading, empty, error, and populated states. Use the actual reference style throughout.

### 8.1 Login and account access

**Login**
- Match the visual tone of the main app while remaining focused.
- Email and password fields.
- Show/hide password.
- Remember-me only if supported by authentication design.
- Submit loading state.
- Inline validation and API error feedback.
- Forgot-password link.
- Prevent multiple submissions.

**Forgot/reset password**
- Focused form.
- Success state that does not reveal whether an email exists.
- Password requirements and confirmation.
- Expired/invalid token state.

### 8.2 Overview

Purpose: give the user a useful snapshot without overwhelming them.

Potential sections, based on the reference and actual product scope:
- Welcome/context heading.
- My open and overdue tasks.
- Recent projects.
- Upcoming deadlines.
- Recent activity.
- Team/workspace summary.

Requirements:
- Compact, scannable layouts.
- Every project/task row navigates.
- Useful empty states.
- No fabricated charts or meaningless metrics.
- Data-driven counts must match backend results.

### 8.3 My Tasks

Include:
- Page heading and create task action if permitted.
- View switcher: list/board/calendar if supported.
- Search.
- Filters: status, priority, project, assignee, due date.
- Sort options.
- Task list or board.
- Active filter chips and reset action.
- Pagination or infinite loading, chosen consistently.

Task rows/cards should show fields relevant to the prototype: title, status, priority, project, assignee, due date, optional labels, and optional comment/attachment indicators.

Interactions:
- Open task detail.
- Change status.
- Reassign if permitted.
- Edit due date if permitted.
- Only expose bulk actions if implemented end-to-end.

### 8.4 Projects directory

Include:
- Heading and create project action.
- Search, filters (status/team/owner), and sort.
- Project cards or rows matching the prototype.
- Project name, description, status, owner, dates, progress if reliable, and team.
- Empty state with create action.
- Permission-aware create/edit controls.

Create/edit form fields:
- Name (required).
- Description.
- Team.
- Owner.
- Start date.
- Target date.
- Status.
- Visibility only if supported.
- Client-side validation matching backend constraints.
- Save/cancel and unsaved-changes handling.

### 8.5 Project detail

Suggested sections:
- Project title and status.
- Description and metadata.
- Team/owner.
- Project navigation tabs.
- Task summary.
- Milestones.
- Recent activity.

Project tabs should be route-aware so browser navigation and deep links work. Do not implement separate pages as purely local tab state.

### 8.6 Project task list

Include:
- Project context header.
- Task creation.
- Search and filters.
- Grouping by status, assignee, or due date if supported.
- Sortable columns if using a table.
- Reliable, accessible inline editing only where appropriate.
- Task detail drawer or route, following the prototype.

Avoid a spreadsheet-like grid unless the reference explicitly uses one.

### 8.7 Board view

If the product includes a Kanban board:
- Columns represent valid workflow statuses.
- Cards show concise task information.
- Drag-and-drop updates status through the API.
- Optimistically update with rollback on error.
- Announce changes accessibly.
- Provide a non-drag alternative (menu or keyboard action).
- Validate permissions and workflow rules.
- Avoid loading every task at once for very large projects.

### 8.8 Task detail

Task detail should be a dedicated route or drawer, consistent with the prototype.

Fields:
- Title and description.
- Status and priority.
- Assignee and reporter/creator.
- Due date and optional start date.
- Project.
- Labels.
- Dependencies.
- Attachments.
- Comments.
- Activity history.

Interactions:
- Edit fields with clear save behavior.
- Show unsaved state if editing is not autosaved.
- Add comments.
- Upload/remove attachments if supported.
- Complete/reopen task.
- Delete only after confirmation and permission check.
- Loading/error state for every async section.

### 8.9 People & Teams

This is a first-class destination, not a placeholder.

Suggested structure:
- Page title: “People & Teams” (or exact prototype label).
- Tabs/segmented navigation for People and Teams if that matches the reference.
- Search.
- Filters by role, team, and membership status.
- Invite member action.
- People list/table with avatar, name, email, role, teams, and status.
- Team list with name, description, member count, and lead.
- Person detail view.
- Team detail view.

Interactions:
- Open a person profile.
- Open a team.
- Invite a member.
- Change role if permitted.
- Add/remove a person from a team if permitted.
- Resend or revoke invitations if supported.
- Confirm destructive membership changes.

**Navigation implementation note:** use `<RouterLink>` or `router.push()` for this page. Do not bind a click handler to a parent navigation container and assume it will catch links located outside that container. Each nav item must be independently navigable and testable.

### 8.10 Team detail

Include:
- Team name and description.
- Team lead.
- Member list.
- Associated projects.
- Recent activity.
- Permission-aware edit controls.

### 8.11 Calendar and upcoming work

If calendar is part of the initial release:
- Month/week/list views; implement only views with a clear product use.
- Tasks and milestones with due dates.
- Filters by project/team/assignee.
- Click event to open task/project detail.
- Distinguish overdue, upcoming, and completed items.
- Handle timezones safely.

If full calendar functionality is deferred, ship a useful upcoming-deadlines list rather than a decorative nonfunctional calendar.

### 8.12 Inbox and notifications

Include:
- Unread count.
- Notification list.
- Read/unread state.
- Mark all as read.
- Filter by unread/all if useful.
- Click notification to navigate to its target.
- Empty, loading, and error states.

Do not create notification types that the backend does not support.

### 8.13 Search

Global search:
- Search input accessible from global header.
- Debounced query.
- Keyboard navigation if using a command palette.
- Grouped results: projects, tasks, people, teams.
- Safely highlight matching text.
- Empty, loading, and error states.
- Clicking a result navigates correctly.

Search page:
- Query retained in URL where practical.
- Filters by entity type.
- Pagination/incremental loading.
- Clear query action.

### 8.14 Settings

Personal settings:
- Name/avatar if editable.
- Email display and verification status.
- Password change if supported.
- Notification preferences.
- Locale/timezone if supported.

Workspace settings:
- Workspace name and metadata.
- Members and invitations.
- Roles/permissions if exposed to current user.
- Danger-zone operations only if backend workflows exist.

Settings must be permission-aware and must not expose controls the backend will reject.

## 9. Shared component library

Create a small, coherent component library that reproduces the reference style.

### 9.1 Foundation components

- `BaseButton.vue`
- `BaseIconButton.vue`
- `BaseInput.vue`
- `BaseTextarea.vue`
- `BaseSelect.vue`
- `BaseCheckbox.vue`
- `BaseRadio.vue`
- `BaseSwitch.vue`
- `BaseAvatar.vue`
- `BaseBadge.vue`
- `BaseTooltip.vue`
- `BaseDivider.vue`
- `BaseSpinner.vue`
- `BaseSkeleton.vue`
- `BaseEmptyState.vue`
- `BaseAlert.vue`
- `BaseToast.vue`

Each component should support typed props, consistent size variants, disabled/loading states where relevant, visible focus, accessible labels/attributes, and error/help text where applicable. Keep network and business logic out of foundation components.

### 9.2 Navigation and overlay components

- `AppSidebar.vue`
- `AppHeader.vue`
- `WorkspaceSwitcher.vue`
- `UserMenu.vue`
- `NotificationMenu.vue`
- `GlobalSearch.vue`
- `BaseDropdown.vue`
- `BasePopover.vue`
- `BaseModal.vue`
- `BaseDrawer.vue`
- `ConfirmDialog.vue`
- `CommandPalette.vue` (only if justified)

### 9.3 Domain components

- `ProjectCard.vue`
- `ProjectRow.vue`
- `TaskRow.vue`
- `TaskCard.vue`
- `TaskStatusBadge.vue`
- `PriorityBadge.vue`
- `AssigneeStack.vue`
- `MemberRow.vue`
- `TeamCard.vue`
- `CommentItem.vue`
- `ActivityItem.vue`
- `NotificationItem.vue`
- `MilestoneItem.vue`

Domain components display data and emit user intent. They should not independently fetch data or decide authorization.

### 9.4 Component API conventions

Example:

```vue
<BaseButton
  variant="primary"
  size="md"
  :loading="isSaving"
  :disabled="!canSubmit"
  @click="save"
/>
```

Use a small number of documented variants. Avoid one-off props that fragment the visual system.

## 10. Frontend project structure

Use a feature-oriented structure:

```text
frontend/
├── public/
│   ├── favicon.svg
│   └── assets/
├── src/
│   ├── app/
│   │   ├── App.vue
│   │   ├── main.ts
│   │   ├── router.ts
│   │   └── providers.ts
│   ├── assets/
│   │   ├── fonts/
│   │   └── images/
│   ├── components/
│   │   ├── ui/
│   │   ├── layout/
│   │   └── feedback/
│   ├── features/
│   │   ├── auth/
│   │   ├── overview/
│   │   ├── tasks/
│   │   ├── projects/
│   │   ├── people/
│   │   ├── teams/
│   │   ├── calendar/
│   │   ├── notifications/
│   │   ├── search/
│   │   └── settings/
│   ├── composables/
│   ├── stores/
│   ├── services/
│   │   ├── api/
│   │   ├── auth/
│   │   └── upload/
│   ├── types/
│   ├── utils/
│   ├── styles/
│   │   ├── tokens.css
│   │   ├── base.css
│   │   └── tailwind.css
│   └── test/
├── e2e/
├── .env.example
├── index.html
├── package.json
├── tailwind.config.ts
├── tsconfig.json
├── vite.config.ts
└── README.md
```

A feature can contain:

```text
features/tasks/
├── api/tasks.api.ts
├── components/
│   ├── TaskList.vue
│   ├── TaskFilters.vue
│   ├── TaskForm.vue
│   └── TaskDetail.vue
├── composables/
│   ├── useTasks.ts
│   └── useTaskFilters.ts
├── pages/
│   ├── MyTasksPage.vue
│   └── ProjectTasksPage.vue
├── schemas/task.schema.ts
└── types.ts
```

Do not create empty folders for architecture theatre. Add structure as features are implemented.

## 11. Data contracts and API integration

The frontend integrates with the Flask REST API. Confirm actual backend routes and schemas before wiring screens.

### 11.1 API client

Create one typed API client responsible for:
- Base URL.
- Credentials/session handling.
- JSON serialization.
- Error normalization.
- Request cancellation where appropriate.
- Consistent handling of `401`, `403`, `404`, `409`, `422`, and `500`.
- Request IDs if supplied by backend.

Do not call `fetch()` directly from dozens of Vue components.

Conceptual example:

```ts
export interface ApiError {
  status: number;
  code?: string;
  message: string;
  fieldErrors?: Record<string, string[]>;
}

export async function apiRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  // Add base URL, credentials, headers, parsing and normalized errors.
  // Implement against the actual backend authentication contract.
  throw new Error("Implement against the actual API contract");
}
```

### 11.2 Feature API modules

Examples: `auth.api.ts`, `workspaces.api.ts`, `projects.api.ts`, `tasks.api.ts`, `people.api.ts`, `teams.api.ts`, `comments.api.ts`, `notifications.api.ts`, `search.api.ts`, and `files.api.ts`.

### 11.3 Type definitions

Define shared types from the backend contract, not assumptions. Typical entities:
- `User`
- `Workspace`
- `WorkspaceMembership`
- `Invitation`
- `Team`
- `Project`
- `Milestone`
- `Task`
- `TaskStatus`
- `TaskPriority`
- `TaskDependency`
- `Comment`
- `ActivityEvent`
- `Notification`
- `Attachment`
- `PaginatedResponse<T>`

Use stable IDs as strings unless backend specifies otherwise. Represent dates consistently (ISO 8601 strings at API boundaries). Convert dates for display in a shared utility.

### 11.4 Query and mutation behavior

For each page:
- Fetch only data required by that page.
- Show skeletons while loading.
- Keep previous list data visible during compatible filter changes where helpful.
- Cancel stale searches.
- Invalidate/refetch related queries after mutations.
- Use optimistic updates only when rollback behavior is implemented.
- Prevent duplicate submissions.
- Display field-level validation errors.
- Preserve form values after recoverable server errors.

## 12. State management

Use state according to lifetime and ownership.

| State | Recommended location |
|---|---|
| Authenticated user/session | Pinia auth store |
| Current workspace | Pinia workspace store |
| Sidebar collapsed | UI store or persisted preference |
| Open modal/drawer | Local state or overlay store |
| Task/project server data | Query cache/API layer |
| Form field values | Form-local state |
| URL filters/sort/page | Route query parameters |
| Toast messages | Toast store |
| Search query | Local state or URL, depending on context |

Do not mirror all server data into Pinia if the query cache already owns it. Avoid duplicated sources of truth.

### 12.1 URL state

Use query parameters for bookmarkable/shareable state: search query, filters, sort order, pagination, and selected view where appropriate. Refresh and browser back/forward must preserve expected state.

## 13. Forms and validation

Every form must have explicit labels, required/optional indication, client-side validation, backend validation mapping, pending state, duplicate-submit prevention, success/error feedback, cancel behavior, and unsaved-changes handling for complex forms.

Use shared validation schemas where possible. Client-side validation improves UX but is not a security boundary; backend validation remains authoritative.

### 13.1 Form-specific requirements

**Task form**
- Title required.
- Description optional.
- Project context.
- Status and priority.
- Assignee.
- Due date.
- Labels.
- Validate selected values are still available when saving.

**Project form**
- Name required.
- Description.
- Team/owner.
- Dates and status.
- Validate date order if required by backend.

**Invite member form**
- Email.
- Role.
- Optional team assignment.
- Clear pending invitation state.
- Handle duplicate or already-member responses.

## 14. Interaction behavior

### 14.1 Global rules

- Buttons show a pointer cursor only when actionable.
- Disabled controls look disabled and cannot be activated.
- Menus close on Escape and outside click.
- Modals trap focus, restore focus to the trigger, and close according to their defined policy.
- Confirm destructive actions.
- Toasts do not replace field-level form errors.
- Use inline errors for recoverable field issues.
- Preserve scroll position where expected.
- Do not unexpectedly navigate when a user clicks a nested action inside a card or row.
- Stop event propagation only when necessary and document why.

### 14.2 Loading states

Use page skeletons for first load, inline spinners for small actions, button loading states for mutations, progress indicators for uploads, and non-blocking refresh indicators for background refetches. Avoid flashing an empty state while a request is still loading.

### 14.3 Empty states

Every data-driven page needs a useful empty state:
- Explain what is empty.
- Explain why it may be empty, where helpful.
- Provide a next action if the user has permission.
- Avoid empty illustrations that dominate the layout unless the prototype uses them.

### 14.4 Error states

Support network unavailable, session expired, permission denied, resource not found, validation error, conflict/stale update, and server error. Errors should be understandable and actionable. Never show raw stack traces or internal server messages.

### 14.5 Optimistic updates

Use only where outcomes are predictable, such as task status changes or marking notifications read. On failure, roll back, show a clear message, keep the user on the current page, and avoid silently losing edits.

## 15. Responsive design

Use breakpoints that best match the reference. Test at least:
- Small phone: 360px.
- Large phone: 430px.
- Tablet: 768px.
- Small laptop: 1024px.
- Desktop: 1440px.
- Wide desktop: 1920px.

### 15.1 Responsive behavior

**Sidebar**
- Desktop: persistent sidebar as in prototype.
- Tablet: collapsed/compact navigation if appropriate.
- Mobile: drawer/overlay with clear close control.

**Tables**
- Avoid forcing the whole page to overflow horizontally.
- On narrow screens, use a deliberate compact row/card representation or a contained horizontal scroller.
- Keep primary task/project information visible.

**Forms**
- Stack fields on narrow screens.
- Full-width primary action where appropriate.
- Modals may become full-screen sheets on mobile.

**Boards**
- Horizontal scrolling may be appropriate, with visible affordance.
- Drag-and-drop must not be the only way to move tasks.

**Header**
- Prioritize core controls.
- Move secondary actions into a menu when necessary.
- Prevent search and action buttons from overlapping.

## 16. Accessibility requirements

Target WCAG 2.2 AA where practical.

- Semantic landmarks: header, nav, main, aside.
- Correct heading hierarchy.
- Keyboard-operable navigation and controls.
- Visible focus indicators.
- Accessible names for icon-only buttons.
- Proper labels and descriptions for form fields.
- Error messages associated with inputs.
- Dialog semantics and focus management.
- Escape behavior for dialogs and menus.
- Sufficient contrast.
- Status is not communicated by color alone.
- Respect reduced motion.
- Use appropriate table semantics.
- Announce asynchronous feedback with live regions where useful.
- Provide non-drag alternatives for drag-and-drop.

Run automated accessibility checks and perform keyboard-only manual testing.

## 17. Security and permissions in the UI

The frontend is not the security boundary. The backend must authorize every request.

Frontend responsibilities:
- Hide or disable actions the user cannot perform when permission data is available.
- Handle `403` responses even if a control was visible.
- Never trust role values or IDs supplied by the browser.
- Do not store passwords or sensitive tokens in local storage.
- Follow the backend's secure cookie/session strategy.
- Avoid rendering untrusted HTML.
- Safely render user-provided content.
- Avoid leaking private workspace data in client-side caches after logout or workspace switch.
- Clear user-specific query data when the session ends.

When switching workspace, ensure queries and cached data are scoped to the new workspace.

## 18. Testing strategy

### 18.1 Unit tests

Test date/formatting utilities, permission helpers, filter/sort logic, validation schemas, API error normalization, and derived task/project status presentation.

### 18.2 Component tests

Test buttons and disabled/loading states, inputs and validation, dropdown keyboard behavior, modal focus behavior, sidebar navigation, status badge variants, and empty/loading/error states.

### 18.3 End-to-end tests

Minimum critical flows:
1. Login successfully.
2. Login failure shows a useful error.
3. Navigate to Overview.
4. Navigate to People & Teams.
5. Switch between People and Teams.
6. Open a person/team detail.
7. Open Projects.
8. Create a project.
9. Open project detail.
10. Create a task.
11. Update task status.
12. Assign a task.
13. Add a comment.
14. Filter/search tasks.
15. Open a notification.
16. Update profile preferences.
17. Logout and verify protected routes are inaccessible.

Test at desktop and mobile viewport sizes.

### 18.4 Visual regression

Capture screenshots for the main shell, Overview, My Tasks, Projects directory, Project detail, Task detail, People & Teams, Team detail, Settings, and key modal/dropdown states.

Compare the Vue implementation with `index.html`. Resolve differences in layout, spacing, typography, color, and density before declaring the UI complete.

## 19. Performance requirements

- Lazy-load route components.
- Avoid unnecessary global state subscriptions.
- Debounce search input.
- Paginate large lists.
- Virtualize only if measured list size warrants it.
- Use appropriately sized images and avatars.
- Lazy-load non-critical images.
- Avoid large icon libraries if only a subset is used.
- Prevent unnecessary component rerenders.
- Cancel stale requests.
- Use production build analysis to identify unexpectedly large dependencies.

## 20. Implementation phases and acceptance criteria

Build in small, reviewable increments. Do not attempt every page before verifying the shell and visual system.

### Phase 0 — Prototype audit and visual specification

Tasks:
- Inspect `index.html`.
- Run and capture screenshots.
- Inventory routes/screens/interactions.
- Record design tokens.
- Identify assets and icon system.
- Create component catalogue.
- Document unresolved design questions.

Acceptance:
- A written reference audit exists.
- The prototype can be used as a side-by-side visual baseline.
- No major design decisions are based on guesswork.

### Phase 1 — Project setup

Tasks:
- Create Vue 3 + TypeScript + Vite project.
- Configure Tailwind.
- Configure linting and formatting.
- Configure strict TypeScript.
- Add Vue Router and Pinia.
- Add test setup.
- Add environment configuration.
- Create API client foundation.

Acceptance:
- App starts locally.
- Production build succeeds.
- Lint/type checks pass.
- A minimal route renders.

### Phase 2 — Design tokens and shared UI

Tasks:
- Implement CSS variables.
- Implement typography and global styles.
- Build buttons, inputs, badges, avatars, dropdowns, modals, alerts, skeletons, and empty states.
- Verify components against the reference.

Acceptance:
- Shared controls look consistent.
- Keyboard/focus states work.
- No major page uses browser-default styling.

### Phase 3 — App shell

Tasks:
- Build sidebar, header, and content container.
- Build mobile navigation.
- Build profile and notification menus.
- Add route-aware active states.
- Add toast and overlay hosts.

Acceptance:
- Shell matches `index.html` closely.
- All navigation items work.
- People & Teams is independently navigable.
- Desktop and mobile shell behavior is verified.

### Phase 4 — Authentication and workspace context

Tasks:
- Login/logout.
- Session restoration.
- Route guards.
- Current workspace loading/switching.
- Unauthorized and expired-session handling.

Acceptance:
- Protected routes behave correctly.
- User-specific state is cleared on logout.
- Workspace switching does not show stale data.

### Phase 5 — People & Teams

Tasks:
- People directory.
- Teams directory.
- Search/filter.
- Person details.
- Team details.
- Invite and membership actions according to backend capability.

Acceptance:
- Page is fully functional and visually aligned.
- Empty/loading/error states work.
- Permission behavior is correct.

### Phase 6 — Projects

Tasks:
- Project directory.
- Search/filter/sort.
- Create/edit project.
- Project detail.
- Project settings.
- Project task navigation.

Acceptance:
- Project lifecycle works end-to-end.
- Route deep links work.
- Validation and error states are complete.

### Phase 7 — Tasks

Tasks:
- My Tasks.
- Project task list.
- Task create/edit.
- Task detail.
- Status/priority/assignee changes.
- Comments and activity.
- Board view if in scope.
- Dependencies and attachments if supported.

Acceptance:
- Core task workflow works end-to-end.
- Failed mutations recover correctly.
- No fake or nonfunctional task controls remain.

### Phase 8 — Overview, inbox, calendar, and search

Tasks:
- Overview data.
- Notifications.
- Global search and results.
- Upcoming deadlines/calendar.
- Activity summaries.

Acceptance:
- Each view is backed by real API data.
- Empty states are useful.
- Navigation from each item works.

### Phase 9 — Settings and polish

Tasks:
- Profile settings.
- Workspace settings.
- Notification preferences.
- Responsive refinements.
- Accessibility review.
- Visual regression.
- Performance review.

Acceptance:
- No major visual inconsistencies.
- Critical keyboard flows work.
- All required routes have loading/error/empty states.
- Production build and tests pass.

## 21. Suggested delivery order for Claude

Use this exact sequence unless the existing repository requires a small adjustment:

1. Audit `index.html` and create visual reference notes.
2. Set up Vue, TypeScript, Vite, Tailwind, router, Pinia, lint, and tests.
3. Implement tokens and typography.
4. Implement foundation UI components.
5. Implement app shell and responsive navigation.
6. Wire route navigation and verify every nav item.
7. Implement auth/session and workspace context.
8. Implement People & Teams.
9. Implement Projects.
10. Implement Tasks.
11. Implement Overview and notifications.
12. Implement search, calendar/upcoming work, and settings.
13. Complete accessibility, responsive, error-state, and visual-regression work.

At the end of each step:
- Run the app.
- Run lint and type checks.
- Run relevant tests.
- Inspect the result in a browser.
- Compare with the prototype.
- Fix regressions before moving on.

## 22. Definition of done

### Visual fidelity
- The application clearly looks like the supplied `index.html`.
- The same visual language is used across all new pages.
- Sidebar, header, typography, spacing, borders, buttons, and controls are consistent.
- No generic template styling has crept in.
- Desktop and mobile layouts are intentional.

### Functional completeness
- All navigation items work.
- All primary actions work.
- Forms validate and submit.
- Lists search, filter, and sort as specified.
- Task/project/person/team details open correctly.
- Loading, empty, error, and success states exist.
- No dead buttons or fake interactions remain.

### Engineering quality
- TypeScript strict checks pass.
- API calls are centralized and typed.
- Components are reusable and appropriately scoped.
- Server data and local UI state are not duplicated unnecessarily.
- Tests cover critical behavior.
- No console errors or unhandled promise rejections.
- No secrets are committed.

### Accessibility and responsive quality
- Keyboard navigation works.
- Focus is visible.
- Dialogs and menus are accessible.
- Layout works at specified viewport sizes.
- Drag-and-drop has an alternative interaction.

## 23. Final instructions for Claude

Treat this plan as the implementation contract.

**Most important: match the existing `index.html` before extending it.** Start by studying the prototype, extracting its design language, and reproducing its app shell. Do not make aesthetic decisions from generic SaaS conventions when the prototype already provides the answer.

When a page or interaction is not shown in the prototype:
1. Reuse the closest existing visual pattern.
2. Keep the layout compact and consistent.
3. Prefer simple, familiar interactions.
4. Do not introduce a new visual style for that feature.
5. Record any meaningful assumption.

When a backend endpoint or response shape is not yet available:
- Build the page structure and typed interface.
- Use clearly separated mock fixtures only during development.
- Mark API integration as pending.
- Do not silently treat mock data as production data.
- Do not invent backend behavior.

Deliver the frontend incrementally, with a working application at every milestone. The first review checkpoint must be the Vue app shell beside the original `index.html`; visual fidelity should be approved before building the rest of the product.
