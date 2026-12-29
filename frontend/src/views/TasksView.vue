<script setup lang="ts">
import { computed, ref } from 'vue'
import { useRoute } from 'vue-router'
import PageHeading from '../components/PageHeading.vue'
import TaskCard from '../components/TaskCard.vue'
import { useSession } from '../stores/session'
import { statuses, type Status } from '../types'
const s = useSession(), route = useRoute(), list = ref(false)
const id = computed(() => Number(route.params.id) || undefined)
const shown = computed(() => s.tasks.filter(t => route.meta.pool ? !t.assignee_id : t.project_id === id.value))
const title = computed(() => route.meta.pool ? 'Task Pool' : s.projectName(id.value!) || 'Project not found')
function drop(e: DragEvent, status: Status) {
  const task = e.dataTransfer?.getData('id')
  if (task) s.act(`tasks/${task}`, 'PATCH', { status })
}
</script>
<template>
  <PageHeading :title="title" :sub="route.meta.pool ? 'Unassigned work you can claim.' : 'Drag a card to change its status.'">
    <div class="flex gap-2"><button class="btn" @click="list = !list">{{ list ? 'Board view' : 'List view' }}</button><button v-if="s.manager && id && s.projectName(id)" class="btn primary" @click="s.newTask(id)">New task</button></div>
  </PageHeading>
  <p v-if="!shown.length" class="muted mb-3 text-sm">No tasks here.</p>
  <div :class="list ? 'max-w-3xl' : 'grid gap-3 md:grid-cols-2 xl:grid-cols-4'">
    <section v-for="x in statuses" :key="x" class="min-h-20" @dragover.prevent @drop.prevent="drop($event, x)"><h2 class="mb-2 text-xs font-bold">{{ x }} <span class="muted">{{ shown.filter(t => t.status === x).length }}</span></h2><TaskCard v-for="t in shown.filter(t => t.status === x)" :key="t.id" :task="t" /></section>
  </div>
</template>
