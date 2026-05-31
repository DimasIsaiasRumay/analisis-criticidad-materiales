"""Callbacks del dashboard Dash.

Conectan los componentes de UI (dropdowns, tabs, upload) con la lógica
de análisis. Cada callback recibe el filtro de categoría activo, recalcula
el análisis ABC sobre los datos filtrados (porque los percentiles Pareto
cambian al restringir la población) y retorna gráficos + tablas actualizados.
"""

import base64
import io
import dash
from dash import Input, Output, State, dcc, html
import dash_bootstrap_components as dbc
import pandas as pd
from .app import app
from .pages import overview, pareto, matrices, triple, statistics, projects
from reporters import tables, charts
from pipeline.runner import ejecutar_pipeline
from analyzers.abc_classifier import clasificar_abc, clasificar_abc_doble, clasificar_abc_triple
from analyzers.kpi_calculator import calcular_analisis_estadistico
from exporters.excel_exporter import exportar_pareto_bytes


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

# Nota sobre la fórmula: se documenta aquí como constante para que sea
# reutilizable tanto en tooltips del dashboard como en la documentación.
FORMULA_SCORE = (
    "**Fórmula:** Score = (Costo_normalizado × 50%) + "
    "(Frecuencia_normalizada × 30%) + (Cantidad_normalizada × 20%)"
)

FORMULA_SCORE_DETALLE = (
    "El Score de Criticidad combina 3 métricas normalizadas (min-max, escala 0-100). "
    "El costo pesa más (50%) porque es lo que más impacta en el presupuesto. "
    "La frecuencia (30%) indica dependencia operativa. "
    "La cantidad (20%) indica volumen pero no necesariamente impacto financiero."
)


def _filtrar_y_clasificar(datos, config, categoria):
    """Filtra por categoría y recalcula ABC sobre la población filtrada.
    
    Es necesario recalcular ABC después de filtrar porque los percentiles
    de Pareto (80%/95%) cambian al restringir la población. Un material
    que es 'B' globalmente podría ser 'A' dentro de su categoría.
    """
    def _f(df, col):
        sub = df if categoria == 'Todas' else df[df['Categoria'] == categoria]
        return clasificar_abc(sub, col, config['abc'])
    return (
        _f(datos['df_cantidad'],   'Cantidad_Total'),
        _f(datos['df_frecuencia'], 'Frecuencia_Uso'),
        _f(datos['df_costo'],      'Costo_Total'),
    )


def _kpi_card(titulo, valor, color='primary'):
    """Genera una tarjeta KPI para el módulo Resumen."""
    return dbc.Col(
        dbc.Card([
            dbc.CardBody([
                html.H6(titulo, className='card-subtitle text-muted mb-1'),
                html.H3(valor, className=f'card-title text-{color} mb-0'),
            ])
        ], className='shadow-sm h-100'),
        width=3
    )


def _nota_formula():
    """Componente HTML reutilizable que muestra la fórmula del Score."""
    return dbc.Alert([
        html.Strong("📐 Score de Criticidad — "),
        dcc.Markdown(FORMULA_SCORE, style={'display': 'inline'}),
        html.Br(),
        html.Small(FORMULA_SCORE_DETALLE, className='text-muted'),
    ], color='info', className='mt-3')


# ─────────────────────────────────────────────────────────────────────────────
# ROUTING
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(Output("page-content", "children"), [Input("url", "pathname")])
def render_page_content(pathname):
    datos = app.server.config['DATOS_GLOBALES']
    categorias = datos.get('categorias', [])

    if pathname == "/":
        return overview.layout_overview(categorias)
    elif pathname == "/pareto":
        return pareto.layout_pareto(categorias)
    elif pathname == "/matrices":
        return matrices.layout_matrices(categorias)
    elif pathname == "/triple":
        return triple.layout_triple(categorias)
    elif pathname == "/statistics":
        return statistics.layout_statistics(categorias)
    elif pathname == "/projects":
        dict_proyectos = datos.get('dict_proyectos', {})
        key = datos.get('key_proyectos', 'Materiales y Suministros')
        df_raw = dict_proyectos.get(key, pd.DataFrame())
        col_proyecto = next(
            (c for c in df_raw.columns if 'Proyecto' in str(c) or 'proyecto' in str(c)), None
        )
        proyectos_lista = (
            sorted(df_raw[col_proyecto].dropna().unique().tolist()) if col_proyecto else []
        )
        return projects.layout_projects(proyectos_lista)

    return html.Div([
        html.H1("404: No encontrado", className="text-danger"),
        html.P(f"La ruta {pathname} no existe."),
    ], className="p-3 bg-light rounded-3")


