# Documentación de la interfaz web (FiduEncuesta)

## Cómo ejecutar backend + frontend (consola, paso a paso)

La forma más corta está al inicio del **[`README.md`](README.md)** → **«Cómo correrlo (manual sencillo)»** (primera vez + dos consolas cada día).

Para **solo con comandos manuales** y más variantes (Linux/macOS, clonación detallada), use también **«Ejecución paso a paso desde la consola (sin uso de IA)»** en el mismo `README`:

1. `git clone` del repositorio y `cd` a la raíz del proyecto (o usar una carpeta ya copiada).
2. Entorno virtual Python e `pip install -r requirements.txt`.
3. Copiar `.env.example` a `.env` y ejecutar `python scripts/init_db.py`.
4. Primera terminal: `python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.
5. Segunda terminal: `cd frontend`, `npm install`, `npm run dev`.
6. Navegador en `http://localhost:5173/` (API en `http://127.0.0.1:8000/docs`).

---

## Elección tecnológica

Se implementó el frontend como **SPA con React 18 + Vite 5 + TailwindCSS 3**.

| Criterio | Motivo |
|----------|--------|
| **React** | Componentización alineada con los requisitos (páginas reutilizables, layouts, servicios). |
| **Vite** | Dev server rápido, HMR, build ES modules; proxy opcional hacia FastAPI en `/api`. |
| **TailwindCSS** | Estilos utility-first, responsive y diseño minimalista sin CSS duplicado masivo. |
| **Chart.js + react-chartjs-2** | Gráficos de barras para resultados por pregunta, ligero y estable. |

La alternativa HTML + plantillas Jinja en FastAPI ya existe en `/public` para demos legacy; la **interfaz obligatoria** consumiendo la API REST es la aplicación en `frontend/`.

---

## Desacoplamiento frontend / backend

- **Sin lógica de negocio en el cliente**: creación de encuestas, validación de respuestas y agregación de estadísticas ocurren **solo** en FastAPI (`app/services`).
- **Contrato HTTP**: el frontend usa JSON documentado en OpenAPI (`/docs`). Los servicios JS solo serializan/deserializan y muestran errores.
- **Host configurable**: `src/services/api.js` usa `axios` con `baseURL: import.meta.env.VITE_API_BASE ?? ''`. En desarrollo, las peticiones van a rutas relativas `/api/...` y **Vite** las proxifica a `http://127.0.0.1:8000` (ver `vite.config.js`). También está **CORS** en `app/main.py` para `localhost:5173`.

---

## Capa de servicios (DRY)

Todos los accesos HTTP pasan por **`src/services/api.js`** (interceptor de errores unificado). Los módulos especializados centralizan rutas y verbos:

| Servicio | Responsabilidad |
|----------|-----------------|
| `surveyService.js` | CRUD encuestas, `GET .../detail` |
| `questionService.js` | CRUD preguntas y opciones bajo `/surveys/{id}/questions/...` |
| `responseService.js` | Envío de respuestas públicas |
| `resultsService.js` | Resultados agregados por encuesta |
| `dashboardService.js` | Métricas globales del panel |

Las páginas **no** construyen URLs manualmente salvo importar estos módulos.

---

## Endpoints por pantalla

| Pantalla | Ruta SPA | Endpoints REST utilizados |
|----------|----------|---------------------------|
| Inicio (listado) | `/` | `GET /api/v1/surveys` |
| Responder encuesta | `/survey/:id` | `GET /api/v1/surveys/{id}/detail`, `POST /api/v1/surveys/{id}/responses` |
| Resultados públicos | `/survey/:id/results` | `GET /api/v1/surveys/{id}/results` (polling) |
| Dashboard admin | `/admin/dashboard` | `GET /api/v1/surveys/stats/dashboard` |
| CRUD encuestas | `/admin/surveys` | `GET/POST/PUT/DELETE /api/v1/surveys` |
| CRUD preguntas/opciones | `/admin/surveys/:id/questions` | `GET .../detail`, `POST/PUT/DELETE .../questions`, `.../options` |
| Resultados admin | `/admin/surveys/:id/results` | `GET .../results` (polling) |

---

## Componentes reutilizables

- **Layouts**: `PublicLayout`, `AdminLayout` (Navbar/Footer vs Sidebar).
- **UI**: `Button`, `Card`, `Input`, `Alert`, `Spinner`, `Modal`.
- **Charts**: `SurveyResultsCharts` / `QuestionBarChart` en `components/charts/ResultsCharts.jsx`.
- **Hooks**: `usePolling` para refresco periódico de resultados (evita duplicar `useEffect` + `setInterval`).

---

## Diagramas

### 1. Flujo frontend → backend

```mermaid
flowchart LR
  subgraph Browser
    SPA[React SPA Vite]
    SVC[services/*.js]
    SPA --> SVC
  end
  subgraph Server
    API[FastAPI /api/v1]
    REPO[Repositories]
    DB[(SQLite)]
    API --> REPO --> DB
  end
  SVC -->|HTTP JSON| API
```

### 2. Componentes y módulos frontend

```mermaid
flowchart TB
  subgraph pages
    Home[HomePage]
    Take[SurveyTakePage]
    PubRes[PublicResultsPage]
    Dash[DashboardPage]
    Surveys[SurveysPage]
    QPage[SurveyQuestionsPage]
    AdmRes[SurveyResultsPage admin]
  end
  subgraph layouts
    PubL[PublicLayout]
    AdmL[AdminLayout]
  end
  subgraph services
    surveyService
    questionService
    responseService
    resultsService
    dashboardService
  end
  subgraph hooks
    usePolling
  end
  PubL --> Home
  PubL --> Take
  PubL --> PubRes
  AdmL --> Dash
  AdmL --> Surveys
  AdmL --> QPage
  AdmL --> AdmRes
  Home --> surveyService
  Take --> surveyService
  Take --> responseService
  PubRes --> resultsService
  PubRes --> usePolling
  AdmRes --> resultsService
  AdmRes --> usePolling
  Dash --> dashboardService
  Surveys --> surveyService
  QPage --> surveyService
  QPage --> questionService
```

---

## Escalabilidad

- Nuevas pantallas añaden páginas bajo `pages/` y enlazan servicios existentes.
- Nuevos recursos REST ⇒ nuevo `*Service.js` + tipado implícito por respuestas JSON.
- Temas o tokens visuales pueden concentrarse en `styles/globals.css` y `tailwind.config.js`.
