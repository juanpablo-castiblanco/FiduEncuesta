# FiduEncuesta

Plataforma web de encuestas (proyecto académico/técnico) con **FastAPI**, **SQLAlchemy**, **SQLite** y arquitectura por capas.

Los principios **SOLID** y **DRY** se aplican en código (`app/services`, `app/repositories/protocols.py`, `app/services/validation.py`, `app/deps.py`) y se documentan en profundidad en **[`SUSTENTACION.md`](SUSTENTACION.md)** (diagramas Mermaid, ejemplos de código).

---

## Cómo correrlo (manual sencillo)

Tiene que estar abierto **el backend y el frontend a la vez** (dos ventanas de consola). En el navegador usará la interfaz web.

| Qué quieres ver | Dirección en el navegador |
|-----------------|---------------------------|
| **Aplicación** (encuestas, administración) | **http://localhost:5173** |
| **Documentación de la API** | http://127.0.0.1:8000/docs |

---

### Primera vez en esta computadora

Abra **PowerShell**, vaya a la carpeta donde guardará el proyecto y ejecute **en orden**.

**Importante:** use la URL **real** del repositorio en GitHub (botón **Code** → HTTPS). Repositorio del proyecto: **[github.com/juanpablo-castiblanco/FiduEncuesta](https://github.com/juanpablo-castiblanco/FiduEncuesta)** (créelo vacío en GitHub antes del primer `push`; véase [Repositorio en GitHub](#repositorio-en-github)).

```powershell
git clone https://github.com/juanpablo-castiblanco/FiduEncuesta.git
cd FiduEncuesta
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python scripts\init_db.py
cd frontend
npm install
cd ..
```

Si **ya** tiene el proyecto en una carpeta (sin clonar), abra PowerShell, `cd` hasta esa carpeta (donde aparecen `app`, `requirements.txt` y `frontend`) y ejecute solo desde `python -m venv .venv` hasta `cd ..`.

#### Si `git clone` falla o dice «Operación no permitida en esta plataforma»

Eso suele pasar cuando Git intenta abrir el **inicio de sesión en el navegador** y Windows no lo permite en ese momento, o cuando la URL no es válida.

1. **Compruebe la URL**  
   No use literalmente `USUARIO`: debe ser su usuario real o la URL que GitHub muestra en **Code → HTTPS**.

2. **Si el repositorio es público**  
   Puede descargarlo como **ZIP** en GitHub (**Code → Download ZIP**), descomprimirlo y en PowerShell hacer `cd` a la carpeta descomprimida; luego siga con `python -m venv .venv`, etc., igual que arriba.

3. **Si pide `Username` y `Password`**  
   - **Username:** su usuario de GitHub.  
   - **Password:** no use la contraseña de la cuenta; use un **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens). Pegue el token como contraseña.

4. **Si ya trabaja en el proyecto en Cursor/VS Code** (carpeta abierta en el disco, por ejemplo `D:\Proyectos\...\FiduEncuesta`)  
   **No necesita clonar de nuevo.** Abra PowerShell y ejecute:

   ```powershell
   cd D:\RUTA\A\SU\FiduEncuesta
   ```

   Continúe con `python -m venv .venv`… como en «Primera vez».

---

### Cada día: dos consolas

**Consola 1 — Backend** (no la cierre). Sustituya `RUTA` por la carpeta real donde está el proyecto (ejemplo: `D:\Proyectos\FiduEncuesta`):

```powershell
cd RUTA\FiduEncuesta
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

**Consola 2 — Pantalla web** (ventana nueva):

```powershell
cd RUTA\FiduEncuesta\frontend
npm run dev
```

Abra el navegador en **http://localhost:5173**

Para **detener**, en cada consola: **Ctrl+C**.

---

### ¿Sin Node.js?

Use solo la **Consola 1**. Entonces puede abrir la vista clásica en el navegador: http://127.0.0.1:8000/public/

---

### Más detalle (Linux, macOS, errores, clonación)

Más abajo está la guía **larga** paso a paso: **«Ejecución paso a paso desde la consola (sin uso de IA)»**.

---

## Requisitos

- **Git** (para clonar el repositorio)
- Python 3.11+
- Node.js 18+ y npm (solo para la interfaz React en `frontend/`)
- Consola: **PowerShell** o **Símbolo del sistema** en Windows; **Terminal** en Linux o macOS.

---

## Repositorio en GitHub

Organización / cuenta de referencia: **[juanpablo-castiblanco](https://github.com/juanpablo-castiblanco)**.

En su máquina el proyecto ya tiene **Git inicializado**, rama **`main`**, commits listos y, en muchos equipos, el remoto **`origin`** apuntando a  
`https://github.com/juanpablo-castiblanco/FiduEncuesta.git`.

