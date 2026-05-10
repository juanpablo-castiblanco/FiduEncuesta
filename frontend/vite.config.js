import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

/**
 * Proxy DRY: el frontend llama a rutas relativas `/api/...` y Vite reenvía al backend FastAPI.
 * Alternativa: CORS en FastAPI (ya habilitado para :5173) + `VITE_API_BASE=http://127.0.0.1:8000`.
 */
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
});
