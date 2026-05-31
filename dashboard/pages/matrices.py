from dash import html, dcc
import dash_bootstrap_components as dbc
from ..components.category_filter import crear_filtro_categoria

def layout_matrices(categorias: list):
    return html.Div([
        html.H3("Análisis Doble"),
        html.Hr(),
        crear_filtro_categoria(categorias, 'dropdown-matrices'),
        
        dbc.Tabs([
            dbc.Tab(label='Frecuencia vs Costo', tab_id='tab-frec-costo'),
            dbc.Tab(label='Frecuencia vs Cantidad', tab_id='tab-frec-cant'),
            dbc.Tab(label='Cantidad vs Costo', tab_id='tab-cant-costo'),
        ], id='tabs-matrices', active_tab='tab-frec-costo'),
        
        html.Div(id='matrices-content', className='mt-4')
    ])
