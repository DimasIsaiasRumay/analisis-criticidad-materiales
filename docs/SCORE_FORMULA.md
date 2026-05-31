# Fórmula del Score de Criticidad

## Resumen

El **Score de Criticidad** es un indicador numérico compuesto (escala 0–100) que combina tres métricas del análisis ABC para producir un ranking único de materiales por impacto operativo y financiero.

## Fórmula

```
Score = (Costo_normalizado × 0.50) + (Frecuencia_normalizada × 0.30) + (Cantidad_normalizada × 0.20)
```

Donde cada métrica se normaliza con **min-max scaling**:

```
Valor_normalizado = (Valor - Mínimo) / (Máximo - Mínimo)
```

Esto lleva cada métrica al rango [0, 1] antes de aplicar los pesos, para que sean comparables independientemente de sus unidades y magnitudes originales.

## Justificación de los pesos

| Métrica | Peso | Justificación |
|---|---|---|
| **Costo total** | 50% | Es lo que más impacta directamente en el presupuesto. Un material caro y frecuente consume una proporción desproporcionada del capital de compras. |
| **Frecuencia de uso** | 30% | Indica dependencia operativa. Un material que aparece en muchos proyectos es difícil de sustituir y un quiebre de stock detiene múltiples líneas de trabajo. |
| **Cantidad total** | 20% | Indica volumen, pero no necesariamente impacto financiero. Un tornillo estándar puede tener mucha cantidad pero bajo costo unitario. |

## Umbrales de alerta

| Score | Alerta | Significado |
|---|---|---|
| > 70 | 🔴 Revisar Stock | Material de alto impacto. Verificar niveles de inventario, negociar precios, evaluar proveedores alternativos. |
| 40 – 70 | 🟡 Atención | Material de impacto moderado. Monitorear tendencia de consumo. |
| < 40 | 🟢 Estable | Material de bajo impacto relativo. Gestión estándar. |

## Dispersión de precios

Complementario al Score, el sistema calcula la **dispersión de precios**:

```
Desviación (%) = ((Precio_Unitario_Real / Precio_Maestro) - 1) × 100
```

- **Precio Unitario Real** = Costo Total / Cantidad Total (lo que realmente se pagó)
- **Precio Maestro** = Precio USD del catálogo de artículos

Una desviación mayor al **±20%** se marca en rojo en las tablas, porque indica que se está comprando a un precio significativamente distinto al de referencia. Esto puede señalar:

- Un error en la carga de precios del maestro
- Un cambio de proveedor no actualizado en el sistema
- Una oportunidad de negociación si el precio real es menor

## Ejemplo

| Material                  | Costo_norm | Frec_norm | Cant_norm | Score        |
| ------------------------- | ---------- | --------- | --------- | ------------ |
| MP_0596 (Cadena GALV)     | 1.00       | 0.42      | 1.00      | **82.60** 🔴 |
| MP_0337 (Bulon CRCC 5/16) | 0.15       | 0.85      | 0.60      | **45.00** 🟡 |
| MP_0012 (Tornillo 4mm)    | 0.02       | 0.10      | 0.30      | **10.00** 🟢 |

## Aplicación operativa

Estos niveles de criticidad no son un resultado abstracto. En la operación real de la fábrica, determinan:

- **La ubicación física** de cada material en planta — los materiales críticos se almacenan junto a los centros de producción para minimizar tiempos de preparación.
- **La frecuencia de control de stock** — los materiales críticos se revisan semanalmente, mientras que los de baja atención se controlan mensualmente.
- **Las prioridades de negociación** con proveedores — un Score alto señala materiales donde una mejora del precio tiene impacto directo en el presupuesto.

> Para el detalle completo de cómo estos resultados se aplican en un entorno industrial real, ver [REAL_WORLD_APPLICATION.md](REAL_WORLD_APPLICATION.md).
