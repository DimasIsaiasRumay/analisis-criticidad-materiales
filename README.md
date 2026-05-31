# Sistema de Análisis de Criticidad de Materiales

## El problema

En una fábrica metalúrgica que maneja más de 2000 materiales — bulonería, chapas, perfiles, accesorios, insumos eléctricos, etc — las decisiones sobre qué stockear, dónde ubicarlo y cuándo controlarlo se tomaban por intuición o por urgencia.

El resultado era predecible: sobrestock de materiales baratos que ocupaban espacio valioso cerca de producción, y quiebres de stock en los materiales críticos que frenaban líneas de fabricación completas. No existía un criterio cuantitativo para responder preguntas básicas: *¿qué materiales justifican un control semanal? ¿cuáles deberían estar al lado de las máquinas de corte? ¿dónde tiene sentido negociar precios con proveedores?*

Este proyecto nace de esa necesidad real, en mi rol como analista de datos de producción.

## La solución

El sistema cruza el **listado de artículos que utiliza la empresa** (catálogo con precios) con el **historial de proyectos fabricados y sus listas de materiales** para clasificar cada material según su criticidad real, usando análisis ABC multidimensional.

### Outputs principales

| Output | Descripción |
|---|---|
| **Clasificación ABC por métrica** | Análisis de Pareto interactivo con tabla exportable a Excel. Clasifica los materiales en A (80%), B (95%) y C por cada métrica. |
| **Matriz de criticidad doble** | Cruce de 2 métricas ABC con mapa de calor. Asigna 5 niveles de criticidad (Crítico → Mínimo). |
| **Análisis triple** | Cruce simultáneo de las 3 métricas (Cantidad × Frecuencia × Costo) con distribución porcentual por nivel. |
| **Score de criticidad compuesto** | Ranking numérico ponderado: `Score = 50% × Costo + 30% × Frecuencia + 20% × Cantidad`. Incluye detección de dispersión de precios. |

## El impacto real

Este análisis no quedó en un dashboard. Sus resultados determinaron la **reorganización física completa del almacén de materiales** de la fábrica: qué chapas se almacenan junto a las máquinas de corte láser, cuáles van al patio exterior, con qué frecuencia se controla el stock de cada material y qué roles operativos son responsables de cada etapa.

> Para el caso de estudio completo, ver [docs/REAL_WORLD_APPLICATION.md](docs/REAL_WORLD_APPLICATION.md).

## Stack

| Tecnología | Uso |
|---|---|
| **Python 3.10+** | Lenguaje principal |
| **Pandas** | ETL y análisis de datos |
| **Plotly / Dash** | Dashboard interactivo con gráficos y tablas |
| **YAML** | Configuración externalizada (umbrales, reglas de negocio) |
| **python-dotenv** | Gestión segura de credenciales |

## Arquitectura

```
connectors/     → Lectura de fuentes de datos (Excel, futuro: ERP Odoo)
transformers/   → Limpieza, validación y normalización
analyzers/      → Lógica de negocio: ABC simple, doble, triple, score
reporters/      → Generación de tablas y gráficos (Plotly)
exporters/      → Exportación a Excel
dashboard/      → Aplicación web interactiva (Dash)
pipeline/       → Orquestador que encadena todas las capas
config/         → Configuración centralizada y contratos de datos
```

> Para más detalle sobre la arquitectura, ver [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
> Para la explicación de la fórmula del Score de Criticidad, ver [docs/SCORE_FORMULA.md](docs/SCORE_FORMULA.md).

## Screenshots

![Vista del Dashboard](docs/screenshots/dashboard_preview.png)

## Cómo correrlo

```bash
# 1. Instalar dependencias
pip install -r requirements.txt

# 2. Configurar variables de entorno (opcional, solo para conexión ERP)
cp .env.example .env
# Editar .env con credenciales reales

# 3. Colocar archivos Excel en data/raw/
# (o usar los datos de ejemplo en data/sample/)

# 4. Ejecutar
python run.py

# 5. Abrir en el navegador
# http://127.0.0.1:8050
```

## Datos

El sistema espera dos archivos Excel en `data/raw/`:

| Archivo | Contenido |
|---|---|
| Listado de artículos | Catálogo con código, nombre, tipo (categoría) y precio USD |
| Reporte de proyectos | Historial de consumo: qué material se usó en cada proyecto, con cantidad y precio |

> Se incluyen datos de ejemplo anonimizados en `data/sample/` para poder probar el sistema sin datos reales.

## Estado del proyecto

- [x] Pipeline ETL completo (carga → limpieza → análisis → visualización)
- [x] Clasificación ABC simple, doble y triple
- [x] Dashboard interactivo con filtros por categoría
- [x] Score de criticidad compuesto
- [x] Exportación a Excel
- [x] Aplicación real: reorganización de layout de planta basada en resultados
- [ ] Conexión en tiempo real con ERP Odoo
- [ ] Persistencia de análisis históricos
