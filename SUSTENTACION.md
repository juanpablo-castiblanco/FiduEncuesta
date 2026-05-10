# Sustentación técnica — FiduEncuesta

Documento de sustentación del proyecto **FiduEncuesta**: plataforma web de encuestas desarrollada como trabajo académico/técnico, con API REST, persistencia relacional, interfaz **SPA (React + Vite)** que consume la API y vista pública legacy en HTML (`/public`).

---

## 1. Introducción

**FiduEncuesta** es una aplicación backend que permite definir encuestas con preguntas de opción múltiple, registrar respuestas de forma anónima (desde el punto de vista del modelo actual) y consultar resultados agregados mediante conteos y porcentajes. El sistema está pensado para ejecutarse en entornos locales o de demostración, usando **SQLite** como motor por defecto.

El desarrollo prioriza la **claridad arquitectónica** (capas separadas), **principios SOLID y DRY**, y **pruebas automatizadas**, de modo que el código pueda explicarse y defenderse oralmente con apoyo de diagramas y ejemplos concretos.

---

## 2. Objetivo general

Diseñar e implementar una **plataforma de encuestas** accesible vía HTTP que cubra el ciclo de vida: creación de encuestas y preguntas, envío de respuestas por parte de usuarios finales y visualización de resultados estadísticos, sobre una base **mantenible** y **alineada con buenas prácticas de ingeniería de software**.

---

## 3. Objetivos específicos

1. Exponer una **API REST** documentada (OpenAPI/Swagger) para administración y consumo programático.
2. Persistir datos con **SQLAlchemy** y **SQLite**, modelando encuestas, preguntas, opciones y respuestas.
3. Aplicar **arquitectura por capas** (rutas, servicios, repositorios, modelos, esquemas).
4. Centralizar **validación** (Pydantic) y **errores de dominio** con respuestas HTTP coherentes.
5. Proveer **vista pública** (Jinja2 + Chart.js en `/public` y **SPA React** en `frontend/`) para responder y ver resultados consumiendo la misma API.
6. Incluir **pruebas con pytest** (repositorios, servicios, API) y **cobertura** orientativa del paquete `app`.

---

## 4. Alcance

### Incluido

- CRUD de encuestas vía API REST (`/api/v1/surveys`).
- Alta/edición de preguntas y opciones por encuesta vía API (`.../questions`, `.../questions/.../options`), delegando en **`QuestionService`**.
- **Interfaz web SPA** en `frontend/` (React, Vite, Tailwind, Chart.js): solo consume endpoints REST; arquitectura y reglas permanecen en backend. Documentación técnica dedicada: **[`DOCUMENTACION_UI.md`](DOCUMENTACION_UI.md)** (servicios frontend, endpoints por pantalla, diagramas Mermaid).
- Envío público de respuestas con validación de integridad (conjunto completo de preguntas, opciones coherentes).
- Cálculo de resultados: total de envíos, conteos y porcentajes por opción y por pregunta.
- Interfaz HTML mínima en `/public/...` y documentación de consumo JSON en esa página.
- Script de inicialización de esquema (`scripts/init_db.py`) y pruebas con BD en memoria.

### Fuera de alcance (mejoras futuras razonables)

- Autenticación de administradores y respondientes.
- Tipos de pregunta distintos a selección única por pregunta.
- Despliegue en producción (Docker, HTTPS, balanceo).
- Internacionalización (i18n) de la UI.

---

## 5. Justificación técnica

- **FastAPI** ofrece rendimiento adecuado, tipado nativo y generación automática de documentación OpenAPI, útil en contexto académico para mostrar contratos sin escribir documentación manual extensa.
- **SQLAlchemy 2** con modelo declarativo permite expresar relaciones y restricciones (p. ej. unicidad de respuesta por pregunta en un mismo envío) de forma explícita.
- **SQLite** elimina la necesidad de un servidor de base de datos separado en máquinas de desarrollo o laboratorio.
- **Pydantic** separa la validación de entrada/salida HTTP del modelo ORM, reduciendo acoplamiento entre transporte y persistencia.
- La **separación en capas** facilita pruebas unitarias e integración: los servicios pueden probarse con repositorios reales en SQLite en memoria o con mocks de los contratos (`Protocol`).

