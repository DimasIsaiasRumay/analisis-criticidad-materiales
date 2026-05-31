"""Capa de transformación: limpieza de tipos y normalización de códigos."""
from .cleaners import limpiar_maestro, limpiar_proyectos
from .normalizers import normalizar_codigos, extraer_codigo_nombre

__all__ = [
    "limpiar_maestro",
    "limpiar_proyectos",
    "normalizar_codigos",
    "extraer_codigo_nombre",
]
