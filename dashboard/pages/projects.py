from dash import html, dcc
import dash_bootstrap_components as dbc

def layout_projects(proyectos: list):
    options = [{'label': 'Todos', 'value': 'Todos'}] + [{'label': p, 'value': p} for p in proyectos]
    
    return html.Div([
        html.H3("Revisión de Materiales por Proyecto"),
        html.Hr(),
        html.Div([
            html.Label("Filtrar por Proyecto:", style={'fontWeight': 'bold'}),
            dcc.Dropdown(
                id='dropdown-projects',
                options=options,
                value='Todos',
                clearable=False,
                style={'width': '400px', 'marginBottom': '20px'}
            )
        ]),
        html.Div(id='projects-content', className='mt-4')
    ])
