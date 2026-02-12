# A2A Project — Demo Agente a Agente

Demo mínima de comunicación entre agentes (Investigador → Editor) con persistencia en PostgreSQL. Repositorio público para clonar, revisar y probar en local.

## Requisitos

- **Python** 3.12+ (recomendado: [uv](https://docs.astral.sh/uv/))
- **Node.js** (para migraciones con Prisma)
- **PostgreSQL** en ejecución (local o remoto)
- **API keys:** [Anthropic](https://console.anthropic.com/) (Claude) y [OpenAI](https://platform.openai.com/api-keys) (GPT-4o)

Tras clonar, copia `.env.example` a `.env` y rellena `ANTHROPIC_API_KEY`, `OPENAI_API_KEY` y `DATABASE_URL`.

## Cómo ejecutar

**Terminal (CLI):**
```bash
uv run python main.py
uv run python main.py "Otro tema"
```

**Interfaz web (Streamlit):**
```bash
uv run streamlit run app.py
```
Se abre el navegador con la app: puedes elegir el tema, ejecutar el flujo A2A y ver el historial de logs en la misma página.

## Migraciones con Prisma (v7)

El schema está definido en **Prisma 7**. La URL de la base de datos se configura en `prisma.config.ts` (no en el schema).

1. **Requisitos:** Node.js instalado y `DATABASE_URL` en tu `.env`.
2. Instalar dependencias para la CLI (carga de `.env`):
   ```bash
   npm install
   ```
3. Crear la migración inicial:
   ```bash
   npx prisma migrate dev --name init_agent_logs
   ```
4. Las migraciones se guardan en `prisma/migrations/`. Schema en `prisma/schema.prisma`, configuración en `prisma.config.ts`.

Documentación del schema:
- **Entidad-relación:** `schema/schema-er.md` (diagrama ER en Mermaid y tabla de entidades).
- **DBML:** `schema/schema.dbml` (para dbdiagram.io o otras herramientas DBML).
