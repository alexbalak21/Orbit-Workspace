<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api } from '../api'
import { useSession } from '../stores/session'
import { priorities, statuses, type Comment } from '../types'
const s = useSession()
const draft = computed(() => s.draft!)
const comments = ref<Comment[]>([]), message = ref(''), dialog = ref<HTMLDialogElement>()
const canEdit = computed(() => s.manager || draft.value.assignee_id === s.data!.me.id)
const assignable = computed(() => s.data!.members.filter(m => m.role === 'Admin' || m.id === draft.value.assignee_id || s.data!.projects.find(p => p.id === draft.value.project_id)?.user_ids.includes(m.id)))
const close = () => { s.draft = null; s.error = '' }
onMounted(() => {
  dialog.value?.showModal()
  if (draft.value.id) s.run(async () => { comments.value = await api(`tasks/${draft.value.id}/comments`) })
})
async function save() {
  const d = draft.value
  if (await s.act(d.id ? `tasks/${d.id}` : 'tasks', d.id ? 'PATCH' : 'POST', s.manager ? d : { status: d.status, description: d.description })) close()
}
async function remove() { if (confirm('Delete this task?') && await s.act(`tasks/${draft.value.id}`, 'DELETE')) close() }
const post = () => s.run(async () => { comments.value = await api(`tasks/${draft.value.id}/comments`, 'POST', { text: message.value }); message.value = '' })
</script>
<template>
  <dialog ref="dialog" aria-label="Task" class="panel m-auto max-h-[92vh] w-[min(760px,94vw)] p-5 backdrop:bg-slate-950/50" style="color:var(--ink)" @close="close">
    <form class="space-y-3" @submit.prevent="save">
      <input v-model="draft.title" class="field font-bold" placeholder="Title" aria-label="Title" :disabled="!s.manager" required>
      <textarea v-model="draft.description" class="field" rows="4" placeholder="Description" aria-label="Description" :disabled="!canEdit"></textarea>
      <div class="grid grid-cols-2 gap-2">
        <select v-model="draft.status" class="field" aria-label="Status" :disabled="!canEdit"><option v-for="x in statuses" :key="x">{{ x }}</option></select>
        <select v-model="draft.priority" class="field" aria-label="Priority" :disabled="!s.manager"><option v-for="x in priorities" :key="x">{{ x }}</option></select>
        <input v-model="draft.due" type="date" class="field" aria-label="Due date" :disabled="!s.manager">
        <select v-model="draft.assignee_id" class="field" aria-label="Assignee" :disabled="!s.manager"><option :value="null">Unassigned</option><option v-for="m in assignable" :key="m.id" :value="m.id">{{ m.name }}</option></select>
      </div>
      <p v-if="s.error" role="alert" class="text-sm text-rose-600">{{ s.error }}</p>
      <div class="flex justify-end gap-2">
        <button v-if="s.manager && draft.id" type="button" class="btn mr-auto text-rose-600" @click="remove">Delete task</button>
        <button type="button" class="btn" @click="close">Close</button>
        <button v-if="canEdit || !draft.id" class="btn primary">{{ draft.id ? 'Save changes' : 'Create task' }}</button>
      </div>
    </form>
    <template v-if="draft.id">
      <p v-for="c in comments" :key="c.id" class="mt-3 text-xs"><b>{{ s.nameOf(c.user_id) }}</b> {{ c.text }}</p>
      <form class="mt-3 flex gap-2" @submit.prevent="post"><input v-model="message" class="field" placeholder="Write a comment" aria-label="Comment" required><button class="btn">Post</button></form>
    </template>
  </dialog>
</template>
