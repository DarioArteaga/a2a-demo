# Schema entidad-relación — A2A Project

## Descripción

Schema de la base de datos para la demo de comunicación **Agente a Agente (A2A)**. Por ahora existe una sola entidad: los logs de cada agente, que permiten persistir cada respuesta y que otro agente (o el mismo flujo) pueda leerla.

---

## Diagrama entidad-relación (Mermaid)

```mermaid
erDiagram
    agent_logs {
        int id PK "SERIAL, autoincrement"
        varchar_100 agent_name "NOT NULL"
        text message "NOT NULL"
        timestamptz timestamp "NOT NULL, default NOW()"
    }

    agent_logs ||--o{ agent_logs : "secuencia por timestamp"
```

*Nota: no hay relaciones FK entre tablas; la “relación” es temporal (el Editor consume el último log del Investigador por orden de tiempo).*

---

## Diagrama entidad-relación (textual)

```
┌─────────────────────────────────────────────────────────────┐
│                      agent_logs                             │
├─────────────────────────────────────────────────────────────┤
│ PK  id           SERIAL                                     │
│     agent_name   VARCHAR(100)  NOT NULL                     │
│     message      TEXT           NOT NULL                    │
│     timestamp    TIMESTAMPTZ    NOT NULL  DEFAULT NOW()     │
└─────────────────────────────────────────────────────────────┘
```

---

## Entidades

### agent_logs

| Atributo    | Tipo         | Restricciones     | Descripción                                      |
|------------|--------------|-------------------|--------------------------------------------------|
| **id**     | SERIAL       | PK, autoincrement | Identificador único del registro.                |
| agent_name | VARCHAR(100) | NOT NULL          | Nombre del agente (ej. `Investigador`, `Editor`).|
| message    | TEXT         | NOT NULL          | Contenido generado por el agente.                |
| timestamp  | TIMESTAMPTZ  | NOT NULL, DEFAULT NOW() | Fecha y hora de creación del log (con zona horaria). |

**Comentarios:**
- Cada fila = una respuesta generada por un agente.
- El flujo A2A escribe aquí el reporte del Agente A y luego la crítica del Agente B.
- Consultas típicas: “último log del agente X” o “último log global” (por `timestamp DESC`).

---

## Migración con Prisma

1. Tener Node.js instalado y `DATABASE_URL` en `.env`.
2. En la raíz del proyecto:
   - `npx prisma migrate dev --name init_agent_logs` para crear la migración inicial.
   - Las migraciones se guardan en `prisma/migrations/` y el schema en `prisma/schema.prisma`.

El schema en **DBML** (`schema/schema.dbml`) refleja el mismo diseño y sirve para documentación y para herramientas como dbdiagram.io.
