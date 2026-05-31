"""Capa de presentación: gráficos Plotly y tablas Dash para el dashboard."""
from .charts import (
    grafico_pareto,
    heatmap_abc_doble,
    grafico_torta_criticidad,
    grafico_score_criticidad,
    grafico_dispersion_precios,
)
from .tables import (
    tabla_pareto,
    tabla_matriz_comparativa,
    tabla_triple,
    tabla_estadisticas,
    tabla_materiales_proyecto,
)

__all__ = [
    "grafico_pareto",
    "heatmap_abc_doble",
    "grafico_torta_criticidad",
    "grafico_score_criticidad",
    "grafico_dispersion_precios",
    "tabla_pareto",
    "tabla_matriz_comparativa",
    "tabla_triple",
    "tabla_estadisticas",
    "tabla_materiales_proyecto",
]
