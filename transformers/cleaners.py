"""
Limpieza de datos crudos provenientes de los conectores.
Garantiza tipos de dato correctos y valida contra schemas antes de que
los datos pasen a la capa de normalización y análisis.
"""
import pandas as pd
from config.schemas import SCHEMA_MAESTRO, validar_schema

# Nombres canónicos de las columnas numéricas del reporte de proyectos,
# tal como quedan tras el preprocesado de xlsx_connector
COL_CANTIDAD  = 'Cantidad'
COL_PRECIO_SW = 'Precio SW'

SCHEMA_PROYECTOS_REAL = {
    COL_CANTIDAD:  'float64',
    COL_PRECIO_SW: 'float64',
    'Codigo':      'string',
}


def limpiar_maestro(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia el DataFrame del maestro de artículos para dejarlo apto
    para cruzar con el reporte de proyectos.

    - Strip de columnas: el ERP a veces exporta espacios trailing
      en los encabezados, lo que rompe búsquedas por nombre.
    - USD a numérico con coerce: la columna puede traer valores no
      numéricos (guiones, texto) que deben convertirse a 0 para no
      contaminar los cálculos de costo.
    - Validación contra schema: falla temprano si el archivo subido
      no tiene la estructura esperada del maestro.
    """
    df = df.copy()
    df.columns = df.columns.str.strip()
    
    if 'USD' in df.columns:
        df['USD'] = pd.to_numeric(df['USD'], errors='coerce').fillna(0)
    
    validar_schema(df, SCHEMA_MAESTRO, 'Maestro de artículos')
    return df


def limpiar_proyectos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpia el DataFrame de consumo por proyecto.

    Las columnas numéricas se detectan por substring ('Precio', 'Cantidad',
    'Desperdicio', 'Stock', 'Comprar') en vez de nombres exactos porque
    el reporte puede traer variantes con prefijos o sufijos según la versión
    del sistema de proyectos.  Se usa coerce + fillna(0) para que celdas
    vacías o con texto no rompan las operaciones aritméticas posteriores.
    """
    df = df.copy()
    df.columns = df.columns.str.strip()
    
    for col in df.columns:
        if 'Precio' in str(col) or 'Cantidad' in str(col) or 'Desperdicio' in str(col) or 'Stock' in str(col) or 'Comprar' in str(col):
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
            
    validar_schema(df, SCHEMA_PROYECTOS_REAL, 'Archivo de proyectos')
    return df
