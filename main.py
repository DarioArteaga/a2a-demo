"""
Demo mínima de comunicación Agente a Agente (A2A).

Flujo: Agente A (Investigador, Claude) analiza un tema → guarda en DB →
       Agente B (Editor, GPT-4o) lee el output y resume/critica.
"""

import os
from dotenv import load_dotenv

from anthropic import Anthropic
from openai import OpenAI

from database import init_db, insert_log
from models import ReportFromResearcher


load_dotenv()

# Constantes de agentes
AGENT_A_NAME = "Investigador"
AGENT_B_NAME = "Editor"
DEFAULT_TOPIC = "ventajas y riesgos de la inteligencia artificial en la educación"


def run_agent_a_researcher(topic: str) -> str:
    """
    Agente A (Investigador): usa Claude 3.5 Sonnet para analizar el tema
    y devuelve un reporte corto. El mensaje se guarda en agent_logs.
    """
    client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise ValueError("Falta ANTHROPIC_API_KEY en el entorno (.env)")

    prompt = f"""Eres un investigador. Escribe un reporte corto (2-4 párrafos) sobre: {topic}.
Incluye al final una línea que diga "RESUMEN_UNA_LÍNEA:" seguida de un resumen en una sola frase."""

    response = client.messages.create(
        model="claude-sonnet-4-5",
        max_tokens=1024,
        messages=[{"role": "user", "content": prompt}],
    )
    report_text = response.content[0].text

    # Validar con Pydantic antes de pasar al siguiente agente / DB
    report_data = ReportFromResearcher(
        topic=topic,
        report_content=report_text,
        summary_one_line=report_text.split("RESUMEN_UNA_LÍNEA:")[-1].strip() if "RESUMEN_UNA_LÍNEA:" in report_text else "",
    )
    message_to_store = report_data.report_content
    insert_log(agent_name=AGENT_A_NAME, message=message_to_store)
    return report_data


def run_agent_b_editor(report_from_a: str | ReportFromResearcher) -> str:
    """
    Agente B (Editor): usa GPT-4o para resumir y criticar el reporte del Agente A.
    La respuesta se guarda en agent_logs.
    """
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("Falta OPENAI_API_KEY en el entorno (.env)")

    content = report_from_a.report_content if isinstance(report_from_a, ReportFromResearcher) else report_from_a
    prompt = f"""Eres un editor. A continuación tienes un reporte de un investigador.
Tu tarea:
1. Resumir el reporte en 2-3 frases.
2. Dar una crítica constructiva (qué está bien, qué mejorar).

Reporte del investigador:
---
{content}
---
Responde con un resumen y luego tu crítica."""

    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024,
    )
    critique_text = response.choices[0].message.content

    # Persistir en PostgreSQL
    insert_log(agent_name=AGENT_B_NAME, message=critique_text)
    return critique_text


def main():
    import sys
    topic = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TOPIC

    print("Inicializando base de datos...")
    init_db()

    print(f"\n--- Agente A (Investigador) — Tema: {topic} ---\n")
    report_a = run_agent_a_researcher(topic)
    print(report_a.report_content)
    print("\n[Guardado en agent_logs]\n")

    # Agente B recibe el reporte validado (Pydantic); también podría leer desde DB
    print("--- Agente B (Editor) — Resumen y crítica ---\n")
    critique_b = run_agent_b_editor(report_a)
    print(critique_b)
    print("\n[Guardado en agent_logs]\n")

    print("Demo A2A finalizada. Revisa la tabla agent_logs en PostgreSQL.")


if __name__ == "__main__":
    main()
