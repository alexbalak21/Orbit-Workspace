import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import tailwind from '@tailwindcss/vite'
export default defineConfig(({ command }) => ({
  base: command === 'build' ? '/static/' : '/',
  build: { outDir: '../backend/static', emptyOutDir: true },
  plugins: [vue(), tailwind()],
  server: { proxy: { '/api': 'http://localhost:5000' } },
}))