# ─────────────────────────────────────────────────────────────────────────────
# UPLOAD
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('upload-output', 'children'),
    [Input('upload-data', 'contents')],
    [State('upload-data', 'filename')]
)
def update_output(contents, filename):
    if contents is None:
        return ""
    try:
        _content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        config = app.server.config['CONFIG']
        datos_actualizados = ejecutar_pipeline(config, contenido_proyectos_bytes=decoded)
        app.server.config['DATOS_GLOBALES'] = datos_actualizados
        return html.Span(
            f"✅ {filename} procesado correctamente. Navegá a cualquier módulo para ver los datos actualizados.",
            style={'color': 'green', 'fontWeight': 'bold'}
        )
    except Exception as e:
        return html.Span(
            f"❌ Error: {e}",
            style={'color': 'red', 'fontWeight': 'bold'}
        )


# ─────────────────────────────────────────────────────────────────────────────
# OVERVIEW (Resumen)
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    [Output('overview-kpis', 'children'),
     Output('overview-grafico-categorias', 'figure'),
     Output('overview-grafico-triple', 'figure'),
     Output('overview-tabla-top', 'children')],
    [Input('dropdown-overview', 'value')]
)
def update_overview(categoria):
    datos = app.server.config['DATOS_GLOBALES']
    config = app.server.config['CONFIG']

    if datos.get('df_cantidad') is None or datos['df_cantidad'].empty:
        vacio = go.Figure().update_layout(title="Sin datos cargados")
        return [], vacio, vacio, html.Div("Cargá un archivo de proyectos para ver el resumen.")

    df_c, df_f, df_v = _filtrar_y_clasificar(datos, config, categoria)
    df_t = clasificar_abc_triple(df_c, 'Cantidad_Total', df_f, 'Frecuencia_Uso', df_v, 'Costo_Total')
    df_stats = calcular_analisis_estadistico(
        datos['df_cantidad'], datos['df_frecuencia'], datos['df_costo'], categoria
    )

    # ── KPI Cards ──────────────────────────────────────────────────────────
    n_total   = df_t['Codigo'].nunique()
    n_critico = (df_t['Analisis_Triple'] == 'Crítico').sum()
    n_alto    = (df_t['Analisis_Triple'] == 'Alto').sum()
    costo_total = df_v['Costo_Total'].sum()

    kpis = [
        _kpi_card("Materiales únicos", f"{n_total:,}", 'primary'),
        _kpi_card("🔴 Críticos", f"{n_critico}", 'danger'),
        _kpi_card("🟠 Alta criticidad", f"{n_alto}", 'warning'),
        _kpi_card("Costo Total", f"USD {costo_total:,.2f}", 'success'),
    ]

    # ── Gráfico distribución por Categoría ─────────────────────────────────
    import plotly.express as px
    dist_cat = df_v.groupby('Categoria')['Costo_Total'].sum().reset_index()
    fig_cat = px.bar(
        dist_cat.sort_values('Costo_Total', ascending=True),
        x='Costo_Total', y='Categoria', orientation='h',
        title='Costo Total por Categoría',
        labels={'Costo_Total': 'USD', 'Categoria': ''},
        template='plotly_white',
        color='Costo_Total', color_continuous_scale='Blues'
    )
    fig_cat.update_layout(showlegend=False, coloraxis_showscale=False, height=350)

    # ── Gráfico Torta Triple ────────────────────────────────────────────────
    orden_cat = ['Crítico', 'Alto', 'Medio', 'Bajo', 'Mínimo']
    fig_triple = charts.grafico_torta_criticidad(
        df_t, 'Analisis_Triple',
        f'Distribución de Criticidad ({categoria})',
        orden_cat, config['colores_torta']
    )

    # ── Tabla Top 10 + Nota de fórmula ─────────────────────────────────────
    # Obtener cantidad de proyectos únicos procesados para la nota al pie
    key_proj = datos.get('key_proyectos', 'Materiales y Suministros')
    df_raw = datos.get('dict_proyectos', {}).get(key_proj, pd.DataFrame())
    col_proyecto = next((c for c in df_raw.columns if 'Proyecto' in str(c) or 'proyecto' in str(c)), None)
    n_proyectos = df_raw[col_proyecto].nunique() if (col_proyecto and not df_raw.empty) else 0

    if n_proyectos > 0:
        texto_pie = f"Datos basados en {n_proyectos} proyectos procesados."
    else:
        texto_pie = "Datos basados en archivo de consumo procesado."

    if not df_stats.empty:
        top10 = df_stats.head(10)
        tabla_top = html.Div([
            tables.tabla_estadisticas(top10, 'dt-overview-top'),
            _nota_formula(),
            html.Div(
                texto_pie,
                style={
                    'textAlign': 'right',
                    'fontStyle': 'italic',
                    'color': 'gray',
                    'marginTop': '15px',
                    'fontSize': '0.85rem'
                }
            )
        ])
    else:
        tabla_top = html.Div([
            html.Div("Sin datos estadísticos."),
            html.Div(
                texto_pie,
                style={
                    'textAlign': 'right',
                    'fontStyle': 'italic',
                    'color': 'gray',
                    'marginTop': '15px',
                    'fontSize': '0.85rem'
                }
            )
        ])

    return kpis, fig_cat, fig_triple, tabla_top


