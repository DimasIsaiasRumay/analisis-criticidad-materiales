"""Capa de ingesta: lectura de archivos Excel del maestro y reportes de proyecto."""
from .xlsx_connector import cargar_maestro, cargar_proyectos, preprocesar_reporte_nuevo

__all__ = [
    "cargar_maestro",
    "cargar_proyectos",
    "preprocesar_reporte_nuevo",
]
