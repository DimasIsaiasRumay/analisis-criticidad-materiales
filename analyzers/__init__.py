"""Capa de análisis: clasificación ABC, métricas Pareto y KPIs de criticidad."""
from .pareto import procesar_metrica
from .abc_classifier import clasificar_abc, clasificar_abc_doble, clasificar_abc_triple
from .kpi_calculator import calcular_analisis_estadistico

__all__ = [
    "procesar_metrica",
    "clasificar_abc",
    "clasificar_abc_doble",
    "clasificar_abc_triple",
    "calcular_analisis_estadistico",
]