# ─────────────────────────────────────────────────────────────────────────────
# PARETO
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('pareto-content', 'children'),
    [Input('dropdown-pareto', 'value'),
     Input('tabs-pareto', 'active_tab')]
)
def update_pareto(categoria, active_tab):
    datos = app.server.config['DATOS_GLOBALES']
    config = app.server.config['CONFIG']

    tab_cfg = {
        'tab-cantidad':   ('df_cantidad',   'Cantidad_Total',  'Pareto por Cantidades'),
        'tab-frecuencia': ('df_frecuencia', 'Frecuencia_Uso',  'Pareto por Frecuencia'),
        'tab-costo':      ('df_costo',      'Costo_Total',     'Pareto por Costo Total'),
    }
    key_df, col_val, titulo = tab_cfg.get(active_tab, tab_cfg['tab-cantidad'])

    df = datos.get(key_df, pd.DataFrame())
    if df.empty:
        return html.Div("Sin datos. Cargá un archivo de proyectos.")

    sub = df if categoria == 'Todas' else df[df['Categoria'] == categoria]
    df_abc = clasificar_abc(sub, col_val, config['abc'])

    # Enriquecer con Score de Criticidad para dar contexto cruzado
    df_stats = calcular_analisis_estadistico(
        datos['df_cantidad'], datos['df_frecuencia'], datos['df_costo'], categoria
    )
    if not df_stats.empty:
        score_map = df_stats.set_index('Codigo')['Score_Criticidad']
        df_abc['Score_Criticidad'] = df_abc['Codigo'].map(score_map).fillna(0).round(2)

    grafico = charts.grafico_pareto(df_abc, col_val, f"{titulo} ({categoria})")
    tabla   = tables.tabla_pareto(df_abc, col_val, 'dt-pareto')

    return html.Div([
        dcc.Graph(figure=grafico),
        html.Br(),
        # Botón de exportación a Excel
        dbc.Button("📥 Exportar a Excel", id='btn-export-pareto', color='secondary', size='sm', className='mb-2'),
        dcc.Download(id='download-pareto'),
        tabla
    ])


