"""Generación de gráficos Plotly para el dashboard.

Cada función recibe un DataFrame ya procesado y retorna una go.Figure.
Los gráficos se renderizan en el dashboard vía dcc.Graph(figure=...).
Todos usan template 'plotly_white' para consistencia visual.
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


def grafico_pareto(df: pd.DataFrame, col_val: str, titulo: str) -> go.Figure:
    """Gráfico combinado de barras (valor) + línea (% acumulado) — visualización Pareto.
    
    Se limita a 30 items para legibilidad del eje X. El detalle completo
    siempre está disponible en la tabla debajo del gráfico.
    El hover muestra Código + Nombre para identificar el material sin 
    buscar en la tabla.
    """
    if df.empty:
        return go.Figure().update_layout(title="Sin datos")

    df_sorted = df.sort_values(by=col_val, ascending=False).head(30)

    fig = go.Figure()

    # Barras: valor de la métrica por material
    fig.add_trace(go.Bar(
        x=df_sorted['Codigo'],
        y=df_sorted[col_val],
        name=col_val,
        marker_color='royalblue',
        hovertemplate=(
            '<b>%{x}</b><br>'
            + col_val + ': %{y:,.2f}<br>'
            + 'Nombre: %{customdata[0]}<br>'
            + 'Categoría: %{customdata[1]}'
            + '<extra></extra>'
        ),
        customdata=df_sorted[['Nombre', 'Categoria']].values
    ))

    # Línea: % acumulado sobre eje secundario para leer el punto de corte ABC
    fig.add_trace(go.Scatter(
        x=df_sorted['Codigo'],
        y=df_sorted['% Acumulado'],
        name='% Acumulado',
        yaxis='y2',
        mode='lines+markers',
        marker_color='crimson',
        hovertemplate='%{y:.1f}%<extra></extra>'
    ))

    fig.update_layout(
        title=titulo,
        xaxis_title="Material (Top 30)",
        yaxis_title=col_val,
        yaxis2=dict(title="% Acumulado", overlaying='y', side='right', range=[0, 105]),
        legend=dict(x=0.1, y=1.1, orientation="h"),
        template="plotly_white",
        height=450,
    )

    return fig


def heatmap_abc_doble(df: pd.DataFrame, col_a1: str, col_a2: str,
                       titulo: str, cmap: str = 'YlOrRd') -> go.Figure:
    """Mapa de calor 3×3 para el cruce de dos clasificaciones ABC.
    
    Cada celda muestra cuántos materiales caen en esa combinación (ej: A×B).
    Las zonas de color más intenso indican concentración — si la celda A×A
    tiene muchos materiales, hay un grupo grande de alto impacto para revisar.
    """
    if df.empty:
        return go.Figure().update_layout(title="Sin datos")

    df_str = df.copy()
    df_str[col_a1] = df_str[col_a1].astype(str)
    df_str[col_a2] = df_str[col_a2].astype(str)

    orden = ['A', 'B', 'C']
    pivot = (
        df_str.groupby([col_a1, col_a2], observed=True)
        .size()
        .unstack(fill_value=0)
        .reindex(index=orden, columns=orden, fill_value=0)
    )

    fig = px.imshow(
        pivot.values,
        labels=dict(x=col_a2, y=col_a1, color="N° Materiales"),
        x=pivot.columns, y=pivot.index,
        color_continuous_scale=cmap,
        text_auto=True,
        title=titulo
    )
    fig.update_layout(template="plotly_white", height=400)
    return fig


def grafico_torta_criticidad(df: pd.DataFrame, col_nivel: str, titulo: str,
                              orden: list, colores: list) -> go.Figure:
    """Gráfico de dona con distribución porcentual de niveles de criticidad.
    
    El hueco central (hole=0.4) permite leer el total de materiales
    sin que domine visualmente la categoría más grande.
    """
    if df.empty:
        return go.Figure().update_layout(title="Sin datos")

    dist = df[col_nivel].value_counts().reindex(orden).fillna(0)
    color_map = dict(zip(orden, colores))

    fig = px.pie(
        names=dist.index, values=dist.values,
        title=f"{titulo} (n={int(dist.sum())})",
        color=dist.index, color_discrete_map=color_map,
        hole=0.4
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(template="plotly_white", height=400)
    return fig


def grafico_score_criticidad(df: pd.DataFrame) -> go.Figure:
    """Barras horizontales del Score de Criticidad — top 20 materiales.
    
    El gradiente de color (amarillo → rojo) refuerza visualmente
    cuáles materiales requieren atención urgente.
    """
    if df.empty:
        return go.Figure().update_layout(title="Sin datos")

    df_top = df.head(20).sort_values(by='Score_Criticidad', ascending=True)

    fig = px.bar(
        df_top, x='Score_Criticidad', y='Codigo',
        orientation='h',
        color='Score_Criticidad', color_continuous_scale='YlOrRd',
        title="Top 20 — Score de Criticidad",
        hover_data=['Nombre', 'Categoria', 'Ranking']
    )
    fig.update_layout(template="plotly_white", height=500)
    return fig


def grafico_dispersion_precios(df: pd.DataFrame) -> go.Figure:
    """Scatter: precio unitario real vs precio de referencia (maestro).
    
    La línea diagonal punteada x=y marca el precio ideal. Puntos por
    encima de la línea se están comprando más caro que el maestro;
    puntos por debajo, más barato. El color indica el % de desvío.
    """
    if df.empty:
        return go.Figure().update_layout(title="Sin datos")

    # Filtrar NaN para evitar puntos flotantes en el scatter
    df_plot = df.dropna(subset=['Precio_USD_SW', 'Precio_Unitario_Real'])
    if df_plot.empty:
        return go.Figure().update_layout(title="Sin datos de precios comparables")

    fig = px.scatter(
        df_plot,
        x='Precio_USD_SW', y='Precio_Unitario_Real',
        color='Desviacion_Precio_%',
        color_continuous_scale='RdBu_r',
        color_continuous_midpoint=0,
        hover_data=['Codigo', 'Nombre', 'Categoria'],
        title="Dispersión de Precios: Real vs Maestro"
    )

    max_val = max(
        df_plot['Precio_USD_SW'].max(),
        df_plot['Precio_Unitario_Real'].max()
    )
    if pd.isna(max_val):
        max_val = 1

    fig.add_shape(
        type="line", x0=0, y0=0, x1=max_val, y1=max_val,
        line=dict(color="black", dash="dash")
    )
    fig.update_layout(template="plotly_white", height=450)
    return fig
