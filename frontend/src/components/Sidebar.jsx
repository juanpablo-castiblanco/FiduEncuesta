import { NavLink } from 'react-router-dom';

/** Sidebar del panel admin (navegación lateral reutilizable). */
export function Sidebar() {
  const item =
    'flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-slate-600 hover:bg-slate-100';
  const active = 'bg-brand-50 text-brand-800 border border-brand-100';
  return (
    <aside className="w-56 shrink-0 border-r border-slate-200 bg-white p-4">
      <p className="mb-4 text-xs font-semibold uppercase tracking-wide text-slate-400">Menú</p>
      <nav className="flex flex-col gap-1">
        <NavLink to="/admin/dashboard" className={({ isActive }) => `${item} ${isActive ? active : ''}`}>
          Dashboard
        </NavLink>
        <NavLink to="/admin/surveys" className={({ isActive }) => `${item} ${isActive ? active : ''}`}>
          Encuestas
        </NavLink>
      </nav>
    </aside>
  );
}
