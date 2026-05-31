from dash import dcc, html
import dash_bootstrap_components as dbc

def crear_componente_upload() -> html.Div:
    """Componente drag & drop para cargar archivos XLSX."""
    return html.Div([
        dcc.Upload(
            id='upload-data',
            children=html.Div([
                'Arrastra y suelta el archivo o ',
                html.A('selecciona un archivo (Reporte de Proyectos)')
            ]),
            style={
                'width': '100%',
                'height': '60px',
                'lineHeight': '60px',
                'borderWidth': '1px',
                'borderStyle': 'dashed',
                'borderRadius': '5px',
                'textAlign': 'center',
                'margin': '10px 0',
                'backgroundColor': '#f8f9fa'
            },
            multiple=False
        ),
        html.Div(id='upload-output', style={'color': 'green', 'fontWeight': 'bold'})
    ])