---

## 6. Arquitectura limpia aplicada

En este proyecto, la “arquitectura limpia” se interpreta de forma **pragmática**:

| Capa | Responsabilidad | Ubicación típica |
|------|-------------------|------------------|
| **Interfaz / entrega** | HTTP REST, plantillas HTML, serialización | `app/routes/`, `app/templates/` |
| **Casos de uso / aplicación** | Reglas de negocio, orquestación | `app/services/` |
| **Puertos** | Contratos de persistencia | `app/repositories/protocols.py` |
| **Adaptadores** | Implementación SQLAlchemy | `app/repositories/*_repository.py` |
| **Dominio persistido** | Entidades ORM | `app/models/` |
| **DTO / entrada-salida** | Esquemas Pydantic | `app/schemas/` |
| **Infraestructura** | Motor, sesión, configuración | `app/database.py`, `app/config/` |
| **Política transversal** | Errores HTTP centralizados | `app/exceptions/` |

Las rutas **no** contienen reglas de negocio complejas: delegan en servicios. Los servicios **no** abren conexiones SQL directamente: usan repositorios que encapsulan el acceso a datos.

### Diagrama de arquitectura (capas)

```mermaid
flowchart TB
    subgraph entrega["Capa de entrega"]
        R["Rutas FastAPI\n+ Jinja2 público"]
        SCH["Esquemas Pydantic"]
    end
    subgraph aplicacion["Capa de aplicación"]
        SVC["Servicios\n(Survey, Question, Response, Result)"]
        VAL["Validación de dominio\napp/services/validation.py"]
    end
    subgraph dominio_persist["Persistencia / dominio ORM"]
        MOD["Modelos SQLAlchemy"]
    end
    subgraph puertos["Puertos"]
        P["Protocolos\nISurveyRepository, ..."]
    end
    subgraph adaptadores["Adaptadores"]
        REP["Repositorios concretos"]
    end
    subgraph infra["Infraestructura"]
        DB["Engine + Session\napp/database.py"]
        CFG["Settings\napp/config/settings.py"]
    end

    R --> SCH
    R --> SVC
    SVC --> VAL
    SVC --> P
    REP -. implementa .-> P
    REP --> MOD
    REP --> DB
    MOD --> DB
    R --> CFG
    SVC --> CFG
```

---

## 7. Explicación de SOLID

Los cinco principios se relacionan con el proyecto así:

| Principio | Significado breve | Evidencia en FiduEncuesta |
|-----------|-------------------|---------------------------|
| **S** — *Single Responsibility* | Una clase/módulo debe tener una razón principal de cambio. | `SurveyService` orquesta encuestas; `SurveyRepository` solo persistencia. Los manejadores HTTP de errores están centralizados en `register_exception_handlers` (**un solo lugar** para mapear excepciones a códigos). |
| **O** — *Open/Closed* | Extensible sin modificar código existente de forma masiva. | Nuevos endpoints pueden añadirse con nuevos routers; nuevas consultas en repositorios sin cambiar contratos de servicio si se mantienen los `Protocol`. |
| **L** — *Liskov Substitution* | Las implementaciones deben poder sustituir a sus contratos sin romper el cliente. | Cualquier clase que cumpla `ISurveyRepository` puede inyectarse en `SurveyService` (p. ej. repositorio real o fake en tests). |
| **I** — *Interface Segregation* | Interfaces pequeñas y específicas. | `ISurveyRepository`, `IQuestionRepository`, etc., en lugar de un único “mega-repositorio”. |
| **D** — *Dependency Inversion* | Depender de abstracciones, no de detalles. | Servicios dependen de `Protocol`; la implementación SQLAlchemy es un detalle inyectable (`deps.py`). |

### Ejemplo concreto — DIP y OCP (`deps.py`)

Las factorías de dependencias construyen servicios con repositorios concretos, pero los **tipos** que consumen las rutas son los servicios; los tests pueden sustituir `get_db` o usar mocks sobre los protocolos.

