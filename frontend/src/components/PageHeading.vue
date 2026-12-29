<script setup lang="ts">
defineProps<{ title: string; sub: string }>()
</script>
<template><div class="mb-6 flex flex-wrap items-end justify-between gap-3"><div><h1 class="text-2xl font-extrabold tracking-tight">{{ title }}</h1><p class="muted mt-1 text-xs">{{ sub }}</p></div><slot /></div></template>
