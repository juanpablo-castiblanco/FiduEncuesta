/**
 * Cliente HTTP único (DRY): centraliza axios, base URL y manejo básico de errores.
 * La UI no construye URLs dispersas; todo pasa por los servicios que importan `api`.
 * Desacoplamiento: el backend puede cambiar de host vía VITE_API_BASE o proxy Vite.
 */
import axios from 'axios';

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE ?? '',
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.response.use(
  (res) => res,
  (err) => {
    const d = err.response?.data?.detail;
    const msg =
      typeof d === 'string'
        ? d
        : Array.isArray(d)
          ? d.map((x) => x.msg || JSON.stringify(x)).join('; ')
          : err.message;
    return Promise.reject(new Error(msg || 'Error de red'));
  },
);
