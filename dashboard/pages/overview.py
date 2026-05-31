from dash import html, dcc
import dash_bootstrap_components as dbc
from ..components.category_filter import crear_filtro_categoria

def layout_overview(categorias: list):
    return html.Div([
        html.H3("Vista General del Inventario"),
        html.Hr(),
        crear_filtro_categoria(categorias, 'dropdown-overview'),
        # KPI cards
        dbc.Row(id='overview-kpis', className='mb-4'),
        # Gráficos de resumen
        dbc.Row([
            dbc.Col(dcc.Graph(id='overview-grafico-categorias'), width=6),
            dbc.Col(dcc.Graph(id='overview-grafico-triple'), width=6),
        ], className='mb-4'),
        # Tabla resumen top materiales
        html.H5("Top 10 Materiales por Score de Criticidad"),
        html.Div(id='overview-tabla-top')
    ])
