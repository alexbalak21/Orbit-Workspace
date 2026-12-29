<script setup lang="ts">
import { CalendarDays, Inbox, Layers3, LayoutDashboard, Orbit, Users } from 'lucide-vue-next'
const links = [['/', 'Overview', LayoutDashboard], ['/projects', 'Projects', Layers3], ['/pool', 'Task Pool', Inbox], ['/calendar', 'Calendar', CalendarDays], ['/people', 'People & Teams', Users]] as const
</script>
<template>
  <aside class="shrink-0 p-3 md:w-64 md:border-r md:p-4" style="background:var(--panel);border-color:var(--line)">
    <div class="mb-3 flex items-center gap-3 px-2 md:mb-7">
      <div class="grid size-9 place-items-center rounded-xl bg-gradient-to-br from-indigo-500 to-violet-600 text-white"><Orbit :size="20" /></div>
      <div><div class="text-lg font-extrabold tracking-tight">orbit<span class="text-indigo-500">.</span></div><div class="muted text-[10px]">TEAM WORKSPACE</div></div>
    </div>
    <nav class="flex gap-1 overflow-x-auto md:block md:space-y-1">
      <RouterLink v-for="[to, label, icon] in links" :key="to" :to="to" class="navitem"><component :is="icon" :size="16" />{{ label }}</RouterLink>
    </nav>
  </aside>
</template>
