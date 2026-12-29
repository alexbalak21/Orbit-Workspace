<script setup lang="ts">
import { Activity, CalendarClock, Inbox, Layers, Plus } from 'lucide-vue-next'
import { computed } from 'vue'
import PageHeading from '../components/PageHeading.vue'
import TaskCard from '../components/TaskCard.vue'
import { useSession } from '../stores/session'
const s = useSession()
const day = (n: number) => new Date(Date.now() + n * 864e5).toLocaleDateString('en-CA')
const rank = { Urgent: 0, High: 1, Medium: 2, Low: 3 }
const mine = computed(() => s.tasks.filter(t => t.assignee_id === s.data!.me.id && t.status !== 'Completed').sort((a, b) => rank[a.priority] - rank[b.priority]).slice(0, 5))
const kpis = computed(() => [
  ['Projects', s.data!.projects.length, Layers], ['In progress', s.data!.tasks.filter(t => t.status === 'In Progress').length, Activity],
  ['Open task pool', s.data!.tasks.filter(t => !t.assignee_id && t.status !== 'Completed').length, Inbox],
  ['Due in 7 days', s.data!.tasks.filter(t => t.status !== 'Completed' && t.due && t.due >= day(0) && t.due <= day(7)).length, CalendarClock]] as const)
</script>
<template>
  <PageHeading :title="`Welcome, ${s.me?.name.split(' ')[0]}`" :sub="`Here’s what’s happening in ${s.data!.workspace}.`"><button v-if="s.manager && s.data!.projects.length" class="btn primary" @click="s.newTask()"><Plus :size="16" />New task</button></PageHeading>
  <div class="mb-6 grid grid-cols-2 gap-3 xl:grid-cols-4"><div v-for="[label, value, icon] in kpis" :key="label" class="panel p-4"><div class="muted flex justify-between text-xs">{{ label }}<component :is="icon" :size="16" class="text-indigo-500" /></div><div class="mt-3 text-3xl font-extrabold">{{ value }}</div></div></div>
  <div class="grid gap-4 xl:grid-cols-3">
    <section class="panel p-4 xl:col-span-2"><h2 class="mb-3 text-sm font-bold">My priority tasks</h2><TaskCard v-for="t in mine" :key="t.id" :task="t" /><p v-if="!mine.length" class="muted py-8 text-center text-xs">You’re all caught up.</p></section>
    <section class="panel p-4"><h2 class="mb-3 text-sm font-bold">Recent activity</h2><p v-if="!s.feed.activity.length" class="muted text-xs">Nothing has happened yet.</p><div v-for="a in s.feed.activity.slice(0, 10)" :key="a.id" class="mb-3 text-xs">{{ a.text }}<div class="muted text-[10px]">{{ new Date(a.at).toLocaleString() }}</div></div></section>
  </div>
</template>
