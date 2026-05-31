"""Contratos de datos: definen qué columnas y tipos espera cada etapa.
Basados en nombres de columnas (no índices) por legibilidad."""

import pandas as pd

SCHEMA_MAESTRO = {
    "CODIGO": "string",
    "TIPO": "string",
    "USD": "float64",
}

SCHEMA_PROYECTOS = {
    "Codigo": "string",
    "Cantidad": "float64",
    "Precio SW": "float64",
}

SCHEMA_STOCK_ERP = {
    "product_name": "string",
    "location_name": "string",
    "quantity": "float64",
    "reserved_quantity": "float64",
}

SCHEMA_MOVIMIENTOS_ERP = {
    "date": "datetime64",
    "reference": "string",
    "product_name": "string",
    "product_uom_qty": "float64",
}


class SchemaValidationError(Exception):
    pass


def validar_schema(df: pd.DataFrame, schema: dict, nombre: str) -> None:
    """Valida que el DataFrame tenga las columnas esperadas.
    
    Verifica:
      1. Presencia de todas las columnas del schema
      2. Tipos de datos (se usa astype para forzar el tipo donde sea necesario en los limpiadores,
         aquí solo verificamos la existencia de la columna para simplicidad en la validación inicial,
         pero se puede extender a verificar dtypes)
    
    Lanza SchemaValidationError si no cumple, con mensaje detallado
    indicando qué columnas faltan.
    """
    faltantes = [col for col in schema.keys() if col not in df.columns]
    
    if faltantes:
        raise SchemaValidationError(
            f"Faltan columnas en '{nombre}': {faltantes}\n"
            f"Columnas disponibles: {df.columns.tolist()}"
        )
