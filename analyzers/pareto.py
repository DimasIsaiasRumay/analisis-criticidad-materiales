"""
Agregación de datos de consumo por material para cada métrica del análisis
Pareto: cantidad total, frecuencia de uso y costo total.  Produce los
DataFrames ordenados que alimentan la clasificación ABC.
"""
import pandas as pd

def procesar_metrica(df_data: pd.DataFrame, df_articulos: pd.DataFrame, 
                     metrica_tipo: str) -> pd.DataFrame:
    """
    Agrega el consumo de proyectos por código de material según la métrica
    solicitada y enriquece con datos del maestro.

    Se agrupa solo por 'Codigo' (sin incluir nombre ni proyecto) para evitar
    duplicados causados por variantes de nombre o por el mismo material
    apareciendo en múltiples líneas de un proyecto.

    Nombre, Categoría y Precio siempre se obtienen del MAESTRO de artículos
    (no del reporte de proyectos) para garantizar consistencia — el reporte
    puede traer descripciones abreviadas o con errores de transcripción.
    """
    METRICAS_VALIDAS = ('cantidad', 'frecuencia', 'costo')
    if metrica_tipo not in METRICAS_VALIDAS:
        raise ValueError(f"metrica_tipo='{metrica_tipo}' no válido. Opciones: {METRICAS_VALIDAS}")

    # CODIGO ya fue normalizado a uppercase en el paso de normalización
    maestro_lookup = df_articulos.set_index('CODIGO')

    if metrica_tipo == 'costo':
        cols_precio = [c for c in df_data.columns if 'Precio SW' in str(c)]
        cols_cant   = [c for c in df_data.columns if 'Cantidad' in str(c)]
        df_tmp = df_data.copy()
        df_tmp['_costo_linea'] = df_tmp[cols_precio[0]] * df_tmp[cols_cant[0]]
        df_res = (
            df_tmp.groupby('Codigo')['_costo_linea']
            .sum()
            .reset_index(name='Costo_Total')
        )
    elif metrica_tipo == 'cantidad':
        cols_cant = [c for c in df_data.columns if 'Cantidad' in str(c)]
        df_res = (
            df_data.groupby('Codigo')[cols_cant[0]]
            .sum()
            .reset_index(name='Cantidad_Total')
        )
    else:  # frecuencia
        # Cada fila del reporte = una aparición del material en un proyecto;
        # contar filas da la frecuencia de uso real
        df_res = (
            df_data.groupby('Codigo')
            .size()
            .reset_index(name='Frecuencia_Uso')
        )

    # ── Enriquecimiento desde el MAESTRO ─────────────────────────────────
    df_res['Nombre']        = df_res['Codigo'].map(maestro_lookup['NOMBRE'])
    df_res['Categoria']     = df_res['Codigo'].map(maestro_lookup['TIPO'])
    df_res['Precio_USD_SW'] = df_res['Codigo'].map(maestro_lookup['USD'])

    col_dest = {
        'cantidad':  'Cantidad_Total',
        'frecuencia':'Frecuencia_Uso',
        'costo':     'Costo_Total'
    }[metrica_tipo]

    # Orden descendente para que el cálculo de % acumulado en clasificar_abc
    # refleje correctamente la curva de Pareto
    return df_res.sort_values(by=col_dest, ascending=False).reset_index(drop=True)
