from dash import html, dcc
import dash_bootstrap_components as dbc
from ..components.category_filter import crear_filtro_categoria

def layout_pareto(categorias: list):
    return html.Div([
        html.H3("Análisis de Pareto"),
        html.Hr(),
        crear_filtro_categoria(categorias, 'dropdown-pareto'),
        
        dbc.Tabs([
            dbc.Tab(label='Cantidad', tab_id='tab-cantidad'),
            dbc.Tab(label='Frecuencia', tab_id='tab-frecuencia'),
            dbc.Tab(label='Costo', tab_id='tab-costo'),
        ], id='tabs-pareto', active_tab='tab-cantidad'),
        
        html.Div(id='pareto-content', className='mt-4')
    ])
