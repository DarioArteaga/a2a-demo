"""
Interfaz web para ver la interacción A2A (Agente a Agente).

Ejecutar: uv run streamlit run app.py
"""

import streamlit as st

from database import init_db, get_recent_logs
from main import (
    AGENT_A_NAME,
    AGENT_B_NAME,
    DEFAULT_TOPIC,
    run_agent_a_researcher,
    run_agent_b_editor,
)

st.set_page_config(
    page_title="A2A Demo",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Título y descripción
st.title("Demo A2A — Agente a Agente")
st.caption(
    "El **Investigador** (Claude) analiza un tema y escribe un reporte. "
    "El **Editor** (GPT-4o) lo resume y critica. Cada respuesta se guarda en PostgreSQL."
)

# Sidebar: tema y ejecutar
with st.sidebar:
    st.header("Configuración")
    topic = st.text_input(
        "Tema para el Investigador",
        value=DEFAULT_TOPIC,
        help="Sobre qué debe escribir el Agente A el reporte.",
    )
    run_clicked = st.button("Ejecutar flujo A2A", type="primary", use_container_width=True)
    st.divider()
    st.caption("Los resultados aparecen abajo. El historial de logs está al final de la página.")

# Inicializar DB una sola vez
if "db_init" not in st.session_state:
    try:
        init_db()
        st.session_state.db_init = True
    except Exception as e:
        st.error(f"No se pudo conectar a la base de datos: {e}")
        st.stop()

# Ejecutar flujo al pulsar el botón
if run_clicked and topic.strip():
    col_a, col_b = st.columns(2)

    with col_a:
        st.subheader(f"{AGENT_A_NAME} (Claude)")
        with st.spinner("Generando reporte..."):
            try:
                report_a = run_agent_a_researcher(topic.strip())
                st.success("Reporte guardado en agent_logs")
                with st.expander("Ver reporte completo", expanded=True):
                    st.markdown(report_a.report_content)
            except Exception as e:
                st.error(str(e))
                report_a = None

    with col_b:
        st.subheader(f"{AGENT_B_NAME} (GPT-4o)")
        if report_a is not None:
            with st.spinner("Resumiendo y criticando..."):
                try:
                    critique_b = run_agent_b_editor(report_a)
                    st.success("Crítica guardada en agent_logs")
                    with st.expander("Ver resumen y crítica", expanded=True):
                        st.markdown(critique_b)
                    st.balloons()
                    st.rerun()
                except Exception as e:
                    st.error(str(e))
        else:
            st.info("Ejecuta primero el Agente A para ver la crítica aquí.")

# Historial de logs
st.divider()
st.subheader("Historial (agent_logs)")
try:
    logs = get_recent_logs(limit=30)
    if not logs:
        st.info("Aún no hay registros. Ejecuta el flujo A2A desde la barra lateral.")
    else:
        for log in logs:
            label = "Investigador" if log.agent_name == AGENT_A_NAME else "Editor"
            with st.expander(f"{label} — {log.timestamp.strftime('%Y-%m-%d %H:%M')} (id: {log.id})"):
                st.markdown(log.message)
except Exception as e:
    st.error(f"Error al cargar historial: {e}")
