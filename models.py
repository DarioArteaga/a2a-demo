"""
Modelos Pydantic para los datos que pasan entre agentes en el flujo A2A.
"""

from pydantic import BaseModel, Field


class ReportFromResearcher(BaseModel):
    """Reporte generado por el Agente A (Investigador), validado para el Agente B."""
    topic: str = Field(..., min_length=1, description="Tema analizado")
    report_content: str = Field(..., min_length=1, description="Contenido del reporte")
    summary_one_line: str = Field("", description="Resumen en una línea (opcional)")


class CritiqueFromEditor(BaseModel):
    """Salida del Agente B (Editor): resumen y crítica del reporte."""
    summary: str = Field(..., min_length=1, description="Resumen del reporte")
    critique: str = Field(..., min_length=1, description="Crítica y sugerencias")
    score_comment: str = Field("", description="Comentario sobre calidad (opcional)")
