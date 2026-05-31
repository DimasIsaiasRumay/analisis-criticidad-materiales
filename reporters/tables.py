"""Generación de tablas interactivas para el dashboard.

Cada función retorna un dash_table.DataTable configurado con:
- Filtrado y ordenamiento nativo
- Formato condicional por colores según niveles ABC o criticidad
- Redondeo a 2 decimales en todas las columnas numéricas

Las tablas son el output principal del sistema — si un material
aparece en rojo en la columna ABC o Criticidad, es una señal directa
para tomar acción (stockear, negociar, o investigar).
"""

import pandas as pd
from dash import dash_table


def _redondear_df(df: pd.DataFrame) -> pd.DataFrame:
    """Redondea todas las columnas numéricas a 2 decimales.
    
    Se aplica antes de convertir a dict para la tabla, porque
    Dash DataTable muestra los valores tal cual vienen del dict
    y no tiene un mecanismo nativo de formateo universal.
    """
    df = df.copy()
    cols_num = df.select_dtypes(include='number').columns
    df[cols_num] = df[cols_num].round(2)
    return df


def _crear_tabla_base(df: pd.DataFrame, id_tabla: str) -> dash_table.DataTable:
    """Configuración base compartida por todas las tablas del dashboard."""
    df = _redondear_df(df)
    return dash_table.DataTable(
        id=id_tabla,
        columns=[{"name": i, "id": i} for i in df.columns],
        data=df.to_dict('records'),
        sort_action="native",
        filter_action="native",
        page_action="native",
        page_size=15,
        style_table={'overflowX': 'auto'},
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
        style_cell={
            'textAlign': 'left',
            'padding': '5px',
            'fontFamily': 'sans-serif',
            'minWidth': '80px',
        }
    )


def tabla_pareto(df: pd.DataFrame, col_val: str, id_tabla: str) -> dash_table.DataTable:
    """Tabla Pareto con formato condicional en la columna ABC.
    
    Los colores verde/amarillo/rojo permiten identificar de un vistazo
    en qué segmento cae cada material sin leer el valor de la celda.
    """
    tabla = _crear_tabla_base(df, id_tabla)

    tabla.style_data_conditional = [
        {
            'if': {'filter_query': '{ABC} = "A"', 'column_id': 'ABC'},
            'backgroundColor': '#e5f5e0', 'color': 'black'
        },
        {
            'if': {'filter_query': '{ABC} = "B"', 'column_id': 'ABC'},
            'backgroundColor': '#fff7bc', 'color': 'black'
        },
        {
            'if': {'filter_query': '{ABC} = "C"', 'column_id': 'ABC'},
            'backgroundColor': '#fee0d2', 'color': 'black'
        }
    ]
    return tabla


def tabla_matriz_comparativa(df: pd.DataFrame, id_tabla: str, estilos_criticidad: dict) -> dash_table.DataTable:
    """Tabla de Matriz Comparativa (ABC doble) con colores por nivel de criticidad."""
    tabla = _crear_tabla_base(df, id_tabla)

    condicionales = []
    for nivel, estilo in estilos_criticidad.items():
        condicionales.append({
            'if': {'filter_query': f'{{Criticidad}} = "{nivel}"', 'column_id': 'Criticidad'},
            'backgroundColor': estilo['bg'],
            'color': estilo['color'],
            'fontWeight': 'bold' if estilo.get('bold') else 'normal'
        })
    tabla.style_data_conditional = condicionales
    return tabla


def tabla_triple(df: pd.DataFrame, id_tabla: str, estilos_criticidad: dict) -> dash_table.DataTable:
    """Tabla Triple ABC con colores por nivel de criticidad."""
    tabla = _crear_tabla_base(df, id_tabla)

    condicionales = []
    for nivel, estilo in estilos_criticidad.items():
        condicionales.append({
            'if': {'filter_query': f'{{Analisis_Triple}} = "{nivel}"', 'column_id': 'Analisis_Triple'},
            'backgroundColor': estilo['bg'],
            'color': estilo['color'],
            'fontWeight': 'bold' if estilo.get('bold') else 'normal'
        })
    tabla.style_data_conditional = condicionales
    return tabla


def tabla_estadisticas(df: pd.DataFrame, id_tabla: str) -> dash_table.DataTable:
    """Tabla de Análisis Estadístico con alertas visuales para dispersión de precios.
    
    Los precios con más de 20% de desvío se marcan en rojo porque representan
    una discrepancia significativa entre lo que dice el maestro y lo que
    realmente se está pagando — posible error de carga o oportunidad de negociación.
    """
    tabla = _crear_tabla_base(df, id_tabla)

    tabla.style_data_conditional = [
        {
            'if': {'filter_query': '{Desviacion_Precio_%} > 20', 'column_id': 'Desviacion_Precio_%'},
            'color': 'red', 'fontWeight': 'bold'
        },
        {
            'if': {'filter_query': '{Desviacion_Precio_%} < -20', 'column_id': 'Desviacion_Precio_%'},
            'color': 'red', 'fontWeight': 'bold'
        }
    ]
    return tabla


def tabla_materiales_proyecto(df: pd.DataFrame, id_tabla: str) -> dash_table.DataTable:
    """Tabla de materiales por proyecto."""
    return _crear_tabla_base(df, id_tabla)