```1:22:app/deps.py
"""
Factores de dependencias FastAPI (DIP).

Las rutas solicitan servicios y sesión sin instanciar adaptadores SQLAlchemy manualmente.
"""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.repositories import AnswerRepository, QuestionRepository, ResponseRepository, SurveyRepository
from app.services import QuestionService, ResponseService, ResultService, SurveyService


def get_survey_service(db: Session = Depends(get_db)) -> SurveyService:
    return SurveyService(SurveyRepository(db))
```

### Ejemplo concreto — SRP (`handlers.py`)

```1:14:app/exceptions/handlers.py
"""Registro centralizado de manejadores HTTP para errores de dominio (SRP)."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.exceptions.domain import InvalidSurveySubmissionError, NotFoundError


def register_exception_handlers(app: FastAPI) -> None:
    """Mapea excepciones de negocio a respuestas coherentes (único punto de política HTTP)."""

    @app.exception_handler(NotFoundError)
    async def _handle_not_found(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})
```

---

## 8. Explicación de DRY

**DRY** (*Don’t Repeat Yourself*) busca que cada pieza de conocimiento tenga **una representación autoritativa** en el código.

En este proyecto:

1. **Validación de existencia** (`require_survey`, `require_question`, `require_answer_option`) evita repetir `get_by_id` + `if None: raise` en cada método de servicio.
2. **Inyección de sesión** (`get_db`) y factorías en `deps.py` evitan repetir la construcción manual de repositorios en cada ruta.
3. **`SessionBoundRepository`** centraliza la referencia a `Session` en repositorios concretos.
4. **Agregación de resultados** en `ResultService` usa una única estructura intermedia (`defaultdict`) para contar respuestas.

### Ejemplo concreto — DRY en validación (`validation.py`)

```1:26:app/services/validation.py
"""
Reglas de existencia y pertenencia reutilizables entre servicios.

DRY: un solo lugar para “cargar o fallar”, evitando copiar `get_by_id` + `if None`
en cada método de aplicación.
"""

from __future__ import annotations

from app.exceptions.domain import (
    AnswerOptionNotFoundError,
    InvalidSurveySubmissionError,
    QuestionNotFoundError,
    SurveyNotFoundError,
)
from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.survey import Survey
from app.repositories.protocols import IAnswerRepository, IQuestionRepository, ISurveyRepository


def require_survey(surveys: ISurveyRepository, survey_id: int) -> Survey:
    entity = surveys.get_by_id(survey_id)
    if entity is None:
        raise SurveyNotFoundError(survey_id)
    return entity
```

### Ejemplo concreto — DIP en contratos (`protocols.py`)

```1:27:app/repositories/protocols.py
"""
Contratos de repositorio (ports).

DIP (Dependency Inversion): la capa de aplicación/servicios debe depender de estos
protocolos, no de implementaciones SQLAlchemy concretas. Así se pueden sustituir
adaptadores (tests con fake/in-memory, otro ORM) sin cambiar reglas de uso.
"""

from __future__ import annotations

from typing import Protocol

from app.models.answer_option import AnswerOption
from app.models.question import Question
from app.models.question_response import QuestionResponse
from app.models.survey import Survey
from app.models.survey_response import SurveyResponse


class ISurveyRepository(Protocol):
    """Contrato de persistencia para encuestas (ISP: solo operaciones de Survey)."""

    def add(self, survey: Survey) -> Survey: ...
    def save(self, survey: Survey) -> Survey: ...
    def get_by_id(self, survey_id: int) -> Survey | None: ...
    def list_all(self, *, offset: int = 0, limit: int = 100) -> list[Survey]: ...
    def delete_by_id(self, survey_id: int) -> bool: ...
```

---

## 9. Tecnologías utilizadas

