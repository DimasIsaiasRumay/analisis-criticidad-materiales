# Arquitectura del Sistema

## Visión General

El sistema sigue una **arquitectura de pipeline por capas**, donde cada capa tiene una responsabilidad única y se comunica con la siguiente a través de DataFrames de Pandas. Este diseño permite reemplazar o extender cualquier capa sin afectar al resto.

```mermaid
flowchart LR
    A["📄 Excel / ERP"] --> B["connectors/"]
    B --> C["transformers/"]
    C --> D["analyzers/"]
    D --> E["reporters/"]
    D --> F["exporters/"]
    E --> G["dashboard/"]

    style A fill:#e3f2fd
    style B fill:#fff3e0
    style C fill:#fff3e0
    style D fill:#e8f5e9
    style E fill:#f3e5f5
    style F fill:#f3e5f5
    style G fill:#fce4ec
```

## Capas del Pipeline

### 1. Connectors (`connectors/`)

**Responsabilidad:** Lectura de fuentes de datos crudos.

Lee archivos Excel (maestro de artículos y reporte de proyectos) y los entrega como DataFrames sin ninguna transformación. El preprocesamiento del reporte de proyectos (`preprocesar_reporte_nuevo`) es la única excepción: corrige la estructura del Excel (elimina filas/columnas vacías, extrae el código del material) porque el archivo original tiene un formato no estándar con encabezados en la fila 2.

**Futuro:** Se integrará un conector al ERP Odoo utilizando su [API externa (JSON-RPC)](https://www.odoo.com/documentation/19.0/es_419/developer/reference/external_api.html) como fuente alternativa de datos en tiempo real.

---

### 2. Transformers (`transformers/`)

**Responsabilidad:** Limpieza, validación y normalización.

- **`cleaners.py`** — Convierte tipos de datos (strings a numéricos), rellena NaN, y valida contra los schemas definidos en `config/schemas.py`. Si faltan columnas requeridas, falla temprano con un mensaje explícito.
- **`normalizers.py`** — Normaliza códigos de material a uppercase para evitar duplicados por variantes de caso (ej: `mp_0829` vs `MP_0829`).

La limpieza se ejecuta **antes** de la normalización porque `pd.to_numeric` necesita trabajar sobre los tipos crudos del Excel.

---

### 3. Analyzers (`analyzers/`)

**Responsabilidad:** Lógica de negocio pura. Sin dependencias de UI ni I/O.

- **`pareto.py`** — Agrega métricas (cantidad total, frecuencia de uso, costo total) y cruza con el maestro para obtener nombres y categorías.
- **`abc_classifier.py`** — Clasificación ABC (Pareto) con umbrales configurables. Implementa:
  - **ABC simple:** una métrica → clasificación A/B/C
  - **ABC doble:** cruce de 2 métricas → 5 niveles de criticidad
  - **ABC triple:** cruce de 3 métricas → 5 niveles de criticidad
- **`kpi_calculator.py`** — Score de Criticidad compuesto y detección de dispersión de precios. Ver [SCORE_FORMULA.md](SCORE_FORMULA.md) para el detalle de la fórmula.

---

### 4. Reporters (`reporters/`)

**Responsabilidad:** Generación de visualizaciones (gráficos y tablas).

- **`charts.py`** — Figuras Plotly: Pareto (barras + línea acumulada), heatmap ABC, torta de criticidad, barras de score, scatter de dispersión de precios.
- **`tables.py`** — DataTables de Dash con formato condicional (colores por nivel ABC/criticidad) y redondeo a 2 decimales.

---

### 5. Exporters (`exporters/`)

**Responsabilidad:** Generación de archivos de salida.

Exporta los resultados a Excel para compartir con stakeholders que no acceden al dashboard o para quienes necesiten analizar los datos de forma independiente. Incluye exportación en memoria (bytes) para descarga directa desde la UI.

---

### 6. Dashboard (`dashboard/`)

**Responsabilidad:** Capa de presentación web.

- **`app.py`** — Inicialización de Dash, carga de config, ejecución del pipeline inicial.
- **`layout.py`** — Estructura de la UI (sidebar + contenido).
- **`callbacks.py`** — Lógica reactiva que conecta filtros y tabs con los analyzers.
- **`pages/`** — Layouts individuales de cada módulo (Resumen, Pareto, Doble, Triple, Estadísticas, Proyectos).
- **`components/`** — Widgets reutilizables (upload, filtro de categoría).

---

### 7. Pipeline (`pipeline/`)

**Responsabilidad:** Orquestación.

`runner.py` ejecuta las capas en orden (connect → clean → normalize → analyze) y retorna un diccionario con todos los DataFrames procesados. Es el único punto de entrada para ejecutar el análisis completo.

---

### 8. Config (`config/`)

**Responsabilidad:** Configuración externalizada.

- **`settings.yaml`** — Umbrales ABC, esquemas de criticidad, pesos del score, rutas de archivos, estilos. Los datos sensibles (URL Odoo, credenciales) se leen de variables de entorno vía `.env`.
- **`schemas.py`** — Contratos de datos: definen qué columnas y tipos espera cada etapa. Si un archivo no cumple el schema, el sistema falla con un mensaje que indica exactamente qué columnas faltan.

## Flujo de Datos

```mermaid
flowchart TD
    subgraph Entrada
        M["Maestro de Artículos<br/>(catálogo)"]
        P["Reporte de Proyectos<br/>(historial de consumo)"]
    end

    subgraph Pipeline
        C["Cargar Excel"] --> L["Limpiar + Validar schema"]
        L --> N["Normalizar códigos"]
        N --> A1["Agregar por métrica<br/>(cant, frec, costo)"]
        A1 --> ABC["Clasificar ABC<br/>(simple, doble, triple)"]
        ABC --> S["Calcular Score<br/>de Criticidad"]
    end

    subgraph Salida
        D["Dashboard Interactivo"]
        E["Excel descargable"]
    end

    M --> C
    P --> C
    S --> D
    S --> E
```

## Aplicación Real

La arquitectura no es un ejercicio teórico: los resultados del pipeline se utilizan operativamente para tomar decisiones de almacenamiento, control de inventario y distribución física de materiales en planta.

> Para ver cómo los outputs del sistema se traducen en decisiones operativas reales, ver [REAL_WORLD_APPLICATION.md](REAL_WORLD_APPLICATION.md).
