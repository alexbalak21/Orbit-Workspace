<script setup lang="ts">
import { Bell, LogOut, Moon, Search } from 'lucide-vue-next'
import { onMounted, onUnmounted, ref } from 'vue'
import { useSession } from '../stores/session'
import UserAvatar from './UserAvatar.vue'
const s = useSession(), open = ref(false), box = ref<HTMLInputElement>()
function key(e: KeyboardEvent) {
  if ((e.metaKey || e.ctrlKey) && e.key === 'k') { e.preventDefault(); box.value?.focus() }
  if (e.key === 'Escape') open.value = false
}
onMounted(() => addEventListener('keydown', key))
onUnmounted(() => removeEventListener('keydown', key))
const theme = () => localStorage.setItem('theme', document.documentElement.classList.toggle('dark') ? 'dark' : 'light')
</script>
<template>
  <header class="mb-8 flex items-center gap-3">
    <label class="relative max-w-xl flex-1"><Search :size="16" class="muted absolute left-3 top-3" />
      <input ref="box" v-model="s.search" class="field !pl-9" placeholder="Search tasks (Ctrl K)" aria-label="Search tasks"></label>
    <div class="relative ml-auto">
      <button class="btn" :aria-label="`Notifications, ${s.feed.unread} unread`" :aria-expanded="open" @click="open = !open"><Bell :size="16" /><span v-if="s.feed.unread" class="text-rose-500">{{ s.feed.unread }}</span></button>
      <div v-if="open" class="panel absolute right-0 top-12 z-30 max-h-96 w-72 overflow-auto p-3 shadow-xl">
        <div class="mb-2 flex justify-between text-sm"><b>Notifications</b><button v-if="s.feed.unread" class="text-xs font-bold text-indigo-500" @click="s.act('notifications/read', 'POST')">Mark all read</button></div>
        <p v-if="!s.feed.notifications.length" class="muted text-xs">No notifications yet.</p>
        <p v-for="n in s.feed.notifications" :key="n.id" class="border-t py-2 text-xs" :class="{ 'font-bold': !n.read }" style="border-color:var(--line)">{{ n.text }}</p>
      </div>
    </div>
    <button class="btn" aria-label="Toggle theme" @click="theme"><Moon :size="16" /></button>
    <div class="hidden text-right sm:block"><div class="text-xs font-bold">{{ s.me?.name }}</div><div class="muted text-[10px]">{{ s.me?.role }}</div></div>
    <UserAvatar :id="s.data!.me.id" />
    <button class="btn" aria-label="Sign out" @click="s.signOut"><LogOut :size="16" /></button>
  </header>
</template>
