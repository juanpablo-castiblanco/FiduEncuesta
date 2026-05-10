import { Link, NavLink } from 'react-router-dom';

/** Navbar público/profesional; enlaces declarativos (escalable si se añaden rutas). */
export function Navbar() {
  const linkCls = ({ isActive }) =>
    `text-sm font-medium ${isActive ? 'text-brand-700' : 'text-slate-600 hover:text-brand-700'}`;
  return (
    <header className="border-b-2 border-brand-600 bg-white shadow-sm">
      <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4">
        <Link to="/" className="text-xl font-bold tracking-tight text-brand-900">
          FiduEncuesta
        </Link>
        <nav className="flex flex-wrap items-center gap-6">
          <NavLink to="/" className={linkCls} end>
            Inicio
          </NavLink>
          <NavLink to="/admin/dashboard" className={linkCls}>
            Administración
          </NavLink>
        </nav>
      </div>
    </header>
  );
}