| Tecnología | Uso |
|------------|-----|
| **Python 3.11+** | Lenguaje base |
| **FastAPI** | Framework HTTP y OpenAPI |
| **Uvicorn** | Servidor ASGI |
| **SQLAlchemy 2** | ORM y consultas |
| **SQLite** | Base de datos embebida |
| **Pydantic / pydantic-settings** | Validación y configuración por entorno |
| **Jinja2** | Plantillas HTML (`/public`) |
| **Chart.js** (CDN) | Gráficos de barras en resultados |
| **pytest**, **httpx**, **pytest-cov** | Pruebas y cobertura |

---

## 10. Endpoints principales

La API REST se monta bajo el prefijo **`/api/v1`**. La interfaz HTML pública bajo **`/public`**.

### REST (encuestas)

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/api/v1/surveys` | Crear encuesta |
| GET | `/api/v1/surveys` | Listar (paginación `skip` / `limit`) |
| GET | `/api/v1/surveys/{id}` | Detalle |
| PUT | `/api/v1/surveys/{id}` | Actualizar |
| DELETE | `/api/v1/surveys/{id}` | Eliminar |
| POST | `/api/v1/surveys/{id}/questions` | Añadir pregunta |
| POST | `/api/v1/surveys/{id}/responses` | Enviar respuestas (público lógico) |
| GET | `/api/v1/surveys/{id}/results` | Resultados agregados (JSON) |

### Otros

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/api/v1/health` | Estado del servicio |

### Vista pública (HTML)

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET | `/public/` | Guía y ejemplo `fetch` al endpoint de resultados |
| GET | `/public/surveys/{id}` | Formulario de respuesta |
| POST | `/public/surveys/{id}/submit` | Procesar formulario |
| GET | `/public/surveys/{id}/results` | Resultados con tablas y Chart.js |

---

## 11. Estrategia de pruebas

- **Configuración**: `tests/conftest.py` define un motor SQLite en memoria con **StaticPool** (compartido entre conexiones del `TestClient`) y override de `get_db`.
- **Repositorios**: pruebas de CRUD y casos límite (`delete` sin fila).
- **Servicios**: pruebas de integración con sesión real; pruebas con **mock** de repositorios donde conviene aislar reglas (`test_services_mock.py`).
- **API**: `TestClient` sobre endpoints REST; validación **422**, errores de dominio **404/400**.
- **Cobertura**: `pytest --cov=app --cov-report=term-missing`; la suite actual del proyecto apunta a **≥ 70 %** como referencia académica razonable.

---

## 12. Escalabilidad y mantenibilidad

**Escalabilidad (horizontal):** la aplicación es **stateless** respecto a la sesión HTTP entre requests; el estado vive en la base de datos. Para escalar habría que sustituir SQLite por PostgreSQL/MySQL, usar un pool de conexiones adecuado y, si hubiera colas o websockets, introducir Redis u otro broker según necesidad.

**Mantenibilidad:** capas claras, contratos explícitos (`Protocol`), manejadores de error únicos y pruebas automatizadas reducen el costo de cambio. Añadir un nuevo tipo de informe implica extender `ResultService` o un nuevo servicio sin reescribir toda la API.

---

## 13. Riesgos y mejoras futuras

| Riesgo / limitación | Mitigación o mejora |
|---------------------|---------------------|
| SQLite y concurrencia escrita intensa | Migrar a motor cliente/servidor y transacciones explícitas. |
| Sin autenticación | Añadir OAuth2/JWT o sesiones para administración. |
| Administración solo local | En producción: auth, HTTPS y despliegue coordinado API + build estático del SPA. |
| Agregaciones en Python para estadísticas | Para grandes volúmenes, proyectar consultas SQL o vistas materializadas. |
| Plantillas HTML sin CSP estricto | En producción, políticas de seguridad de contenido y HTTPS. |

---

## 14. Instrucciones de despliegue local

Para una **guía numerada paso a paso solo por consola** (`git clone`, activación de `venv`, `init_db`, dos terminales para API + frontend React, URLs), véase **`README.md`**, sección **«Ejecución paso a paso desde la consola (sin uso de IA)»**.

Los mismos pasos están resumidos aquí abajo y en **`README.md`** (*Configuración rápida*, *Ejecutar la API*, *Base de datos* y *Pruebas*) para uso operativo diario; el siguiente bloque replica el flujo mínimo para la sustentación (solo backend).

