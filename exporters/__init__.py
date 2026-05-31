"""Capa de exportación: generación de archivos Excel con los resultados del análisis."""
from .excel_exporter import exportar_pareto, exportar_matrices, exportar_triple

__all__ = [
    "exportar_pareto",
    "exportar_matrices",
    "exportar_triple",
]
