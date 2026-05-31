"""
Orquestador del pipeline de análisis de materiales.

Ejecuta las etapas en orden: conexión → limpieza → normalización → métricas
→ clasificación ABC.  Pre-clasifica ABC globalmente (todas las categorías)
para que el dashboard pueda renderizar la vista "Todas" instantáneamente
sin recalcular, y filtra por categoría bajo demanda en las vistas
individuales.
"""
from connectors.xlsx_connector import cargar_maestro, cargar_proyectos
from transformers.cleaners import limpiar_maestro, limpiar_proyectos
from transformers.normalizers import normalizar_codigos
from analyzers.pareto import procesar_metrica
from analyzers.abc_classifier import clasificar_abc, clasificar_abc_doble, clasificar_abc_triple
from analyzers.kpi_calculator import calcular_analisis_estadistico

def ejecutar_pipeline(config: dict, ruta_maestro: str = None, 
                      ruta_proyectos: str = None, contenido_proyectos_bytes: bytes = None) -> dict:
    """
    Ejecuta el pipeline completo de análisis de materiales.

    El orden de las etapas es deliberado:
      1. Conexión: carga los archivos crudos.
      2. Limpieza ANTES de normalización: primero se corrigen tipos de dato
         y se validan schemas para detectar archivos incorrectos temprano,
         antes de gastar tiempo normalizando.
      3. Normalización DESPUÉS de limpieza: la normalización de códigos
         (uppercase, strip) necesita que la columna ya sea string válido —
         si se normaliza antes de limpiar, los NaN o tipos incorrectos
         podrían causar errores silenciosos.
      4. Métricas y ABC global: se pre-calcula sobre TODOS los materiales
         para que la vista "Todas" del dashboard esté lista inmediatamente.
         El filtrado por categoría individual se hace bajo demanda en los
         callbacks del dashboard para evitar multiplicar DataFrames en memoria.
    """
    # 1. CONEXIÓN — carga de archivos crudos
    ruta_m = ruta_maestro or config['rutas']['maestro']
    ruta_p = ruta_proyectos or config['rutas']['proyectos']
    
    df_maestro = cargar_maestro(ruta_m)
    if contenido_proyectos_bytes:
        dict_proyectos = cargar_proyectos(contenido_bytes=contenido_proyectos_bytes)
    else:
        dict_proyectos = cargar_proyectos(ruta=ruta_p)
    
    # 2. LIMPIEZA — tipos de dato y validación de schema
    df_maestro = limpiar_maestro(df_maestro)
    dict_proyectos = {k: limpiar_proyectos(v) for k, v in dict_proyectos.items()}
    
    # 3. NORMALIZACIÓN — uppercase de códigos para que los merges funcionen
    # (el maestro usa CODIGO y el reporte Codigo, ambos deben ser uppercase)
    df_maestro = normalizar_codigos(df_maestro, 'CODIGO')
    dict_proyectos = {k: normalizar_codigos(v, 'Codigo') for k, v in dict_proyectos.items()}
    
    # 4. MÉTRICAS — se toma la primera hoja disponible del reporte
    # (normalmente "Materiales y Suministros")
    key_proyectos = list(dict_proyectos.keys())[0]
    
    df_cantidad   = procesar_metrica(dict_proyectos[key_proyectos], df_maestro, 'cantidad')
    df_frecuencia = procesar_metrica(dict_proyectos[key_proyectos], df_maestro, 'frecuencia')
    df_costo      = procesar_metrica(dict_proyectos[key_proyectos], df_maestro, 'costo')
    
    # Pre-clasificar ABC sobre TODOS los materiales para que el dashboard
    # no tenga que recalcular cada vez que el usuario selecciona "Todas"
    df_cantidad_abc = clasificar_abc(df_cantidad, 'Cantidad_Total', config['abc'])
    df_frecuencia_abc = clasificar_abc(df_frecuencia, 'Frecuencia_Uso', config['abc'])
    df_costo_abc = clasificar_abc(df_costo, 'Costo_Total', config['abc'])

    # 5. RESULTADO — se devuelve todo lo necesario para el dashboard
    categorias = sorted(df_cantidad['Categoria'].dropna().unique().tolist())
    
    return {
        'maestro': df_maestro,
        'df_cantidad': df_cantidad_abc,
        'df_frecuencia': df_frecuencia_abc,
        'df_costo': df_costo_abc,
        'dict_proyectos': dict_proyectos,
        'categorias': categorias,
        'key_proyectos': key_proyectos
    }