@app.callback(
    Output('download-pareto', 'data'),
    [Input('btn-export-pareto', 'n_clicks')],
    [State('dropdown-pareto', 'value')],
    prevent_initial_call=True
)
def export_pareto(n_clicks, categoria):
    """Genera un Excel con las 3 métricas Pareto clasificadas y lo descarga."""
    datos = app.server.config['DATOS_GLOBALES']
    config = app.server.config['CONFIG']

    def _clasificar(key_df, col_val):
        df = datos.get(key_df, pd.DataFrame())
        sub = df if categoria == 'Todas' else df[df['Categoria'] == categoria]
        return clasificar_abc(sub, col_val, config['abc'])

    df_cant  = _clasificar('df_cantidad', 'Cantidad_Total')
    df_frec  = _clasificar('df_frecuencia', 'Frecuencia_Uso')
    df_costo = _clasificar('df_costo', 'Costo_Total')

    buffer = exportar_pareto_bytes(df_cant, df_frec, df_costo)
    return dcc.send_bytes(buffer.getvalue(), f"Pareto_{categoria}.xlsx")


# ─────────────────────────────────────────────────────────────────────────────
# ANÁLISIS DOBLE
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('matrices-content', 'children'),
    [Input('dropdown-matrices', 'value'),
     Input('tabs-matrices', 'active_tab')]
)
def update_matrices(categoria, active_tab):
    datos = app.server.config['DATOS_GLOBALES']
    config = app.server.config['CONFIG']
    esq_crit = config['criticidad_doble']
    estilos  = config['estilos_criticidad']
    orden    = config['orden_criticidad']

    df_c, df_f, df_v = _filtrar_y_clasificar(datos, config, categoria)

    if active_tab == 'tab-frec-costo':
        df_m    = clasificar_abc_doble(df_f, 'Frecuencia_Uso', 'Frec', df_v, 'Costo_Total', 'Costo', esq_crit)
        grafico = charts.heatmap_abc_doble(df_m, 'ABC_Frec', 'ABC_Costo', f"Frecuencia vs Costo ({categoria})", 'YlOrRd')
    elif active_tab == 'tab-frec-cant':
        df_m    = clasificar_abc_doble(df_f, 'Frecuencia_Uso', 'Frec', df_c, 'Cantidad_Total', 'Cant', esq_crit)
        grafico = charts.heatmap_abc_doble(df_m, 'ABC_Frec', 'ABC_Cant', f"Frecuencia vs Cantidad ({categoria})", 'YlGnBu')
    else:
        df_m    = clasificar_abc_doble(df_c, 'Cantidad_Total', 'Cant', df_v, 'Costo_Total', 'Costo', esq_crit)
        grafico = charts.heatmap_abc_doble(df_m, 'ABC_Cant', 'ABC_Costo', f"Cantidad vs Costo ({categoria})", 'Reds')

    # Enriquecer con Score para contexto numérico
    df_stats = calcular_analisis_estadistico(
        datos['df_cantidad'], datos['df_frecuencia'], datos['df_costo'], categoria
    )
    if not df_stats.empty:
        score_map = df_stats.set_index('Codigo')['Score_Criticidad']
        df_m['Score_Criticidad'] = df_m['Codigo'].map(score_map).fillna(0).round(2)

    df_m = df_m.sort_values(
        by='Criticidad', key=lambda s: s.map(lambda v: orden.get(v, 99))
    ).reset_index(drop=True)

    tabla = tables.tabla_matriz_comparativa(df_m, 'dt-matrices', estilos)

    return html.Div([
        dcc.Graph(figure=grafico),
        html.Br(),
        tabla
    ])


