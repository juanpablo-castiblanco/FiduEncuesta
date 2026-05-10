/** Botón reutilizable (DRY estilos); variantes limitadas para mantener diseño consistente. */
export function Button({ children, className = '', variant = 'primary', type = 'button', ...props }) {
  const variants = {
    primary: 'bg-brand-600 hover:bg-brand-700 text-white shadow-sm',
    secondary:
      'bg-white border border-slate-200 hover:border-brand-200 hover:bg-brand-50 text-slate-800',
    danger: 'bg-red-600 hover:bg-red-700 text-white',
    ghost: 'bg-transparent hover:bg-slate-100 text-brand-700',
  };
  const v = variants[variant] || variants.primary;
  return (
    <button
      type={type}
      className={`inline-flex items-center justify-center rounded-lg px-4 py-2 text-sm font-medium transition ${v} disabled:opacity-50 ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}
