/**
 * Enrutamiento principal: separa vistas públicas y panel admin (layouts distintos).
 * No contiene lógica de negocio; solo composición de páginas y servicios importados en cada página.
 */
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { PublicLayout } from './components/layout/PublicLayout.jsx';
import { AdminLayout } from './components/layout/AdminLayout.jsx';
import { HomePage } from './pages/HomePage.jsx';
import { SurveyTakePage } from './pages/SurveyTakePage.jsx';
import { PublicResultsPage } from './pages/PublicResultsPage.jsx';
import { DashboardPage } from './pages/admin/DashboardPage.jsx';
import { SurveysPage } from './pages/admin/SurveysPage.jsx';
import { SurveyQuestionsPage } from './pages/admin/SurveyQuestionsPage.jsx';
import { SurveyResultsPage } from './pages/admin/SurveyResultsPage.jsx';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<PublicLayout />}>
          <Route path="/" element={<HomePage />} />
          <Route path="/survey/:id" element={<SurveyTakePage />} />
          <Route path="/survey/:id/results" element={<PublicResultsPage />} />
        </Route>

        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<Navigate to="dashboard" replace />} />
          <Route path="dashboard" element={<DashboardPage />} />
          <Route path="surveys" element={<SurveysPage />} />
          <Route path="surveys/:id/questions" element={<SurveyQuestionsPage />} />
          <Route path="surveys/:id/results" element={<SurveyResultsPage />} />
        </Route>

        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}
