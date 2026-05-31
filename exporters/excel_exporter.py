"""Exportación de resultados a archivos Excel.

Genera archivos .xlsx con formato legible para compartir los análisis
con stakeholders que no usan el dashboard (ej: gerencia, compras).
Incluye funciones que escriben a disco y funciones que retornan bytes
para descarga directa desde el dashboard.
"""

import io
import re
import pandas as pd


def _sanitizar_nombre_archivo(nombre: str) -> str:
    """Remueve caracteres inválidos para nombres de archivo en Windows."""
    return re.sub(r'[/\\:*?"<>|]', '_', nombre)


def _redondear_df(df: pd.DataFrame) -> pd.DataFrame:
    """Redondea todas las columnas numéricas a 2 decimales antes de exportar,
    para consistencia con lo que se ve en el dashboard."""
    df = df.copy()
    cols_num = df.select_dtypes(include='number').columns
    df[cols_num] = df[cols_num].round(2)
    return df


def exportar_pareto(df_cant: pd.DataFrame, df_frec: pd.DataFrame,
                    df_costo: pd.DataFrame, categoria: str, ruta_salida: str) -> str:
    """Exporta las 3 clasificaciones Pareto en un solo archivo con 3 hojas."""
    nombre_limpio = _sanitizar_nombre_archivo(categoria)
    nombre = f'{ruta_salida}/Pareto_{nombre_limpio}.xlsx'
    with pd.ExcelWriter(nombre) as w:
        _redondear_df(df_cant).to_excel(w, sheet_name='Cantidad', index=False)
        _redondear_df(df_frec).to_excel(w, sheet_name='Frecuencia', index=False)
        _redondear_df(df_costo).to_excel(w, sheet_name='Costo', index=False)
    return nombre


def exportar_pareto_bytes(df_cant: pd.DataFrame, df_frec: pd.DataFrame,
                          df_costo: pd.DataFrame) -> io.BytesIO:
    """Genera un Excel Pareto en memoria para descarga directa desde Dash.
    
    Retorna un BytesIO en vez de escribir a disco, porque dcc.send_bytes
    necesita los bytes crudos para enviar al navegador del usuario.
    """
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as w:
        _redondear_df(df_cant).to_excel(w, sheet_name='Cantidad', index=False)
        _redondear_df(df_frec).to_excel(w, sheet_name='Frecuencia', index=False)
        _redondear_df(df_costo).to_excel(w, sheet_name='Costo', index=False)
    buffer.seek(0)
    return buffer


def exportar_matrices(df_frec_vs_costo: pd.DataFrame, df_frec_vs_cant: pd.DataFrame,
                      df_cant_vs_costo: pd.DataFrame, categoria: str, ruta_salida: str) -> str:
    """Exporta las 3 Matrices Comparativas (ABC doble) a Excel."""
    nombre_limpio = _sanitizar_nombre_archivo(categoria)
    nombre = f'{ruta_salida}/Matrices_ABC_{nombre_limpio}.xlsx'
    with pd.ExcelWriter(nombre) as w:
        _redondear_df(df_frec_vs_costo).to_excel(w, sheet_name='Frec vs Costo', index=False)
        _redondear_df(df_frec_vs_cant).to_excel(w, sheet_name='Frec vs Cantidad', index=False)
        _redondear_df(df_cant_vs_costo).to_excel(w, sheet_name='Cant vs Costo', index=False)
    return nombre


def exportar_triple(df_triple: pd.DataFrame, categoria: str, ruta_salida: str) -> str:
    """Exporta Análisis Triple a Excel."""
    nombre_limpio = _sanitizar_nombre_archivo(categoria)
    nombre = f'{ruta_salida}/Triple_ABC_{nombre_limpio}.xlsx'
    _redondear_df(df_triple).to_excel(nombre, index=False)
    return nombre
