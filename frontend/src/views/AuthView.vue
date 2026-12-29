<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { api } from '../api'
import { useSession } from '../stores/session'
const props = defineProps<{ initial?: string; token?: string }>()
const s = useSession(), notice = ref('')
const modes = { login: ['login', 'Sign in'], register: ['register', 'Create workspace'], invite: ['invites/accept', 'Join workspace'], reset: ['password/reset', 'Set new password'], forgot: ['password/forgot', 'Send reset link'] }
const form = reactive({ name: '', workspace: '', email: '', password: '' })
const mode = ref((props.initial ?? 'login') as keyof typeof modes)
const title = computed(() => modes[mode.value][1])
const go = (m: keyof typeof modes) => { mode.value = m; s.error = notice.value = '' }
const submit = () => s.run(async () => {
  await api(modes[mode.value][0], 'POST', { ...form, token: props.token }); form.password = ''
  if (mode.value === 'forgot') notice.value = 'If that account exists, a reset link is on its way.'
  else if (mode.value === 'reset') { mode.value = 'login'; notice.value = 'Password changed. Sign in with the new one.' }
  else await s.load()
})
</script>
<template>
  <form class="panel mx-auto mt-20 max-w-sm space-y-3 p-6" @submit.prevent="submit">
    <h1 class="text-2xl font-extrabold">orbit<span class="text-indigo-500">.</span></h1>
    <input v-if="mode === 'register' || mode === 'invite'" v-model="form.name" class="field" placeholder="Your name" aria-label="Your name" required>
    <input v-if="mode === 'register'" v-model="form.workspace" class="field" placeholder="Workspace name" aria-label="Workspace name" required>
    <input v-if="['login', 'register', 'forgot'].includes(mode)" v-model="form.email" type="email" class="field" placeholder="Email" aria-label="Email" required>
    <input v-if="mode !== 'forgot'" v-model="form.password" type="password" class="field" placeholder="Password (10+ characters)" aria-label="Password" required>
    <p v-if="s.error" role="alert" class="text-sm text-rose-600">{{ s.error }}</p>
    <p v-if="notice" role="status" class="text-sm">{{ notice }}</p>
    <button class="btn primary w-full">{{ title }}</button>
    <template v-if="mode === 'login'"><button type="button" class="btn w-full" @click="go('forgot')">Forgot password</button><button type="button" class="btn w-full" @click="go('register')">Create a new workspace</button></template>
    <button v-else type="button" class="btn w-full" @click="go('login')">Back to sign in</button>
  </form>
</template>
