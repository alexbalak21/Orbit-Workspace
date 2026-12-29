import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { api } from '../api'
import type { Draft, Feed, Workspace } from '../types'

export const useSession = defineStore('session', () => {
  const data = ref<Workspace | null>(null)
  const feed = ref<Feed>({ unread: 0, activity: [], notifications: [] })
  const error = ref(''), search = ref(''), draft = ref<Draft | null>(null)
  const manager = computed(() => !!data.value && data.value.me.role !== 'Member')
  const me = computed(() => data.value?.members.find(m => m.id === data.value?.me.id))
  const tasks = computed(() => (data.value?.tasks ?? []).filter(t => t.title.toLowerCase().includes(search.value.toLowerCase())))
  const nameOf = (id: number | null) => data.value?.members.find(m => m.id === id)?.name ?? 'Unassigned'
  const projectName = (id: number) => data.value?.projects.find(p => p.id === id)?.name ?? ''

  async function load() { data.value = await api<Workspace>('bootstrap'); feed.value = await api<Feed>('feed') }
  async function run(fn: () => Promise<unknown>) {
    error.value = ''
    try { await fn(); return true } catch (e) { error.value = (e as Error).message; return false }
  }
  const act = (path: string, method: string, body?: unknown) => run(async () => { try { await api(path, method, body) } finally { await load() } })
  function newTask(projectId?: number) {
    const project_id = projectId ?? data.value?.projects[0]?.id
    if (project_id) draft.value = { project_id, title: '', description: '', status: 'To Do', priority: 'Medium', due: null, assignee_id: null }
  }
  async function signOut() { if (await run(() => api('logout', 'POST'))) data.value = null }
  return { data, feed, error, search, draft, manager, me, tasks, nameOf, projectName, load, run, act, newTask, signOut }
})
