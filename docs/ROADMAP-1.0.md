# Camino a Lemoria 1.0

> **Estado:** auditoría del 2026-11-30 sobre `main` @ `51bfa07` (v0.3.0 + `[Unreleased]`).
> **Naturaleza:** este documento es el *contrato de salida* de 1.0. Si un ítem del
> checklist de la sección 4 no se cumple, no hay 1.0, por más que la suite esté verde.
> **Trazabilidad:** cada tarea de la sección 6 existe en la base de datos de Lemoria
> (proyecto `Lemoria`, PRD `68517027-8fd5-4434-8533-b86bacaa3795`).

---

## 1. Veredicto

Lemoria es **estable en el happy path del mantenedor**: 252 tests verdes sobre SQLite,
`ruff check .` limpio, CI verde en 3.11/3.12/3.13.

Lemoria **no es un producto 1.0**: no se puede instalar sin clonar el repositorio, los
datos no tienen garantía de supervivencia entre versiones y el CI no prueba la base de
datos que el producto exige.

Estabilidad interna ≠ 1.0. Un 1.0 es un contrato: artefacto instalable, versionado, con
datos que sobreviven upgrades y verificación real de lo que se promete.

---

## 2. Evidencia de la auditoría

| Hallazgo | Verificación | Impacto |
|---|---|---|
| No existe paquete instalable | `pypi.org/pypi/lemoria/json` → 404. El wheel 0.3.0 tiene 44 archivos, solo Python: sin `.opencode/agents`, sin `.opencode/skills`, sin `install.sh`, sin `alembic.ini` | Nadie puede instalar el producto sin clonar el repo |
| Migraciones inexistentes | `alembic>=1.13` en deps y `alembic.ini` con `script_location = database/migrations` → **el directorio no existe**; 0 referencias a alembic en el código. Migrar = `_ADDED_COLUMNS` (2 columnas) con `ALTER TABLE` | Un upgrade puede dejar la DB inconsistente |
| El CI de PostgreSQL no prueba PostgreSQL | `tests/conftest.py` siempre usa `sqlite:///:memory:`; el step "integration — PostgreSQL" repite los mismos tests con env vars. SQLite no aplica FKs por defecto | El badge promete algo que no se verifica |
| Tracebacks en el primer contacto | Con Postgres caído, `lemoria project list` emite ~20 líneas de `sqlalchemy.exc.OperationalError` | Fricción y mala primera impresión |
| Release congelado con breaking changes | Último tag `v0.3.0` (2026-09-30); `[Unreleased]` elimina el plugin Ctrl+P, `/lemoria` y los comandos JSON | Semver roto; 0.4.0 pendiente desde hace dos meses |
| Integridad de datos | `projects.name` sin `unique`; 16 tablas con FKs sin `ondelete`; **1 solo índice** en todo el esquema | Duplicados, huérfanos y degradación con volumen |
| Cobertura | 66% global · `cli.py` **41%** (1.494 líneas en un archivo) · `core.py` 19% · `orchestrator.py` 29% | La superficie que usa el orquestador no está cubierta |
| Calidad automatizada | Sin mypy/pyright, sin `ruff format --check` (23 archivos sin formatear), sin shellcheck para 985 líneas de bash, sin dependabot, sin gate de cobertura | Los errores llegan al usuario, no al CI |
| Acoplamiento | El producto asume OpenCode v2 + Omarchy/Arch (panel QML, telemetría de `opencode.db`) | Un cambio de editor o de DE rompe el producto |
| Reproducibilidad | `uv.lock` existe pero CI instala con pip; deps con `>=` sin techo (ya rompió: SQLAlchemy 2.1/psycopg2) | Builds no reproducibles |
| Python real vs CI | Venv del mantenedor: 3.14.8; CI prueba 3.11/3.12/3.13 | La versión de uso diario no está en la matriz |

---

## 3. Por qué todavía no es 1.0

1. **No se puede instalar.** Solo `git clone` + `./install.sh`. `pip install lemoria`
   daría un CLI sin agentes ni skills: producto muerto.
2. **No hay garantía sobre los datos.** Sin migraciones, cada cambio de esquema es un
   `ALTER` artesanal que solo corre si el usuario recuerda ejecutar `lemoria init`.
3. **El CI miente por omisión.** Publicita PostgreSQL y corre SQLite.
4. **Hay breaking changes sin versión.** Legal en 0.x, imperdonable en 1.0; la deuda ya
   está acumulada en `[Unreleased]`.
