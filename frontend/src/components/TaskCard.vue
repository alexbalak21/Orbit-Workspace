<script setup lang="ts">
import { useSession } from '../stores/session'
import type { Task } from '../types'
import UserAvatar from './UserAvatar.vue'
defineProps<{ task: Task }>()
const s = useSession()
const tone = { 'To Do': 'bg-slate-100 text-slate-600 dark:bg-zinc-800 dark:text-zinc-300', 'In Progress': 'bg-blue-100 text-blue-700 dark:bg-blue-950 dark:text-blue-300', 'On Hold': 'bg-amber-100 text-amber-700 dark:bg-amber-950 dark:text-amber-300', Completed: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300' }
const urgency = { Urgent: 'text-rose-600', High: 'text-orange-500', Medium: 'text-amber-500', Low: 'text-slate-400' }
</script>
<template>
  <article class="panel mb-2 cursor-grab p-3 hover:shadow-md" draggable="true" @dragstart="$event.dataTransfer?.setData('id', String(task.id))">
    <div class="flex justify-between gap-2"><span class="pill" :class="tone[task.status]">{{ task.status }}</span><span class="text-[10px] font-bold" :class="urgency[task.priority]">{{ task.priority }}</span></div>
    <button class="mt-3 block w-full cursor-pointer text-left text-xs font-bold" @click="s.draft = { ...task }">{{ task.title }}</button>
    <div class="muted mt-1 text-[10px]">{{ s.projectName(task.project_id) }}</div>
    <div class="muted mt-3 flex items-center justify-between text-[10px]"><span class="flex items-center gap-1.5"><UserAvatar :id="task.assignee_id" />{{ s.nameOf(task.assignee_id) }}</span><span>{{ task.due ?? 'No date' }}</span></div>
    <button v-if="!task.assignee_id" class="btn mt-2" @click="s.act(`tasks/${task.id}/claim`, 'POST')">Claim task</button>
  </article>
</template>
