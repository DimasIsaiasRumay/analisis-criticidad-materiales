"""Configuración: schemas de validación y parámetros del sistema."""
from .schemas import SCHEMA_MAESTRO, SCHEMA_PROYECTOS, SCHEMA_STOCK_ERP, SCHEMA_MOVIMIENTOS_ERP
from .schemas import SchemaValidationError, validar_schema

__all__ = [
    "SCHEMA_MAESTRO",
    "SCHEMA_PROYECTOS",
    "SCHEMA_STOCK_ERP",
    "SCHEMA_MOVIMIENTOS_ERP",
    "SchemaValidationError",
    "validar_schema",
]
