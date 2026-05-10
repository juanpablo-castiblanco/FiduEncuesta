/**
 * DRY: patrón de carga + polling usado en vistas de resultados (público y admin).
 * La función `fetcher` encapsula la llamada al servicio; la UI permanece desacoplada del HTTP.
 */
import { useEffect, useState } from 'react';

export function usePolling(fetcher, deps, intervalMs) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancel = false;
    let timer;
    async function load() {
      try {
        const r = await fetcher();
        if (!cancel) {
          setData(r);
          setError(null);
        }
      } catch (e) {
        if (!cancel) setError(e.message || String(e));
      } finally {
        if (!cancel) setLoading(false);
      }
    }
    load();
    timer = setInterval(load, intervalMs);
    return () => {
      cancel = true;
      clearInterval(timer);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps -- deps passed explicitly for stability
  }, deps);

  return { data, loading, error };
}
