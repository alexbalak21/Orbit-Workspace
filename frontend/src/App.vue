<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
const statuses = ['To Do', 'In Progress', 'On Hold', 'Completed']
const data = ref(null), error = ref(''), view = ref('Dashboard'), project = ref(''), query = ref('')
const auth = reactive({ mode: 'login', token: '', name: '', workspace: '', email: '', password: '' })
const draft = ref(null), comments = ref([]), comment = ref('')
const person = reactive({ email: '', role: 'Member' }), link = ref(''), notice = ref(''), projectName = ref('')

async function api(path, method = 'GET', body) {
  const res = await fetch('/api/v1/' + path, { method, headers: { 'Content-Type': 'application/json', 'X-Orbit': '1' }, body: body && JSON.stringify(body) })
  const json = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error(json.error || 'The server did not respond. Try again.')
  return json
}
async function run(fn) { error.value = ''; try { await fn(); return true } catch (e) { error.value = e.message; return false } }
const feed = ref({ activity: [], notifications: [], unread: 0 })
const load = async () => { data.value = await api('bootstrap'); feed.value = await api('feed') }
setInterval(() => { if (data.value) load().catch(() => {}) }, 30000)
const paths = { login: 'login', register: 'register', invite: 'invites/accept', reset: 'password/reset', forgot: 'password/forgot' }
const titles = { login: 'Sign in', register: 'Create workspace', invite: 'Join workspace', reset: 'Set new password', forgot: 'Send reset link' }
const go = mode => { auth.mode = mode; error.value = notice.value = '' }
onMounted(() => {
  const [, mode, token] = location.hash.match(/^#(invite|reset)=(.+)$/) || []
  if (!mode) return load().catch(() => {})
  Object.assign(auth, { mode, token })
  history.replaceState(null, '', location.pathname)
})

const manager = computed(() => data.value?.me.role !== 'Member')
const tasks = computed(() => data.value.tasks.filter(t =>
  (!project.value || t.project_id === project.value) &&
  t.title.toLowerCase().includes(query.value.toLowerCase()) &&
  (view.value !== 'My tasks' || t.assignee_id === data.value.me.id) &&
  (view.value !== 'Task pool' || !t.assignee_id)))
const who = id => data.value.members.find(m => m.id === id)?.name || 'Unassigned'
const open = computed(() => data.value.tasks.filter(t => t.status !== 'Completed'))
const today = new Date().toLocaleDateString('en-CA')
const stats = computed(() => [['Open tasks', open.value.length], ['Overdue', open.value.filter(t => t.due && t.due < today).length],
  ['Unclaimed', open.value.filter(t => !t.assignee_id).length], ['Completed', data.value.tasks.length - open.value.length]])
const canEdit = computed(() => manager.value || !draft.value.id || draft.value.assignee_id === data.value.me.id)

const signIn = () => run(async () => {
  notice.value = ''
  await api(paths[auth.mode], 'POST', auth); auth.password = ''
  if (auth.mode === 'forgot') notice.value = 'If that account exists, a reset link is on its way.'
  else if (auth.mode === 'reset') { auth.mode = 'login'; notice.value = 'Password changed. Sign in with the new one.' }
  else await load()
})
const signOut = () => run(async () => { await api('logout', 'POST'); data.value = null })
const act = (path, method, body) => run(async () => { try { await api(path, method, body) } finally { await load() } })
async function openTask(t) {
  comments.value = []; comment.value = ''; error.value = ''
  draft.value = t ? { ...t } : { title: '', description: '', status: 'To Do', priority: 'Medium', due: null, assignee_id: null, project_id: project.value || data.value.projects[0].id }
  if (t) await run(async () => { comments.value = await api(`tasks/${t.id}/comments`) })
}
async function saveTask() {
  const d = draft.value
  const body = manager.value ? d : { status: d.status, description: d.description }
  if (await act(d.id ? `tasks/${d.id}` : 'tasks', d.id ? 'PATCH' : 'POST', body)) draft.value = null
}
const postComment = () => run(async () => { comments.value = await api(`tasks/${draft.value.id}/comments`, 'POST', { text: comment.value }); comment.value = '' })
async function removeTask() { if (confirm('Delete this task?') && await act(`tasks/${draft.value.id}`, 'DELETE')) draft.value = null }
const addProject = async () => { if (await act('projects', 'POST', { name: projectName.value })) projectName.value = '' }
const addPerson = () => run(async () => { link.value = (await api('invites', 'POST', person)).link; person.email = '' })
const drop = (e, status) => act(`tasks/${e.dataTransfer.getData('id')}`, 'PATCH', { status })
const list = ref(false), teamName = ref('')
const addTeam = async () => { if (await act('teams', 'POST', { name: teamName.value })) teamName.value = '' }
const toggle = (kind, group, id) => act(`${kind}/${group.id}/members`, 'PUT', { user_ids: group.user_ids.includes(id) ? group.user_ids.filter(i => i !== id) : [...group.user_ids, id] })
const groups = computed(() => view.value === 'Teams' ? data.value.teams : data.value.projects)
const assignable = computed(() => data.value.members.filter(m => m.role === 'Admin' || m.id === draft.value.assignee_id || data.value.projects.find(p => p.id === draft.value.project_id)?.user_ids.includes(m.id)))
const theme = () => { localStorage.theme = document.documentElement.classList.toggle('dark') ? 'dark' : 'light' }
if (localStorage.theme === 'dark') document.documentElement.classList.add('dark')
</script>

<template>
  <form v-if="!data" class="panel mx-auto mt-20 max-w-sm space-y-3" @submit.prevent="signIn">
    <h1 class="text-2xl font-extrabold">Orbit</h1>
    <input v-if="['register', 'invite'].includes(auth.mode)" v-model="auth.name" class="field" placeholder="Your name" aria-label="Your name" required>
    <input v-if="auth.mode === 'register'" v-model="auth.workspace" class="field" placeholder="Workspace name" aria-label="Workspace name" required>
    <input v-if="['login', 'register', 'forgot'].includes(auth.mode)" v-model="auth.email" type="email" class="field" placeholder="Email" aria-label="Email" required>
    <input v-if="auth.mode !== 'forgot'" v-model="auth.password" type="password" class="field" placeholder="Password (10+ characters)" aria-label="Password" required>
    <p v-if="error" role="alert" class="text-rose-600">{{ error }}</p>
    <p v-if="notice" role="status">{{ notice }}</p>
    <button class="btn primary w-full">{{ titles[auth.mode] }}</button>
    <template v-if="auth.mode === 'login'">
      <button type="button" class="btn w-full" @click="go('forgot')">Forgot password</button>
      <button type="button" class="btn w-full" @click="go('register')">Create a new workspace</button>
    </template>
    <button v-else type="button" class="btn w-full" @click="go('login')">Back to sign in</button>
  </form>

  <div v-else class="md:flex min-h-screen">
    <nav class="flex gap-1 overflow-x-auto border-slate-200 bg-white p-3 md:w-52 md:flex-col md:border-r dark:border-zinc-800 dark:bg-zinc-900">
      <b class="px-3 py-2 text-lg">{{ data.workspace }}</b>
      <button v-for="v in ['Dashboard', 'My tasks', 'Task pool', 'Projects', 'Teams', 'People', 'Notifications', 'Activity']" :key="v" class="whitespace-nowrap rounded-lg px-3 py-2 text-left font-semibold"
        :class="view === v ? 'bg-indigo-50 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-100' : 'text-slate-500'" @click="view = v">{{ v }}<span v-if="v === 'Notifications' && feed.unread"> ({{ feed.unread }})</span></button>
      <button class="btn md:mt-auto" @click="theme">Theme</button>
      <button class="btn whitespace-nowrap" @click="signOut">Sign out</button>
    </nav>

    <main class="min-w-0 flex-1 space-y-4 p-4 md:p-6">
      <h1 class="text-2xl font-extrabold">{{ view }}</h1>
      <p v-if="error && !draft" role="alert" class="text-rose-600">{{ error }}</p>

      <template v-if="view === 'People'">
        <div v-for="m in data.members" :key="m.id" class="panel flex justify-between"><span><b>{{ m.name }}</b> {{ m.email }}</span><span>{{ m.role }}</span></div>
        <form v-if="data.me.role === 'Admin'" class="panel grid gap-2 sm:grid-cols-2" @submit.prevent="addPerson">
          <input v-model="person.email" type="email" class="field" placeholder="Email" aria-label="Email" required>
          <select v-model="person.role" class="field" aria-label="Role"><option>Member</option><option>Manager</option><option>Admin</option></select>
          <button class="btn primary">Create invitation</button>
          <p v-if="link" class="break-all sm:col-span-2">Invitation link, valid for 72 hours: <span class="select-all">{{ link }}</span></p>
        </form>
      </template>

      <template v-else-if="view === 'Notifications'">
        <button v-if="feed.unread" class="btn" @click="act('notifications/read', 'POST')">Mark all as read</button>
        <p v-if="!feed.notifications.length">No notifications yet.</p>
        <div v-for="n in feed.notifications" :key="n.id" class="panel" :class="{ 'font-bold': !n.read }">{{ n.read ? '' : 'New: ' }}{{ n.text }}</div>
      </template>

      <template v-else-if="view === 'Activity'">
        <p v-if="!feed.activity.length">Nothing has happened yet.</p>
        <div v-for="a in feed.activity" :key="a.id" class="panel">{{ a.text }}<div class="text-xs text-slate-500">{{ new Date(a.at).toLocaleString() }}</div></div>
      </template>

      <template v-else-if="view === 'Projects' || view === 'Teams'">
        <p class="text-slate-500">{{ view === 'Teams' ? 'Teams group people. Being on a team does not give access to a project.' : 'Only members and admins can see a project. Removing someone unassigns their tasks in it.' }}</p>
        <form v-if="manager && view === 'Teams'" class="flex max-w-sm gap-2" @submit.prevent="addTeam"><input v-model="teamName" class="field" placeholder="New team name" aria-label="New team name" required><button class="btn whitespace-nowrap">Add team</button></form>
        <p v-if="!groups.length">Nothing here yet.</p>
        <fieldset v-for="x in groups" :key="view + x.id" class="panel flex flex-wrap gap-3" :disabled="!manager">
          <legend class="font-bold">{{ x.name }}</legend>
          <label v-for="m in data.members" :key="m.id" class="flex gap-1"><input type="checkbox" :checked="x.user_ids.includes(m.id)" @change="toggle(view.toLowerCase(), x, m.id)">{{ m.name }}</label>
        </fieldset>
      </template>

      <template v-else>
        <div v-if="view === 'Dashboard'" class="grid grid-cols-2 gap-3 lg:grid-cols-4">
          <div v-for="[label, n] in stats" :key="label" class="panel"><div class="text-slate-500">{{ label }}</div><b class="text-2xl">{{ n }}</b></div>
        </div>
        <div class="flex flex-wrap gap-2">
          <select v-model="project" class="field !w-auto" aria-label="Project"><option value="">All projects</option><option v-for="p in data.projects" :key="p.id" :value="p.id">{{ p.name }}</option></select>
          <input v-model="query" class="field !w-auto" placeholder="Search tasks" aria-label="Search tasks">
          <button class="btn" @click="list = !list">{{ list ? 'Show board' : 'Show list' }}</button>
          <button v-if="manager && data.projects.length" class="btn primary" @click="openTask()">New task</button>
          <form v-if="manager" class="flex gap-2" @submit.prevent="addProject"><input v-model="projectName" class="field" placeholder="New project name" aria-label="New project name" required><button class="btn whitespace-nowrap">Add project</button></form>
        </div>
        <p v-if="!tasks.length" class="text-slate-500">{{ data.projects.length ? 'No tasks here yet.' : 'No projects yet. A manager or admin can add the first one.' }}</p>
        <div :class="list ? 'space-y-4' : 'grid gap-3 md:grid-cols-2 xl:grid-cols-4'">
          <section v-for="s in statuses" :key="s" class="min-h-24 space-y-2" @dragover.prevent @drop.prevent="drop($event, s)">
            <h2 class="font-bold">{{ s }} <span class="text-slate-500">{{ tasks.filter(t => t.status === s).length }}</span></h2>
            <article v-for="t in tasks.filter(t => t.status === s)" :key="t.id" class="panel space-y-2" draggable="true" @dragstart="$event.dataTransfer.setData('id', t.id)">
              <button class="block w-full text-left font-semibold" @click="openTask(t)">{{ t.title }}</button>
              <div class="text-xs text-slate-500">{{ t.priority }} priority, {{ who(t.assignee_id) }}<div v-if="t.due">Due {{ t.due }}</div></div>
              <button v-if="!t.assignee_id" class="btn" @click="act(`tasks/${t.id}/claim`, 'POST')">Claim task</button>
            </article>
          </section>
        </div>
      </template>
    </main>

    <div v-if="draft" class="fixed inset-0 z-10 grid place-items-center overflow-auto bg-slate-950/50 p-4" @keydown.esc="draft = null">
      <div class="panel max-h-full w-full max-w-lg space-y-3 overflow-auto" role="dialog" aria-modal="true" aria-label="Task">
        <form class="space-y-3" @submit.prevent="saveTask">
          <input v-model="draft.title" class="field font-bold" placeholder="Title" aria-label="Title" :disabled="!manager" required autofocus>
          <textarea v-model="draft.description" class="field" rows="3" placeholder="Description" aria-label="Description" :disabled="!canEdit"></textarea>
          <div class="grid grid-cols-2 gap-2">
            <select v-model="draft.status" class="field" aria-label="Status" :disabled="!canEdit"><option v-for="s in statuses" :key="s">{{ s }}</option></select>
            <select v-model="draft.priority" class="field" aria-label="Priority" :disabled="!manager"><option v-for="p in ['Low', 'Medium', 'High', 'Urgent']" :key="p">{{ p }}</option></select>
            <input v-model="draft.due" type="date" class="field" aria-label="Due date" :disabled="!manager">
            <select v-model="draft.assignee_id" class="field" aria-label="Assignee" :disabled="!manager"><option :value="null">Unassigned</option><option v-for="m in assignable" :key="m.id" :value="m.id">{{ m.name }}</option></select>
          </div>
          <p v-if="error" role="alert" class="text-rose-600">{{ error }}</p>
          <div class="flex justify-end gap-2">
            <button v-if="manager && draft.id" type="button" class="btn mr-auto text-rose-600" @click="removeTask">Delete task</button>
            <button type="button" class="btn" @click="draft = null">Close</button>
            <button v-if="canEdit" class="btn primary">{{ draft.id ? 'Save changes' : 'Create task' }}</button>
          </div>
        </form>
        <template v-if="draft.id">
          <p v-for="c in comments" :key="c.id"><b>{{ who(c.user_id) }}</b> {{ c.text }}</p>
          <form class="flex gap-2" @submit.prevent="postComment"><input v-model="comment" class="field" placeholder="Write a comment" aria-label="Comment" required><button class="btn">Post</button></form>
        </template>
      </div>
    </div>
  </div>
</template>
