from dash import html, dcc
import dash_bootstrap_components as dbc
from ..components.category_filter import crear_filtro_categoria

def layout_statistics(categorias: list):
    return html.Div([
        html.H3("Análisis Estadístico"),
        html.Hr(),
        crear_filtro_categoria(categorias, 'dropdown-statistics'),
        html.Div(id='statistics-content', className='mt-4')
    ])
