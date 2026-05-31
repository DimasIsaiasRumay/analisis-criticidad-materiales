from dash import dcc, html
import dash_bootstrap_components as dbc

def crear_filtro_categoria(categorias: list, id_dropdown: str) -> html.Div:
    """Filtro de categorías reutilizable."""
    options = [{'label': 'Todas', 'value': 'Todas'}] + [{'label': c, 'value': c} for c in categorias]
    
    return html.Div([
        html.Label("Filtrar por Categoría:", style={'fontWeight': 'bold'}),
        dcc.Dropdown(
            id=id_dropdown,
            options=options,
            value='Todas',
            clearable=False,
            style={'width': '300px', 'marginBottom': '20px'}
        )
    ])