# ─────────────────────────────────────────────────────────────────────────────
# ANÁLISIS TRIPLE
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('triple-content', 'children'),
    [Input('dropdown-triple', 'value')]
)
def update_triple(categoria):
    datos = app.server.config['DATOS_GLOBALES']
    config = app.server.config['CONFIG']
    estilos = config['estilos_criticidad']

    df_c, df_f, df_v = _filtrar_y_clasificar(datos, config, categoria)
    df_t = clasificar_abc_triple(df_c, 'Cantidad_Total', df_f, 'Frecuencia_Uso', df_v, 'Costo_Total')

    orden_cat = ['Crítico', 'Alto', 'Medio', 'Bajo', 'Mínimo']
    df_t['Analisis_Triple'] = pd.Categorical(df_t['Analisis_Triple'], categories=orden_cat, ordered=True)
    df_t = df_t.sort_values('Analisis_Triple').reset_index(drop=True)

    # Dispersión de precios: muestra si los materiales críticos además
    # se están comprando a precios desviados del maestro.
    df_stats = calcular_analisis_estadistico(
        datos['df_cantidad'], datos['df_frecuencia'], datos['df_costo'], categoria
    )

    fig_torta = charts.grafico_torta_criticidad(
        df_t, 'Analisis_Triple',
        f"Distribución de Criticidad ({categoria})",
        orden_cat, config['colores_torta']
    )

    graficos = [dbc.Col(dcc.Graph(figure=fig_torta), width=6)]
    if not df_stats.empty:
        fig_disp = charts.grafico_dispersion_precios(df_stats)
        graficos.append(dbc.Col(dcc.Graph(figure=fig_disp), width=6))

    tabla = tables.tabla_triple(df_t, 'dt-triple', estilos)

    return html.Div([
        dbc.Row(graficos),
        html.Br(),
        tabla
    ])


# ─────────────────────────────────────────────────────────────────────────────
# ESTADÍSTICAS
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('statistics-content', 'children'),
    [Input('dropdown-statistics', 'value')]
)
def update_statistics(categoria):
    datos = app.server.config['DATOS_GLOBALES']

    df_stats = calcular_analisis_estadistico(
        datos['df_cantidad'], datos['df_frecuencia'], datos['df_costo'], categoria
    )

    if df_stats.empty:
        return html.Div("Sin datos para la categoría seleccionada.")

    fig_score = charts.grafico_score_criticidad(df_stats)
    fig_disp  = charts.grafico_dispersion_precios(df_stats)
    tabla     = tables.tabla_estadisticas(df_stats, 'dt-stats')

    return html.Div([
        dbc.Row([
            dbc.Col(dcc.Graph(figure=fig_score), width=6),
            dbc.Col(dcc.Graph(figure=fig_disp),  width=6),
        ]),
        html.Br(),
        _nota_formula(),
        html.H5(f"Todos los materiales ({len(df_stats):,} códigos)"),
        tabla
    ])


# ─────────────────────────────────────────────────────────────────────────────
# PROYECTOS
# ─────────────────────────────────────────────────────────────────────────────

@app.callback(
    Output('projects-content', 'children'),
    [Input('dropdown-projects', 'value')]
)
def update_projects(proyecto):
    datos = app.server.config['DATOS_GLOBALES']
    key   = datos.get('key_proyectos', 'Materiales y Suministros')
    df_raw = datos.get('dict_proyectos', {}).get(key, pd.DataFrame())

    if df_raw.empty:
        return html.Div("Sin datos de proyectos. Cargá un archivo.")

    col_proyecto = next(
        (c for c in df_raw.columns if 'Proyecto' in str(c) or 'proyecto' in str(c)), None
    )
    col_nombre = 'Nombre' if 'Nombre' in df_raw.columns else df_raw.columns[2]
    col_cant   = next((c for c in df_raw.columns if c == 'Cantidad'), None)
    col_precio = next((c for c in df_raw.columns if 'Precio SW' in str(c)), None)

    df_f = df_raw if (proyecto == 'Todos' or col_proyecto is None) \
           else df_raw[df_raw[col_proyecto] == proyecto]

    if df_f.empty:
        return html.Div("No hay datos para el proyecto seleccionado.")

    agg_dict = {'Veces_Usado': ('Codigo', 'count')}
    if col_cant:
        agg_dict['Cantidad_Total'] = (col_cant, 'sum')
    if col_precio:
        agg_dict['Precio_SW_Promedio'] = (col_precio, 'mean')

    res = (
        df_f.groupby('Codigo')
        .agg(Nombre=(col_nombre, 'first'), **agg_dict)
        .reset_index()
        .sort_values('Veces_Usado', ascending=False)
    )

    tabla = tables.tabla_materiales_proyecto(res, 'dt-projects')
    return html.Div([
        html.P(
            f"Materiales distintos: {res['Codigo'].nunique():,}  |  "
            f"Usos totales: {res['Veces_Usado'].sum():,}",
            style={'fontWeight': 'bold'}
        ),
        tabla
    ])
