"""
Lógica de persistencia en PostgreSQL para los logs de agentes A2A.
"""

import os
from contextlib import contextmanager
from datetime import datetime

import psycopg
from pydantic import BaseModel, Field


# --- Modelos Pydantic para validación ---

class AgentLogCreate(BaseModel):
    """Datos para crear un registro en agent_logs."""
    agent_name: str = Field(..., min_length=1, max_length=100)
    message: str = Field(..., min_length=1)


class AgentLogRecord(BaseModel):
    """Registro leído de agent_logs (incluye id y timestamp)."""
    id: int
    agent_name: str
    message: str
    timestamp: datetime


def get_connection_string() -> str:
    """Obtiene la URL de conexión desde variable de entorno."""
    url = os.getenv("DATABASE_URL")
    if not url:
        raise ValueError(
            "Falta DATABASE_URL. Cópialo desde .env.example a .env y configúralo."
        )
    return url


@contextmanager
def get_connection():
    """Context manager para conexión a PostgreSQL."""
    conn = psycopg.connect(get_connection_string())
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Crea la tabla agent_logs si no existe."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS agent_logs (
                    id SERIAL PRIMARY KEY,
                    agent_name VARCHAR(100) NOT NULL,
                    message TEXT NOT NULL,
                    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW()
                );
            """)


def insert_log(agent_name: str, message: str) -> AgentLogRecord:
    """Inserta un log y devuelve el registro creado (validado con Pydantic)."""
    data = AgentLogCreate(agent_name=agent_name, message=message)
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO agent_logs (agent_name, message, timestamp)
                VALUES (%s, %s, NOW())
                RETURNING id, agent_name, message, timestamp;
                """,
                (data.agent_name, data.message),
            )
            row = cur.fetchone()
    return AgentLogRecord(
        id=row[0],
        agent_name=row[1],
        message=row[2],
        timestamp=row[3],
    )


def get_latest_log_by_agent(agent_name: str) -> AgentLogRecord | None:
    """Devuelve el último log del agente dado, o None si no hay ninguno."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, agent_name, message, timestamp
                FROM agent_logs
                WHERE agent_name = %s
                ORDER BY timestamp DESC
                LIMIT 1;
                """,
                (agent_name,),
            )
            row = cur.fetchone()
    if not row:
        return None
    return AgentLogRecord(
        id=row[0],
        agent_name=row[1],
        message=row[2],
        timestamp=row[3],
    )


def get_latest_log() -> AgentLogRecord | None:
    """Devuelve el último log insertado (cualquier agente)."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, agent_name, message, timestamp
                FROM agent_logs
                ORDER BY timestamp DESC
                LIMIT 1;
                """
            )
            row = cur.fetchone()
    if not row:
        return None
    return AgentLogRecord(
        id=row[0],
        agent_name=row[1],
        message=row[2],
        timestamp=row[3],
    )


def get_recent_logs(limit: int = 50) -> list[AgentLogRecord]:
    """Devuelve los últimos N logs (ordenados por timestamp descendente)."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, agent_name, message, timestamp
                FROM agent_logs
                ORDER BY timestamp DESC
                LIMIT %s;
                """,
                (limit,),
            )
            rows = cur.fetchall()
    return [
        AgentLogRecord(id=r[0], agent_name=r[1], message=r[2], timestamp=r[3])
        for r in rows
    ]
