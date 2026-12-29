<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { api } from '../api'
import PageHeading from '../components/PageHeading.vue'
import UserAvatar from '../components/UserAvatar.vue'
import { useSession } from '../stores/session'
import type { Group } from '../types'
const s = useSession(), link = ref(''), team = ref('')
const invite = reactive({ email: '', role: 'Member' })
const groups = computed(() => [...s.data!.teams.map(g => ({ kind: 'teams', g })), ...s.data!.projects.map(g => ({ kind: 'projects', g }))])
const send = () => s.run(async () => { link.value = (await api<{ link: string }>('invites', 'POST', invite)).link; invite.email = '' })
const addTeam = async () => { if (await s.act('teams', 'POST', { name: team.value })) team.value = '' }
const toggle = (kind: string, g: Group, id: number) => s.act(`${kind}/${g.id}/members`, 'PUT', { user_ids: g.user_ids.includes(id) ? g.user_ids.filter(x => x !== id) : [...g.user_ids, id] })
</script>
<template>
  <PageHeading title="People & Teams" sub="Team membership alone does not give access to a project."><form v-if="s.manager" class="flex gap-2" @submit.prevent="addTeam"><input v-model="team" class="field" placeholder="New team name" aria-label="New team name" required><button class="btn whitespace-nowrap">Add team</button></form></PageHeading>
  <div class="mb-4 grid gap-3 md:grid-cols-2 xl:grid-cols-3"><div v-for="m in s.data!.members" :key="m.id" class="panel flex items-center gap-3 p-4"><UserAvatar :id="m.id" /><div class="min-w-0"><div class="text-sm font-bold">{{ m.name }}</div><div class="muted truncate text-xs">{{ m.role }}, {{ m.email }}</div></div></div></div>
  <form v-if="s.data!.me.role === 'Admin'" class="panel mb-4 flex flex-wrap gap-2 p-4" @submit.prevent="send">
    <input v-model="invite.email" type="email" class="field !w-64" placeholder="Email" aria-label="Email" required>
    <select v-model="invite.role" class="field !w-auto" aria-label="Role"><option>Member</option><option>Manager</option><option>Admin</option></select>
    <button class="btn primary">Create invitation</button>
    <p v-if="link" class="w-full break-all text-xs">Valid for 72 hours: <span class="select-all">{{ link }}</span></p>
  </form>
  <fieldset v-for="{ kind, g } in groups" :key="kind + g.id" class="panel mb-3 flex flex-wrap gap-3 p-4 text-xs" :disabled="!s.manager">
    <legend class="font-bold">{{ kind === 'teams' ? 'Team' : 'Project' }}: {{ g.name }}</legend>
    <label v-for="m in s.data!.members" :key="m.id" class="flex gap-1"><input type="checkbox" :checked="g.user_ids.includes(m.id)" @change="toggle(kind, g, m.id)">{{ m.name }}</label>
  </fieldset>
</template>
