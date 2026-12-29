import { defineConfig, loadEnv } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwind from '@tailwindcss/vite'
export default defineConfig(({ command, mode }) => {
  const root = loadEnv(mode, '.', 'VITE_').VITE_ROOT || '/'
  return {
    base: command === 'build' ? `${root}static/` : '/',
    build: { outDir: '../backend/static', emptyOutDir: true },
    plugins: [vue(), tailwind()],
    server: { proxy: { '/api': 'http://localhost:5000' } },
  }
})