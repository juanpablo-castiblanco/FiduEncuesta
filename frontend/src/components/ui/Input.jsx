/** Input + label accesible reutilizado en formularios CRUD. */
export function Input({ label, id, className = '', ...props }) {
  const nid = id || props.name;
  return (
    <label className="block">
      {label && <span className="mb-1 block text-sm font-medium text-slate-700">{label}</span>}
      <input
        id={nid}
        className={`w-full rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-brand-600 focus:outline-none focus:ring-1 focus:ring-brand-600 ${className}`}
        {...props}
      />
    </label>
  );
}
