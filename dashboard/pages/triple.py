from dash import html, dcc
import dash_bootstrap_components as dbc
from ..components.category_filter import crear_filtro_categoria

def layout_triple(categorias: list):
    return html.Div([
        html.H3("Análisis Triple (Cant x Frec x Costo)"),
        html.Hr(),
        crear_filtro_categoria(categorias, 'dropdown-triple'),
        html.Div(id='triple-content', className='mt-4')
    ])