5. **El core está atado a dos dependencias frágiles** (OpenCode v2 + Omarchy). El 1.0 del
   core (memoria + SDD + trazabilidad) no debe romperse por un editor o un DE.

---

## 4. Definición de 1.0 (checklist de salida)

Ningún ítem es opcional. Cada uno tiene una verificación objetiva.

- [ ] `uv tool install lemoria` en máquina limpia → `lemoria init` → los 8 agentes y 8
      skills quedan disponibles **sin clonar el repositorio**.
- [ ] `alembic upgrade head` es idempotente y `lemoria init` lo ejecuta; upgrade
      `0.9 → 1.0` probado con DB real **y datos existentes**, sin pérdida de filas.
- [ ] La suite corre contra **PostgreSQL 16 real** en CI, además de SQLite, con FKs
      enforced en ambos motores.
- [ ] Cero tracebacks: todo error de entorno tiene mensaje accionable y exit code
      documentado.
- [ ] Cobertura ≥ 80% global y ≥ 70% en `cli`, con gate que rompe el build.
- [ ] `mypy --strict` (o pyright), `ruff format --check` y `shellcheck` bloqueantes en CI.
- [ ] Release automático y reproducible desde tag: build → PyPI → GitHub Release con las
      notas del CHANGELOG.
- [ ] Docs: quickstart verificado en contenedor limpio, referencia CLI, troubleshooting y
      guía de upgrade.
- [ ] Matriz CI 3.11–3.14 + job de instalación end-to-end en contenedor limpio.
- [ ] Alcance escrito: qué es core 1.0 y qué es integración opcional (OpenCode, Omarchy).

---

## 5. Fases de trabajo

| Fase | Objetivo | Tareas | Esfuerzo |
|---|---|---|---|
| **A — Instalable** | Que `uv tool install lemoria` funcione en limpio | P0-1, P0-2, P1-4 | 1–2 semanas |
| **B — Datos seguros** | Que un upgrade no pierda ni corrompa memoria | P0-3, P0-6 | 1 semana |
| **C — CI honesto** | Que el CI verifique lo que promete | P0-4, P1-1, P1-2, P1-3 | 3–5 días |
| **D — UX de fallo** | Que el primer contacto no sea un traceback | P0-5, P0-7 | 2–3 días |
| **E — Release** | Publicar 0.4.0, luego 0.9.0-rc y 1.0.0 | P1-5, meta | 1 semana |
| **F — Desacople** | Core independiente del editor y del DE | P2-1 | 1–2 semanas (no bloquea 1.0 si el alcance queda escrito) |

**Quick wins (< 1 hora, hacer primero):** borrar el `alembic.ini` huérfano o crear
`database/migrations`; `ruff format .`; añadir `.ruff_cache/` y `.pytest_cache/` al
`.gitignore`; taggear 0.4.0 con el breaking change acumulado.

---

## 6. Tareas INVEST registradas en Lemoria

Proyecto `Lemoria` (`a3c61919-2dfd-4923-aa4c-059e2198caab`), PRD
`68517027-8fd5-4434-8533-b86bacaa3795`. Cada tarea es independiente, estimable y
verificable por sí sola.

### P0 — Bloqueadores de 1.0

| ID | Tarea | Tamaño | Verificación |
|---|---|---|---|
| `058acf81` | P0-1 Empaquetar agentes y skills en el wheel | M | Wheel instalado en venv limpio contiene 8 agentes + 8 skills y `lemoria install-agents` los despliega |
| `295ff3a0` | P0-2 Workflow de release con PyPI y GitHub Release | M | Tag de prueba publica artefacto consumible con `uv tool install` |
| `5debbb11` | P0-3 Migraciones Alembic con baseline y upgrade automático | M | DB 0.3.0 migrada a 1.0 sin perder filas, con test contra Postgres |
| `9733649b` | P0-4 CI contra PostgreSQL real con FKs enforced | S | Un test que viola una FK falla en ambos motores |
| `701d40e5` | P0-5 Preflight de DB y errores accionables en el CLI | S | Test con DB inalcanzable comprueba mensaje y exit code |
| `44337d8e` | P0-6 Integridad del esquema (unique, índices, ondelete) | S | Duplicado rechazado; `EXPLAIN` sin seq scan por `project_id` |
| `58835068` | P0-7 Arranque automático de PostgreSQL local | S | Reboot limpio y `pg_isready` responde sin intervención |

### P1 — Madurez de ingeniería

