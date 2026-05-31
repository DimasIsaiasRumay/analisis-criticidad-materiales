"""
Clasificación ABC (Pareto) simple, doble y triple.

La clasificación ABC asigna a cada material una categoría (A/B/C) según
su peso relativo acumulado en una métrica.  La doble cruza dos métricas
para obtener una matriz de criticidad; la triple cruza las tres métricas
(cantidad, frecuencia, costo) para un nivel de criticidad consolidado.
"""
import pandas as pd

def clasificar_abc(df: pd.DataFrame, col_metrica: str, umbrales: dict) -> pd.DataFrame:
    """
    Aplica clasificación ABC (Pareto) sobre una métrica.

    El % acumulado se calcula sobre datos ya ordenados de mayor a menor.
    Se usa pd.cut con los umbrales configurables (por defecto 80/95) para
    asignar A/B/C automáticamente — esto evita iterar fila a fila y hace
    que los umbrales sean fáciles de ajustar desde settings.yaml.

    Si el total de la métrica es 0 (ej. no hay consumo de cierta categoría),
    se devuelve el DataFrame con ABC=NA para que los cruces doble/triple
    puedan manejarlo como 'Sin datos'.
    """
    df = df.copy().sort_values(by=col_metrica, ascending=False)
    total = df[col_metrica].sum()

    if total == 0:
        df['% Individual'] = 0.0
        df['% Acumulado']  = 0.0
        df['ABC']          = pd.NA
        return df

    df['% Individual'] = (df[col_metrica] / total) * 100
    df['% Acumulado']  = df['% Individual'].cumsum().clip(upper=100)
    
    a_thresh = umbrales.get('A', 0.80) * 100
    b_thresh = umbrales.get('B', 0.95) * 100
    
    df['ABC'] = pd.cut(
        df['% Acumulado'],
        bins=[0, a_thresh, b_thresh, 100],
        labels=['A', 'B', 'C'],
        include_lowest=True,
    )
    return df


def clasificar_abc_doble(
    df1: pd.DataFrame, col1: str, suf1: str,
    df2: pd.DataFrame, col2: str, suf2: str,
    esquema_criticidad: dict
) -> pd.DataFrame:
    """
    Cruza dos clasificaciones ABC en una Matriz Comparativa.

    El merge usa how='outer' para no perder materiales que solo aparecen
    en una de las dos métricas (ej. material con costo pero sin frecuencia
    registrada).  Nombre y Categoría se coalescen tomando el valor no-nulo
    de cualquiera de los dos DataFrames, ya que ambos se enriquecen desde
    el mismo maestro y solo difieren si un código falta en una métrica.
    """
    cols_df2 = ['Codigo', col2, 'ABC']
    for c in ['Nombre', 'Categoria']:
        if c in df2.columns:
            cols_df2.append(c)

    merged = pd.merge(
        df1[['Codigo', 'Nombre', 'Categoria', col1, 'ABC']],
        df2[cols_df2],
        on='Codigo',
        how='outer',
        suffixes=(f'_{suf1}', f'_{suf2}'),
    )

    col_a1, col_a2 = f'ABC_{suf1}', f'ABC_{suf2}'

    # Coalescencia: tras el outer join, Nombre y Categoria quedan duplicadas
    # con sufijos — se unifica tomando el primer valor disponible
    for campo in ['Nombre', 'Categoria']:
        col_suf1 = f'{campo}_{suf1}'
        col_suf2 = f'{campo}_{suf2}'
        if col_suf1 in merged.columns and col_suf2 in merged.columns:
            merged[campo] = merged[col_suf1].fillna(merged[col_suf2])
            merged.drop(columns=[col_suf1, col_suf2], inplace=True)
        elif f'{campo}' not in merged.columns and col_suf1 in merged.columns:
            merged.rename(columns={col_suf1: campo}, inplace=True)

    merged['Criticidad'] = merged.apply(
        lambda x: esquema_criticidad.get(
            f"{str(x[col_a1])},{str(x[col_a2])}", 'Sin datos'
        ),
        axis=1,
    )
    return merged


def _asignar_criticidad_triple(abc_cant, abc_frec, abc_costo) -> str:
    """
    Determina la criticidad combinada a partir de las 3 clasificaciones ABC.

    La lógica prioriza la cantidad de 'A' porque un material clasificado
    como A en las tres métricas simultáneamente es indiscutiblemente
    crítico.  La escala es:
      - 3×A = Crítico  (alto consumo, alta frecuencia, alto costo)
      - 2×A = Alto      (domina en 2 de 3 ejes)
      - 1×A o todo B = Medio  (importancia moderada)
      - algún B = Bajo  (baja contribución pero no despreciable)
      - todo C = Mínimo (cola larga del Pareto)

    Los valores NA se filtran porque un material puede no tener datos
    en alguna métrica si no aparece en el reporte de esa dimensión.
    """
    _NA_VALS = {'<NA>', 'None', 'nan', 'NaN', 'NA'}
    letras = [str(v) for v in [abc_cant, abc_frec, abc_costo]]
    validas = [v for v in letras if v not in _NA_VALS]
    
    if not validas:
        return 'Sin datos'
        
    ca = validas.count('A')
    cb = validas.count('B')
    
    if ca == 3: return 'Crítico'
    if ca == 2: return 'Alto'
    if ca == 1 or cb == len(validas): return 'Medio'
    if cb >= 1: return 'Bajo'
    return 'Mínimo'


def clasificar_abc_triple(
    df_cant: pd.DataFrame, col_cant: str,
    df_frec: pd.DataFrame, col_frec: str,
    df_costo: pd.DataFrame, col_costo: str
) -> pd.DataFrame:
    """
    Análisis cruzado de las 3 clasificaciones ABC (cantidad, frecuencia, costo).

    Recibe DataFrames que YA tienen la columna 'ABC' clasificada para cada
    métrica — esto permite reutilizar la clasificación simple ya calculada
    en vez de recalcularla.  El doble merge con outer garantiza que ningún
    material se pierda aunque solo aparezca en una o dos de las métricas.
    """
    res = pd.merge(
        df_cant[['Codigo', 'Nombre', 'Categoria', col_cant, 'ABC']],
        df_frec[['Codigo', col_frec, 'ABC']],
        on='Codigo', how='outer', suffixes=('_Cant', '_Frec')
    )
    res = pd.merge(res, df_costo[['Codigo', col_costo, 'ABC']], on='Codigo', how='outer')
    res = res.rename(columns={'ABC': 'ABC_Costo'})

    res['Analisis_Triple'] = res.apply(
        lambda x: _asignar_criticidad_triple(x['ABC_Cant'], x['ABC_Frec'], x['ABC_Costo']),
        axis=1
    )
    return res
