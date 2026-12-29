import { createRouter, createWebHistory } from 'vue-router'
const tasks = () => import('./views/TasksView.vue')
export default createRouter({ history: createWebHistory(import.meta.env.VITE_ROOT || '/'), routes: [
  { path: '/', component: () => import('./views/OverviewView.vue') },
  { path: '/projects', component: () => import('./views/ProjectsView.vue') },
  { path: '/projects/:id(\\d+)', component: tasks },
  { path: '/pool', component: tasks, meta: { pool: true } },
  { path: '/calendar', component: () => import('./views/CalendarView.vue') },
  { path: '/people', component: () => import('./views/PeopleView.vue') },
  { path: '/:rest(.*)*', redirect: '/' },
] })