```bash
# 1. Entorno virtual (recomendado)
python -m venv .venv
.venv\Scripts\activate

# 2. Dependencias
pip install -r requirements.txt

# 3. Variables de entorno (opcional)
copy .env.example .env

# 4. Esquema en SQLite local
python scripts/init_db.py

# 5. Servidor de desarrollo
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Documentación interactiva: **http://127.0.0.1:8000/docs**
- Vista pública: **http://127.0.0.1:8000/public/**

**Pruebas:**

```bash
pytest
pytest --cov=app --cov-report=term-missing
```

---

## 15. Conclusiones

**FiduEncuesta** cumple un objetivo académico claro: demostrar que es posible construir una API REST coherente con **separación de capas**, **principios SOLID y DRY aplicados con intención**, y **pruebas reproducibles**. La combinación de FastAPI, SQLAlchemy y Pydantic facilita la lectura del código y la defensa oral del diseño. Las limitaciones actuales (SQLite, ausencia de autenticación avanzada) son conscientes y dejan abierta una línea de mejoras futuras sin invalidar la base arquitectónica presentada.

---

## Anexos: diagramas Mermaid adicionales

### Diagrama de componentes (despliegue lógico)

```mermaid
flowchart LR
    subgraph cliente["Cliente"]
        BR["Navegador"]
        CLI["Cliente HTTP / scripts"]
    end
    subgraph app_py["Aplicación Python"]
        UV["Uvicorn"]
        FA["FastAPI"]
        JIN["Jinja2"]
    end
    subgraph datos["Datos"]
        SQL["SQLite\n(surveys.db)"]
    end
    BR --> UV
    CLI --> UV
    UV --> FA
    FA --> JIN
    FA --> SQL
```

### Diagrama de clases (simplificado)

```mermaid
classDiagram
    class Survey {
        +int id
        +str title
        +list questions
    }
    class Question {
        +int id
        +int survey_id
        +str prompt
        +list answer_options
    }
    class AnswerOption {
        +int id
        +int question_id
        +str label
    }
    class SurveyResponse {
        +int id
        +int survey_id
        +datetime submitted_at
    }
    class QuestionResponse {
        +int id
        +int survey_response_id
        +int question_id
        +int answer_option_id
    }
    class SurveyService {
        +create()
        +get_by_id()
    }
    class ISurveyRepository {
        <<Protocol>>
        +get_by_id()
    }
    class SurveyRepository {
        +get_by_id()
    }
    Survey "1" --> "*" Question
    Question "1" --> "*" AnswerOption
    Survey "1" --> "*" SurveyResponse
    SurveyResponse "1" --> "*" QuestionResponse
    QuestionResponse --> Question
    QuestionResponse --> AnswerOption
    SurveyService ..> ISurveyRepository : usa
    SurveyRepository ..|> ISurveyRepository : implementa
```

### Modelo entidad-relación

```mermaid
erDiagram
    SURVEY ||--o{ QUESTION : contiene
    QUESTION ||--o{ ANSWER_OPTION : tiene
    SURVEY ||--o{ SURVEY_RESPONSE : recibe
    SURVEY_RESPONSE ||--o{ QUESTION_RESPONSE : compone
    QUESTION ||--o{ QUESTION_RESPONSE : referencia
    ANSWER_OPTION ||--o{ QUESTION_RESPONSE : elige

    SURVEY {
        int id PK
        string title
        text description
        datetime created_at
    }
    QUESTION {
        int id PK
        int survey_id FK
        text prompt
        int position
    }
    ANSWER_OPTION {
        int id PK
        int question_id FK
        text label
        int position
    }
    SURVEY_RESPONSE {
        int id PK
        int survey_id FK
        datetime submitted_at
    }
    QUESTION_RESPONSE {
        int id PK
        int survey_response_id FK
        int question_id FK
        int answer_option_id FK
    }
```

---

*Documento generado para sustentación del proyecto FiduEncuesta — 2026.*
