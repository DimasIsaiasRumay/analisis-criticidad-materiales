import dash
from dash import html, dcc
import dash_bootstrap_components as dbc

from .components.upload import crear_componente_upload

def create_layout() -> html.Div:
    """Genera el layout general del dashboard."""
    sidebar = html.Div(
        [
            html.H2("Análisis ERP", className="display-6"),
            html.Hr(),
            html.P(
                "Módulos de Análisis", className="lead"
            ),
            dbc.Nav(
                [
                    dbc.NavLink("Resumen", href="/", active="exact"),
                    dbc.NavLink("Pareto", href="/pareto", active="exact"),
                    dbc.NavLink("Análisis Doble", href="/matrices", active="exact"),
                    dbc.NavLink("Análisis Triple", href="/triple", active="exact"),
                    dbc.NavLink("Estadísticas", href="/statistics", active="exact"),
                    dbc.NavLink("Proyectos", href="/projects", active="exact"),
                ],
                vertical=True,
                pills=True,
            ),
            html.Hr(),
            html.H5("Carga de Datos"),
            crear_componente_upload(),
        ],
        className="sidebar",
        style={
            "position": "fixed",
            "top": 0,
            "left": 0,
            "bottom": 0,
            "width": "18rem",
            "padding": "2rem 1rem",
            "overflowY": "auto"
        },
    )

    content = html.Div(
        id="page-content",
        style={
            "marginLeft": "19rem",
            "padding": "2rem 1rem",
            "width": "calc(100% - 19rem)"
        }
    )

    return html.Div([
        dcc.Location(id="url"),
        # Componente Store para almacenar en el cliente el estado/datos si hace falta
        # Por simplicidad en V1 procesaremos en backend global o usaremos memoize
        sidebar,
        content
    ])
