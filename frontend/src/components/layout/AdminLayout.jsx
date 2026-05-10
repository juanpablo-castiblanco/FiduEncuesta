import { Outlet } from 'react-router-dom';
import { Link } from 'react-router-dom';
import { Sidebar } from '../Sidebar.jsx';

/** Layout administrativo: sidebar fijo + área de trabajo (experiencia tipo dashboard). */
export function AdminLayout() {
  return (
    <div className="flex min-h-screen bg-zinc-50">
      <Sidebar />
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="border-b border-brand-100 bg-white px-6 py-4 shadow-sm">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <h1 className="text-lg font-semibold text-slate-900">Panel administrativo</h1>
            <Link to="/" className="text-sm font-medium text-brand-700 hover:underline">
              ← Volver al sitio público
            </Link>
          </div>
        </header>
        <div className="flex-1 overflow-auto p-6">
          <Outlet />
        </div>
      </div>
    </div>
  );
}