### Por qué «no me ayuda a subir» desde el editor o la IA

Subir código exige **tu identidad en GitHub** (usuario + **token personal** o llave SSH). Eso **solo lo puede hacer tu sesión** en la consola o el navegador. Ni Cursor ni un script remoto pueden inventar esa contraseña/token por seguridad. Si ves **«Operación no permitida en esta plataforma»**, Git intentó abrir el login en el navegador y falló: ejecute el `push` en **PowerShell fuera del IDE** o use un **[Personal Access Token](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token)** cuando pida contraseña.

La organización puede tener **repositorios privados** o ninguno público aún ([página de la org](https://github.com/juanpablo-castiblanco)): hace falta permiso para **crear** el repo `FiduEncuesta` ahí (un administrador de la org puede crearlo y darle acceso).

### Publicar el código por primera vez

1. En GitHub, cree el repositorio vacío **`FiduEncuesta`** bajo la cuenta u organización que corresponda (**sin** README ni `.gitignore` generados por GitHub).
2. Abra **PowerShell de Windows** (mejor que la terminal integrada si falla el login), vaya al proyecto y suba:

```powershell
cd D:\Proyectos\Fiduciaria\FiduEncuesta
git remote -v
```

Si **no** aparece `origin` o la URL es incorrecta:

```powershell
git remote add origin https://github.com/juanpablo-castiblanco/FiduEncuesta.git
```

Si `origin` ya existe pero apunta mal:

```powershell
git remote set-url origin https://github.com/juanpablo-castiblanco/FiduEncuesta.git
```

Luego:

```powershell
git push -u origin main
```

- **Usuario:** su usuario de GitHub.  
- **Contraseña:** un **Personal Access Token** (tipo **classic**, permiso `repo`), no la contraseña de la cuenta de GitHub. [Crear token en GitHub](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token).

También puede usar **SSH** si tiene llaves configuradas:

```powershell
git remote set-url origin git@github.com:juanpablo-castiblanco/FiduEncuesta.git
git push -u origin main
```

### Script opcional (solo ejecuta el push)

En la raíz del repo existe **`scripts/push-a-github.ps1`**. Clic derecho → **Ejecutar con PowerShell** o:

```powershell
cd D:\Proyectos\Fiduciaria\FiduEncuesta
powershell -ExecutionPolicy Bypass -File .\scripts\push-a-github.ps1
```

### Ajustar autor de los commits (opcional)

Si desea que sus commits muestren su nombre y correo reales:

```powershell
git config user.name "Su Nombre"
git config user.email "su-email@ejemplo.com"
```

(Omita `--global` para aplicar solo a este repositorio.)

---

## Ejecución paso a paso desde la consola (sin uso de IA)

Siga los pasos en orden. No hace falta ningún asistente de código: solo consola, editor opcional y navegador.

### 1. Clonar el repositorio

Si **ya** descargó o copió el proyecto en su PC (ZIP o carpeta compartida), puede saltar este paso y abrir esa carpeta en la consola (continúe desde el paso 2).

Elija un directorio donde guardar el clon (por ejemplo `Proyectos`) y vaya hasta ahí:

**Windows (PowerShell):**

```powershell
cd D:\Proyectos
```

**Linux / macOS:**

```bash
cd ~/Proyectos
```

Clonar (sustituya la URL por la de **su** remoto—GitHub, GitLab, etc.—y el nombre de carpeta si lo desea):

```bash
git clone https://github.com/USUARIO/FiduEncuesta.git
```

Esto crea una carpeta con el nombre del repo (suele ser `FiduEncuesta`). Si prefiere otro nombre de carpeta:

```bash
git clone https://github.com/USUARIO/FiduEncuesta.git mi-carpeta
```

### 2. Entrar a la carpeta del proyecto

Todo lo que sigue se ejecuta **dentro** de la raíz del repo (donde están `app/`, `requirements.txt` y `frontend/`).

**Windows:**

```powershell
cd FiduEncuesta
```

**Linux / macOS:**

```bash
cd FiduEncuesta
```

(Si clonó con otro nombre de carpeta, use ese nombre en lugar de `FiduEncuesta`.)

### 3. Crear y activar el entorno virtual de Python

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (cmd):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Tras activar, el prompt suele mostrar `(.venv)`.

### 4. Instalar dependencias del backend

```bash
pip install -r requirements.txt
```

### 5. Archivo de entorno

**Windows:**

```powershell
copy .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Revise `.env` si necesita cambiar `DATABASE_URL` (por defecto apunta a SQLite en el proyecto).

### 6. Crear tablas en la base de datos (primera vez o nuevo entorno)

Con el entorno virtual **activado** y estando en la raíz del repo:

```bash
python scripts/init_db.py
```

### 7. Arrancar la API (FastAPI)

Deje esta ventana abierta. En la raíz del proyecto (con `venv` activado):

```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Debe aparecer un mensaje indicando que el servidor escucha en `http://127.0.0.1:8000`.

Compruebe en el navegador: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### 8. Arrancar la interfaz web (React + Vite)

Abra **una segunda consola** (no cierre la del paso 7). Vaya a la carpeta `frontend` **dentro del repo clonado**:

**Windows:**

```powershell
cd ruta\completa\al\repo\FiduEncuesta\frontend
```

**Linux / macOS:**

```bash
cd ~/ruta/al/repo/FiduEncuesta/frontend
```

Si la segunda consola ya está en la raíz del proyecto:

```bash
cd frontend
```

Instale dependencias del frontend **solo la primera vez** (o tras borrar `node_modules`):

```bash
npm install
```

Inicie el servidor de desarrollo:

```bash
npm run dev
```

Cuando Vite indique que está listo, abra en el navegador: [http://localhost:5173/](http://localhost:5173/).

### 9. Qué debe estar corriendo al mismo tiempo

| Ventana | Comando resumido | Puerto típico |
|---------|------------------|---------------|
| Backend | `uvicorn` (paso 7) | 8000 |
| Frontend | `npm run dev` (paso 8) | 5173 |

La SPA llama a la API mediante rutas `/api/...` que Vite envía al puerto 8000 (proxy en `frontend/vite.config.js`). Si solo abre el frontend sin el backend, verá errores al cargar datos.

### 10. Solo API + vista HTML legacy (sin Node)

Si no instala Node, puede usar solo el backend y la UI Jinja en:

[http://127.0.0.1:8000/public/](http://127.0.0.1:8000/public/)

Realice los pasos **1–7** (clonar, entrar al repo, `venv`, dependencias, `.env`, `init_db`, `uvicorn`) y omita el **paso 8**.

### 11. Detener los servidores

En cada consola: **Ctrl+C**.

---

## Configuración rápida (referencia)

Si **ya** tiene el código (por clonación o copia), desde la raíz del repo:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python scripts/init_db.py
```

En Linux/macOS: `source .venv/bin/activate` y `cp .env.example .env`.

## Ejecutar la API (desarrollo)

```bash
uvicorn app.main:app --reload
```

Documentación interactiva: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

Vista pública legacy (Jinja2 + resultados con Chart.js): [http://127.0.0.1:8000/public/](http://127.0.0.1:8000/public/)

## Interfaz web (React + Vite)

La aplicación principal de usuario y administración está en **`frontend/`** (React 18, Vite, Tailwind, Chart.js). Consumo **exclusivo** de la API en `/api/v1` vía servicios en `frontend/src/services/`. Detalle de arquitectura, DRY y diagramas: **[`DOCUMENTACION_UI.md`](DOCUMENTACION_UI.md)**.

**Desarrollo (dos terminales):**

1. API: `uvicorn app.main:app --reload` (puerto 8000).
2. SPA: en la carpeta `frontend/`, `npm install` y `npm run dev` (Vite en [http://127.0.0.1:5173](http://127.0.0.1:5173)). Las peticiones a `/api/...` se proxifican al backend según `vite.config.js`; también existe CORS para ese origen.

**Build de producción del frontend:**

```bash
cd frontend
npm install
npm run build
```

Los archivos estáticos quedan en `frontend/dist/` (sirven con cualquier servidor estático o detrás de un reverse proxy que enrute `/api` al servidor FastAPI).

### Endpoints principales (resumen)

| Área | Prefijo | Notas |
|------|---------|--------|
| API REST | `/api/v1` | Encuestas, preguntas, respuestas y resultados JSON (ver OpenAPI en `/docs`). |
| Salud | `/api/v1/health` | Comprobación de servicio. |
| UI pública legacy | `/public` | Formulario HTML Jinja2 (alternativa demostrable sin Node). |
| SPA React | *(servidor Vite o estático)* | Encuesta pública, panel admin, CRUD y gráficos vía JSON (`DOCUMENTACION_UI.md`). |

Rutas REST de encuestas incluyen: `POST/GET/PUT/DELETE /api/v1/surveys`, `GET .../detail`, `GET .../stats/dashboard`, CRUD de `.../questions` y `.../options`, `POST .../responses`, `GET .../results`.

## Base de datos

- URL configurada con **`DATABASE_URL`** en `.env` (ver `.env.example`); por defecto SQLite en `./surveys.db`.
- Entidades ORM: `Survey`, `Question`, `AnswerOption`, `SurveyResponse`, `QuestionResponse` (ver `app/models/`).
- Crear tablas localmente (idempotente: no borra datos existentes):

```bash
python scripts/init_db.py
```

En código, `app.database.init_db()` usa el mismo motor configurado por entorno. Para pruebas se puede pasar `init_db(bind=...)` con un motor SQLite en memoria.

## Pruebas

Ejecutar **toda** la suite (repositorios, servicios, API, UI mínima):

```bash
pytest
```

Solo una carpeta o archivo:

```bash
pytest tests/test_services.py -v
pytest tests/test_api_errors.py
```

Con **cobertura** del paquete `app` (requiere dependencias ya instaladas):

```bash
pytest --cov=app --cov-report=term-missing
```

**Cobertura esperada (orientativa, proyecto académico):** con la suite incluida, es razonable situar **≥ 70 %** de líneas en `app/` (plantillas HTML y archivos puramente declarativos suelen contar menos; no es obligatorio cubrir CDNs ni ficheros de configuración al 100 %).

### Qué cubre la suite

| Área | Archivos de prueba |
|------|-------------------|
| Repositorios | `test_repositories.py`, `test_repositories_errors.py` |
| Servicios (integración + mock) | `test_services.py`, `test_services_mock.py` |
| Endpoints REST | `test_api_surveys.py`, `test_api_errors.py`, `test_health.py` |
| Modelos / metadata | `test_models_metadata.py` |
| Vista pública HTML | `test_public_ui.py` |

La BD de tests usa SQLite **en memoria** con **StaticPool** (ver `tests/conftest.py`).

## Estructura (resumen)

| Carpeta / módulo | Rol |
|------------------|-----|
| `app/routes` | Routers HTTP (FastAPI) y vistas HTML públicas |
| `app/deps.py` | Factorías de servicios y sesión (**DIP** / FastAPI `Depends`) |
| `app/controllers` | Orquestación fina entre HTTP y servicios (p. ej. health) |
| `app/services` | Casos de uso y lógica de aplicación |
| `app/services/validation.py` | Reglas de existencia reutilizables (**DRY**) |
| `app/repositories` | Acceso a datos (adaptadores SQLAlchemy + `protocols.py`) |
| `app/models` | Modelos ORM |
| `app/schemas` | DTOs / validación Pydantic |
| `app/templates` | Plantillas Jinja2 (`/public`) |
| `frontend/` | SPA React + Vite (UI principal sobre la API REST) |
| `app/config` | Configuración y settings |
| `app/exceptions` | Errores de dominio y manejadores globales (**SRP** en política HTTP) |
| `scripts/` | Utilidades (`init_db.py`) |
| `tests` | Pruebas con pytest (`conftest.py`: SQLite en memoria + StaticPool) |

## Estado del proyecto

API REST, interfaz SPA (`frontend/`), vista pública HTML (`/public`), servicios y pruebas automatizadas (`pytest`) operativos para desarrollo local.
