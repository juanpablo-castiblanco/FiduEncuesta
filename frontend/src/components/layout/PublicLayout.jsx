import { Outlet } from 'react-router-dom';
import { Navbar } from '../Navbar.jsx';
import { Footer } from '../Footer.jsx';

/** Layout público: Navbar + contenido + Footer (separación UI pública / admin). */
export function PublicLayout() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}
