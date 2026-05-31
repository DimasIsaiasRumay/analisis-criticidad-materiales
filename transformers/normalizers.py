"""
Normalización de códigos de material para garantizar que los cruces
entre el maestro (CODIGO uppercase) y el reporte de proyectos (Codigo,
posible mixed-case) funcionen correctamente.  Se ejecuta DESPUÉS de la
limpieza para operar sobre datos ya validados.
"""
import pandas as pd
import re

def normalizar_codigos(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """
    Lleva los códigos de material a uppercase sin espacios.

    Es necesario porque el maestro almacena los códigos en formato
    'MP_XXXX' (uppercase), pero el reporte de proyectos puede traer
    variantes en minúscula o con espacios trailing, lo que impediría
    el merge por código.
    """
    df = df.copy()
    if col in df.columns:
        df[col] = df[col].astype(str).str.strip().str.upper()
    return df


def extraer_codigo_nombre(df: pd.DataFrame, col_item: str) -> pd.DataFrame:
    """
    Separa código y nombre del material cuando vienen concatenados
    en una sola columna (ej. "MP_0797 - Descripción del material").

    Se usa regex en vez de slicing fijo porque la longitud del código
    puede variar entre reportes de diferentes versiones del sistema.
    Solo actúa si la columna 'Codigo' no existe todavía — el flujo
    principal ya la genera en xlsx_connector, pero esta función sirve
    como fallback para formatos alternativos.
    """
    df = df.copy()
    
    if 'Codigo' not in df.columns and col_item in df.columns:
        # Captura todo hasta el primer espacio como código
        df['Codigo'] = df[col_item].astype(str).str.extract(r'^(\S+)', expand=False)
        
        # El resto es el nombre del material, sin el separador "- " inicial
        nombres = df[col_item].astype(str).str.replace(r'^\S+\s*[-_]?\s*', '', regex=True)
        df[col_item] = nombres

    return df
