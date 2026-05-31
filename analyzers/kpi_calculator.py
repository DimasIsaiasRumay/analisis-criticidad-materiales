"""
Cálculo de KPIs de criticidad y alertas para materiales.

Combina las tres métricas ABC en un score ponderado, calcula la dispersión
de precios (real vs maestro) y genera alertas proxy de stock basadas en
la criticidad calculada.
"""
import pandas as pd
import numpy as np

def calcular_analisis_estadistico(
    df_cant: pd.DataFrame, df_frec: pd.DataFrame, df_costo: pd.DataFrame,
    categoria: str = 'Todas'
) -> pd.DataFrame:
    """
    Genera un score de criticidad multivariable, dispersión de precios y alertas.

    Pesos del score (50% costo, 30% frecuencia, 20% cantidad):
      - El costo pesa más (50%) porque es el driver principal de impacto
        financiero — un material caro y de alto consumo es más crítico que
        uno barato usado frecuentemente.
      - La frecuencia pesa 30% porque un material pedido muchas veces
        genera carga operativa y riesgo de desabastecimiento.
      - La cantidad pesa 20% porque el volumen por sí solo no indica
        criticidad si el material es barato y fácil de conseguir.

    Dispersión de precios: compara el precio unitario real (costo_total/cantidad)
    contra el precio del maestro (Precio_USD_SW).  Desviaciones mayores al ±20%
    se resaltan en el dashboard porque típicamente indican:
      - Maestro desactualizado (el precio real subió o bajó desde la última revisión)
      - Errores de carga en el reporte de proyectos
      - Negociaciones especiales no reflejadas en el maestro

    Alertas de stock: son indicadores proxy (no conectados al ERP en tiempo real)
    basados únicamente en el score de criticidad, útiles para priorizar la
    revisión manual del inventario.
    """
    def filtrar(df):
        return df if categoria == 'Todas' else df[df['Categoria'] == categoria]

    df_stats = pd.merge(
        filtrar(df_cant)[['Codigo', 'Nombre', 'Categoria', 'Cantidad_Total', 'Precio_USD_SW']],
        filtrar(df_frec)[['Codigo', 'Frecuencia_Uso']],
        on='Codigo', how='outer'
    )
    df_stats = pd.merge(
        df_stats,
        filtrar(df_costo)[['Codigo', 'Costo_Total']],
        on='Codigo', how='outer'
    )
    
    # NaN → 0 para materiales que no aparecen en todas las métricas
    # (ej. un material del maestro sin consumo registrado)
    for _col in ['Cantidad_Total', 'Frecuencia_Uso', 'Costo_Total']:
        if _col in df_stats.columns:
            df_stats[_col] = df_stats[_col].fillna(0)

    if df_stats.empty:
        return pd.DataFrame()

    # Min-max: escala cada métrica a [0, 1] para que los pesos sean
    # comparables independientemente de las magnitudes originales
    for col in ['Cantidad_Total', 'Frecuencia_Uso', 'Costo_Total']:
        rng = df_stats[col].max() - df_stats[col].min()
        df_stats[f'norm_{col}'] = (
            (df_stats[col] - df_stats[col].min()) / rng if rng > 0 else 0
        )

    # Score final en escala 0-100 (suma de pesos = 50 + 30 + 20 = 100)
    df_stats['Score_Criticidad'] = (
        df_stats.get('norm_Costo_Total', 0)    * 50 +
        df_stats.get('norm_Frecuencia_Uso', 0) * 30 +
        df_stats.get('norm_Cantidad_Total', 0) * 20
    ).round(2)

    # Dispersión: precio unitario real vs precio del maestro
    df_stats['Precio_Unitario_Real'] = np.where(
        df_stats['Cantidad_Total'] > 0,
        df_stats['Costo_Total'] / df_stats['Cantidad_Total'],
        np.nan
    )
    df_stats['Desviacion_Precio_%'] = np.where(
        df_stats['Precio_USD_SW'] > 0,
        ((df_stats['Precio_Unitario_Real'] / df_stats['Precio_USD_SW']) - 1) * 100,
        np.nan
    ).round(2)

    # Alertas proxy: umbrales 70/40 elegidos empíricamente para separar
    # ~10% críticos / ~30% atención / ~60% estables en distribuciones típicas
    # Alertas proxy con emojis para dar contexto de un vistazo
    df_stats['Alerta_Stock'] = np.where(
        df_stats['Score_Criticidad'] > 70, '🔴 Revisar Stock',
        np.where(df_stats['Score_Criticidad'] > 40, '🟡 Atención', '🟢 Estable')
    )

    # Se eliminan las columnas normalizadas intermedias — solo eran necesarias
    # para calcular el score, no aportan valor al usuario final
    cols_norm = [c for c in df_stats.columns if c.startswith('norm_')]
    df_stats = df_stats.drop(columns=cols_norm).sort_values('Score_Criticidad', ascending=False).reset_index(drop=True)
    
    # Agregar columna de Ranking ordenada por score descendente
    df_stats['Ranking'] = df_stats.index + 1
    
    # Reordenar columnas para que el Ranking esté al inicio
    cols = ['Ranking'] + [c for c in df_stats.columns if c != 'Ranking']
    return df_stats[cols]
