import { createPinia } from 'pinia'
import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import './style.css'
// Invite and reset links use the URL hash, so read them before the router does.
const [, mode, token] = location.hash.match(/^#(invite|reset)=(.+)$/) ?? []
createApp(App, { mode, token }).use(createPinia()).use(router).mount('#app')
if (mode) router.replace('/') // drop the token from the address bar
