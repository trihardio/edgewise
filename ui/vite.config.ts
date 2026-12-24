import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
// @ts-expect-error plain JS, because this project has no types for Node
import { keepOlderChunks } from './keep-older-chunks.js'

// Dev: the UI runs on :5173 and forwards API calls to `make api` on :8000.
// Build: FastAPI serves ui/dist itself, so the app has one origin.
export default defineConfig({
  plugins: [react(), keepOlderChunks()],
  resolve: { tsconfigPaths: true }, // `@/` -> src/, from tsconfig.json paths (shadcn components)
  server: {
    port: 5173,
    strictPort: true,
    proxy: { '/api': { target: 'http://127.0.0.1:8000', ws: true }, '/health': 'http://127.0.0.1:8000' }, // ws: /api/live/ws
    // the drawing presets are read from config/tradingview at build time (chart/tvpresets.ts); only that folder is opened
    fs: { allow: ['.', '../config/tradingview'] },
  },
  build: { outDir: 'dist', emptyOutDir: false, target: 'es2022' },
})
