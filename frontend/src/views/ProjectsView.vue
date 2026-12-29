<script setup lang="ts">
import { ref } from 'vue'
import PageHeading from '../components/PageHeading.vue'
import UserAvatar from '../components/UserAvatar.vue'
import { useSession } from '../stores/session'
const s = useSession(), name = ref('')
const add = async () => { if (await s.act('projects', 'POST', { name: name.value })) name.value = '' }
const progress = (id: number) => { const t = s.data!.tasks.filter(x => x.project_id === id); return t.length ? Math.round(100 * t.filter(x => x.status === 'Completed').length / t.length) : 0 }
</script>
<template>
  <PageHeading title="Projects" sub="Everything your team is building."><form v-if="s.manager" class="flex gap-2" @submit.prevent="add"><input v-model="name" class="field" placeholder="New project name" aria-label="New project name" required><button class="btn primary whitespace-nowrap">Add project</button></form></PageHeading>
  <p v-if="!s.data!.projects.length" class="muted text-sm">No projects yet.</p>
  <div class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
    <RouterLink v-for="p in s.data!.projects" :key="p.id" :to="`/projects/${p.id}`" class="panel p-4 hover:shadow-md">
      <h2 class="font-bold">{{ p.name }}</h2>
      <div class="mt-4 h-1.5 overflow-hidden rounded-full bg-slate-100 dark:bg-zinc-800"><div class="h-full bg-indigo-500" :style="{ width: progress(p.id) + '%' }"></div></div>
      <div class="muted mt-2 text-[10px]">{{ progress(p.id) }}% complete</div>
      <div class="mt-3 flex gap-1"><UserAvatar v-for="id in p.user_ids" :key="id" :id="id" /></div>
    </RouterLink>
  </div>
</template>
