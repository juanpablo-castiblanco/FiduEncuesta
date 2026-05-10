/** Indicador de carga reutilizable (loaders). */
export function Spinner({ label = 'Cargando…' }) {
  return (
    <div className="flex items-center gap-2 text-sm text-slate-600">
      <span
        className="inline-block h-4 w-4 animate-spin rounded-full border-2 border-brand-600 border-t-transparent"
        aria-hidden
      />
      <span>{label}</span>
    </div>
  );
}
