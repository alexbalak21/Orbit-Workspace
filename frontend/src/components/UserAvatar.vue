<script setup lang="ts">
import { computed } from 'vue'
import { useSession } from '../stores/session'
const props = defineProps<{ id: number | null }>()
const s = useSession()
const colors = ['from-indigo-500 to-violet-600', 'from-emerald-500 to-teal-600', 'from-amber-500 to-orange-600', 'from-pink-500 to-rose-600', 'from-cyan-500 to-blue-600']
const color = computed(() => props.id ? colors[props.id % colors.length] : 'from-slate-400 to-slate-600')
const initials = computed(() => props.id ? s.nameOf(props.id).split(' ').map(w => w[0]).slice(0, 2).join('').toUpperCase() : '?')
</script>
<template><span class="inline-grid size-7 shrink-0 place-items-center rounded-full bg-gradient-to-br text-[10px] font-extrabold text-white" :class="color" :title="s.nameOf(id)">{{ initials }}</span></template>
