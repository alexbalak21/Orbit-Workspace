<script setup lang="ts">
import { computed, ref } from 'vue'
import PageHeading from '../components/PageHeading.vue'
import { useSession } from '../stores/session'
const s = useSession(), today = new Date(), offset = ref(0), mine = ref(false)
const first = computed(() => new Date(today.getFullYear(), today.getMonth() + offset.value, 1))
const days = computed(() => Array.from({ length: 42 }, (_, i) => {
  const d = new Date(first.value.getFullYear(), first.value.getMonth(), i - first.value.getDay() + 1)
  const key = d.toLocaleDateString('en-CA')
  return { key, n: d.getDate(), inMonth: d.getMonth() === first.value.getMonth(), tasks: s.tasks.filter(t => t.due === key && (!mine.value || t.assignee_id === s.data!.me.id)) }
}))
</script>
<template>
  <PageHeading title="Calendar" :sub="first.toLocaleDateString('en-US', { month: 'long', year: 'numeric' })">
    <div class="flex gap-2"><button class="btn" :aria-pressed="mine" @click="mine = !mine">{{ mine ? 'Show all tasks' : 'Only my tasks' }}</button><button class="btn" aria-label="Previous month" @click="offset--">‹</button><button class="btn" @click="offset = 0">Today</button><button class="btn" aria-label="Next month" @click="offset++">›</button></div>
  </PageHeading>
  <div class="panel grid grid-cols-7 overflow-hidden">
    <div v-for="d in ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat']" :key="d" class="muted p-2 text-[10px] font-bold">{{ d }}</div>
    <div v-for="d in days" :key="d.key" class="min-h-24 min-w-0 border-r border-t p-1.5" :class="{ 'opacity-40': !d.inMonth }" style="border-color:var(--line)">
      <span class="text-[10px]">{{ d.n }}</span>
      <button v-for="t in d.tasks" :key="t.id" class="mt-1 block w-full cursor-pointer truncate rounded bg-indigo-100 p-1 text-left text-[9px] font-bold text-indigo-700 dark:bg-indigo-950 dark:text-indigo-200" @click="s.draft = { ...t }">{{ t.title }}</button>
    </div>
  </div>
</template>
