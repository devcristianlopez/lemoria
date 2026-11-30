# Roadmap

## Fase 1 — Core Memory (completada)
- [x] PostgreSQL nativo o en Docker — si ya responde en el puerto configurado, se respeta y no se toca; Docker queda como alternativa, no como requisito
- [x] Proyectos (CRUD)
- [x] Conversaciones y mensajes
- [x] PRDs y specs
- [x] Tareas (create, list, status)
- [x] Decisiones técnicas (ADR log)
- [x] Contexto jerárquico (global → project → task → agent)
- [x] Errores y soluciones

## Fase 2 — Orquestación (completada)
- [x] Agente mayor/orquestador (modo primary, default_agent)
- [x] 8 subagentes especializados (implementation, frontend, db, testing, github, review, documentation)
- [x] Delegación con contexto mínimo
- [x] Flujo SDD completo (idea → memory update)
- [x] CLI con Click (project, conv, flow, task, decision, agent)
- [x] Instalación global (`uv` → venv propio → `pip`, en ese orden de preferencia)
- [x] Mejores prácticas por agente (SOLID, FIRST, Diátaxis, etc.)

## Fase 3 — GitHub Intelligence (completada)
- [x] Registro de commits vinculados a tareas
- [x] Registro de pushes con PRs
- [x] Archivos modificados por commit
- [x] github-agent con detección de gh CLI
- [x] Conventional commits
- [x] GitHub Flow (branch strategy)

## Fase 4 — Obsidian Sync (completada)
- [x] Exportación a Markdown (vault service)
- [x] Vault configurable por proyecto
- [x] Sincronización bidireccional (PostgreSQL ↔ Obsidian) — `vault restore` reconstruye DB desde markdown
- [x] Knowledge graph navegable — decisiones, flow steps, PRDs exportados con wikilinks + frontmatter
- [ ] Watch de cambios en vault (pendiente)

## Fase 4.5 — Ingeniería de Calidad (completada)
- [x] 8 enums tipados con CheckConstraints en 7 modelos (integridad a nivel DB)
- [x] 228 tests automatizados (pytest, SQLite in-memory)
- [x] CI en GitHub Actions (matrix Python 3.11/3.12/3.13, PostgreSQL, ruff, Codecov)
- [x] FlowStep state machine (flow step CLI + orquestador resumible)
- [x] CLI completo: spec, error, context commands
- [x] Agentes refactorizados a inglés genérico (implementation-agent, frontend-agent)
- [x] 7 skills modulares (frontend, backend, database, testing, code-review, git-workflow, documentation)
- [x] Context7 MCP server para documentación en tiempo real
- [x] Instalador actualizado con Context7 opcional + 8 skills
- [x] Instalador portable a Arch/Python 3.14 — cadena `uv` → venv → `pip`, detección de Docker en dos estados (`docker info` en vez de `docker compose version`), y guía de PostgreSQL nativo antes que Docker con advertencia de que el grupo `docker` equivale a root

## Fase 5 — Semantic Memory (pendiente)
- [ ] pgvector extension
- [ ] Embeddings (generación y almacenamiento)
- [ ] Búsqueda semántica sobre memoria
- [ ] RAG (Retrieval Augmented Generation)
- [ ] Recomendación de contexto relevante

## Fase 6 — Multi-proyecto y colaboración (futuro)
- [ ] Templates de proyecto
- [ ] Import/export de memoria
- [ ] Múltiples desarrolladores
- [ ] Lemoria server mode

## Fase 7 — Camino a 1.0 (en curso)

Auditoría de estabilidad del 2026-11-30 y contrato de salida de 1.0:
**[`ROADMAP-1.0.md`](ROADMAP-1.0.md)**.

Resumen de bloqueadores (detalle, evidencia y verificaciones en el documento):

- [ ] P0 Empaquetar agentes y skills en el wheel + `lemoria install-agents`
- [ ] P0 Release automatizado (build → PyPI → GitHub Release)
- [ ] P0 Migraciones Alembic con baseline y upgrade automático
- [ ] P0 CI contra PostgreSQL real con FKs enforced
- [ ] P0 Preflight de DB y errores accionables (sin tracebacks)
- [ ] P0 Integridad del esquema (unique, índices, `ondelete`)
- [ ] P0 Arranque automático de PostgreSQL local (`docker.service` está `disabled`)
- [ ] P1 Type checking, formato, shellcheck, cobertura con gate, dependabot
- [ ] P1 Matriz CI 3.11–3.14 + instalación end-to-end en limpio
- [ ] P2 Desacople del core respecto de OpenCode y Omarchy

Las tareas viven en la base de datos de Lemoria (proyecto `Lemoria`, PRD
`68517027-8fd5-4434-8533-b86bacaa3795`) para trazabilidad completa.
