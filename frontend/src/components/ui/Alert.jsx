/** Mensajes de error / éxito; tipo controlado por prop para DRY en feedback UX. */
export function Alert({ type = 'info', children }) {
  const styles = {
    info: 'border-brand-200 bg-brand-50 text-brand-900',
    success: 'border-brand-200 bg-brand-50 text-brand-900',
    error: 'border-red-300 bg-red-50 text-red-950',
  };
  return (
    <div className={`rounded-lg border px-4 py-3 text-sm ${styles[type] || styles.info}`} role="alert">
      {children}
    </div>
  );
}
