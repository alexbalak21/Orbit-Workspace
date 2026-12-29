<script setup lang="ts">
import { onMounted, onUnmounted } from 'vue'
import AppHeader from './components/AppHeader.vue'
import AppSidebar from './components/AppSidebar.vue'
import TaskModal from './components/TaskModal.vue'
import { useSession } from './stores/session'
import AuthView from './views/AuthView.vue'
const props = defineProps<{ mode?: string; token?: string }>()
const s = useSession()
let timer = 0
onMounted(() => {
  if (!props.mode) s.load().catch(() => {})
  timer = window.setInterval(() => { if (s.data) s.load().catch(() => {}) }, 30000)
})
onUnmounted(() => clearInterval(timer))
if (localStorage.getItem('theme') === 'dark') document.documentElement.classList.add('dark')
</script>
<template>
  <AuthView v-if="!s.data" :initial="mode" :token="token" />
  <div v-else class="min-h-screen md:flex">
    <AppSidebar />
    <main class="min-w-0 flex-1 p-4 md:p-7">
      <AppHeader />
      <p v-if="s.error && !s.draft" role="alert" class="mb-4 text-sm text-rose-600">{{ s.error }}</p>
      <RouterView :key="$route.path" />
    </main>
    <TaskModal v-if="s.draft" />
  </div>
</template>
