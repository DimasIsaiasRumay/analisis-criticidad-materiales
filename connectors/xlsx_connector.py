"""
Conectores de lectura para archivos Excel (.xlsx): maestro de artículos y
reportes de consumo por proyecto.  Capa de ingesta del pipeline — entrega
DataFrames crudos que luego pasan a transformers para limpieza y normalización.
"""
import pandas as pd
from typing import Dict
import io

def preprocesar_reporte_nuevo(ruta_archivo: str) -> pd.DataFrame:
    """
    Adapta la estructura del reporte de materiales exportado por el sistema
    de proyectos al formato tabular que espera el pipeline.

    El reporte trae una fila de metadatos y una columna índice vacía al inicio
    que no son datos — se eliminan.  Los encabezados reales están en la
    segunda fila (iloc[0] tras el recorte).  El Código del material está
    embebido en los primeros 7 caracteres de la columna de ítems (formato
    "MP_0797 Descripción..."), así que se extrae a una columna propia para
    poder cruzar contra el maestro.
    """
    df = pd.read_excel(ruta_archivo, header=None)
    # La primera fila y columna del archivo son metadatos del reporte, no datos útiles
    df = df.iloc[1:, 1:].reset_index(drop=True)
    # La fila 0 resultante contiene los verdaderos encabezados
    df.columns = df.iloc[0]
    df = df[1:].reset_index(drop=True)
    # Los encabezados del reporte suelen traer saltos de línea internos por el formato de celda
    df.columns = [str(col).replace('\n', ' ').strip() for col in df.columns]

    # El código del material ocupa los primeros 7 caracteres del ítem (ej. "MP_0797");
    # el resto (posición 12+) es la descripción pura, sin el separador " - "
    col_item = df.columns[2]
    if 'Codigo' not in df.columns:
        df.insert(df.columns.get_loc(col_item) + 1, 'Codigo', df[col_item].astype(str).str[:7])
    df[col_item] = df[col_item].astype(str).str[12:]

    return df


def cargar_maestro(ruta: str) -> pd.DataFrame:
    """
    Lee el catálogo maestro de artículos tal cual viene del ERP.
    Devuelve el DataFrame crudo — la limpieza y validación de schema
    se hace en transformers.cleaners para mantener separadas las capas.
    """
    df_art = pd.read_excel(ruta)
    return df_art


def cargar_proyectos(ruta: str = None, contenido_bytes: bytes = None) -> Dict[str, pd.DataFrame]:
    """
    Lee el reporte de consumo de materiales por proyecto.

    Soporta dos orígenes porque el dashboard permite carga interactiva:
    - contenido_bytes: viene del componente Upload de Dash (archivo en memoria).
    - ruta: carga directa desde disco para pruebas o ejecución batch.

    En ambos casos se aplica preprocesar_reporte_nuevo porque el formato
    del archivo es siempre el mismo reporte del sistema de proyectos.
    """
    proyectos = {}

    if contenido_bytes:
        # Upload de Dash: el archivo llega como bytes en memoria —
        # se envuelve en BytesIO porque pd.read_excel espera un file-like object
        df_hoja = preprocesar_reporte_nuevo(io.BytesIO(contenido_bytes))
        proyectos['Materiales y Suministros'] = df_hoja
    elif ruta:
        df_hoja = preprocesar_reporte_nuevo(ruta)
        proyectos['Materiales y Suministros'] = df_hoja
    else:
        raise ValueError("Debe proporcionar ruta o contenido_bytes")

    return proyectos