| ID | Tarea | Tamaño | Verificación |
|---|---|---|---|
| `e84a2312` | P1-1 Type checking, formato y shellcheck en CI | M | CI falla si mypy, ruff format o shellcheck reportan errores |
| `e9553855` | P1-2 Dividir `cli.py` y elevar cobertura con gate | L | Paquete `cli/` por dominio; 80% global y 70% en cli con gate |
| `4139ed86` | P1-3 Dependabot y builds reproducibles | S | `uv sync --locked` en CI y PRs automáticos de dependencias |
| `a46045ad` | P1-4 Matriz CI 3.11–3.14 y prueba de instalación en limpio | M | Job end-to-end verde en contenedor limpio |
| `a7eba594` | P1-5 Documentación operativa faltante | M | Referencia CLI, `TROUBLESHOOTING.md` y guía de upgrade publicadas |

### P2 — Producto y comunidad

| ID | Tarea | Tamaño | Verificación |
|---|---|---|---|
| `a01ee691` | P2-1 Desacoplar el core de OpenCode y Omarchy | L | Core sin imports ni rutas de editor/DE; extras opcionales |
| `513b5f9b` | P2-2 Gobernanza mínima del repositorio | S | `CODE_OF_CONDUCT.md`, labels, plantilla de release, autoría unificada |
| `3411fe47` | P2-3 Higiene del repo y badges dinámicos | S | Badge de tests dinámico; caches ignorados |

### Meta (esta entrega)

| ID | Tarea | Estado |
|---|---|---|
| `1ddf38a0` | Documentar el roadmap a 1.0 | completada |
| `bc339344` | Commit y push del roadmap | completada |

---

## 7. Riesgos

| Riesgo | Probabilidad | Mitigación |
|---|---|---|
| Corrupción de la DB por apagados sucios (contenedor matado sin `down`) | Media | P0-7 + `docker compose down` antes de apagar; backups del volumen `pgdata` |
| Un cambio de OpenCode v2→v3 rompe telemetría y agentes | Alta | P2-1 (extras opcionales) y tests de contrato sobre el esquema de `opencode.db` |
| Dependencias sin techo rompen el build (ya pasó con SQLAlchemy 2.1) | Alta | P1-3 + `uv.lock` en CI |
| Bus factor 1 | Alta | P2-2 (gobernanza) + docs operativas (P1-5) |
| Declarar 1.0 sin artefacto instalable | Media | Este checklist es bloqueante por definición |

---

## 8. Proceso de release

```
0.3.0  (actual)
  ↓  breaking changes acumulados en [Unreleased]
0.4.0  ← primer release con el paquete instalable y migraciones
  ↓  cierre de P1
0.9.0-rc1 … rcN  ← release candidate contra el checklist de la sección 4
  ↓  checklist 100% verificado en máquina limpia
1.0.0  ← tag + GitHub Release + PyPI + docs versionadas
```

Reglas:

- 1.0 **solo** cuando el checklist de la sección 4 esté completo y verificado en limpio.
- Después de 1.0: SemVer estricto; ningún breaking change sin major.
- Cada release incluye las notas del CHANGELOG como cuerpo del GitHub Release.

---

## 9. Operación: PostgreSQL local

El 2026-11-30 el host reinició y Postgres no arrancó: `docker.service` está `disabled`
y solo `docker.socket` está `enabled`, así que el daemon se activa recién cuando un
cliente lo toca. El contenedor `lemoria-db` tiene `restart: unless-stopped`, pero esa
política solo actúa cuando el daemon arranca.

Opciones (P0-7), en orden de preferencia:

1. `sudo systemctl enable --now docker` — el daemon arranca en cada boot.
2. Unit systemd dedicada que ejecute `docker compose up -d` en `lemoria/`.
3. PostgreSQL nativo (lo que `install.sh` prefiere si detecta el puerto ocupado).

En todos los casos: apagar con `docker compose down` o `systemctl stop docker` para que
Postgres haga un checkpoint limpio y no dependa del crash recovery.

---

## 10. Cómo verificar el progreso

```bash
# Estado de las tareas del roadmap
lemoria task list a3c61919-2dfd-4923-aa4c-059e2198caab

# Estado del flujo SDD de este roadmap
lemoria flow status 68517027-8fd5-4434-8533-b86bacaa3795

# Decisiones (ADR) registradas
lemoria decision list a3c61919-2dfd-4923-aa4c-059e2198caab

# Cobertura real (debe subir de 66% a 80%)
LEMORIA_ENV=test uv run pytest tests/ --cov=lemoria --cov=database --cov-report=term-missing

# ¿El paquete es instalable? (falla hoy)
uv build && uv tool install ./dist/lemoria-*.whl && lemoria init
```
