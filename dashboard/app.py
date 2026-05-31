"""Punto de entrada de la aplicación Dash.

Inicializa la app, carga la configuración desde settings.yaml,
resuelve variables de entorno para datos sensibles, ejecuta el
pipeline ETL inicial con los archivos locales y monta el layout.
"""

import dash
import dash_bootstrap_components as dbc
from dash import html, dcc
import yaml
import os
import re
import pandas as pd
from dotenv import load_dotenv

# Cargar variables de entorno desde .env antes de cualquier otra cosa,
# para que los datos sensibles (URL Odoo, credenciales) estén disponibles
# cuando se parsee el settings.yaml.
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

from pipeline.runner import ejecutar_pipeline
from .layout import create_layout


def _resolver_env_vars(config: dict) -> dict:
    """Reemplaza placeholders ${VAR_NAME} en el YAML por valores reales de os.environ.
    
    Esto permite mantener datos sensibles (URLs, credenciales) fuera del repositorio.
    Solo se resuelven strings que contengan el patrón ${...}.
    """
    if isinstance(config, dict):
        return {k: _resolver_env_vars(v) for k, v in config.items()}
    elif isinstance(config, list):
        return [_resolver_env_vars(item) for item in config]
    elif isinstance(config, str) and '${' in config:
        # Reemplaza ${VAR_NAME} por el valor de la variable de entorno
        return re.sub(
            r'\$\{(\w+)\}',
            lambda m: os.environ.get(m.group(1), ''),
            config
        )
    return config


# ── Cargar y resolver configuración ──────────────────────────────────────
config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'settings.yaml')
with open(config_path, 'r', encoding='utf-8') as f:
    config = _resolver_env_vars(yaml.safe_load(f))

# ── Inicializar Dash ─────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True
)

# ── Ejecutar pipeline ETL inicial ────────────────────────────────────────
# Se ejecuta al arrancar la app para tener datos listos antes del primer
# request. Si falla (ej: archivos no encontrados), la app arranca vacía
# y el usuario puede cargar datos vía Upload en el sidebar.
try:
    print("Ejecutando pipeline inicial con datos locales...")
    datos_globales = ejecutar_pipeline(config)
    print("Pipeline inicial ejecutado exitosamente.")
except Exception as e:
    print(f"Error en pipeline inicial: {e}")
    datos_globales = {
        'categorias': [],
        'dict_proyectos': {'Materiales y Suministros': pd.DataFrame()},
        'df_cantidad': pd.DataFrame(),
        'df_frecuencia': pd.DataFrame(),
        'df_costo': pd.DataFrame(),
    }

# Estado global compartido en el servidor Flask.
# En V1 local esto es suficiente. Para producción multi-usuario
# se migraría a dcc.Store (client-side) o Redis (server-side).
app.server.config['DATOS_GLOBALES'] = datos_globales
app.server.config['CONFIG'] = config

app.layout = create_layout()

# Los callbacks se importan después del layout para evitar
# referencias circulares (callbacks.py importa `app` de este módulo).
from . import callbacks

if __name__ == '__main__':
    app.run(
        debug=config['dashboard']['debug'],
        host=config['dashboard']['host'],
        port=config['dashboard']['port']
    )
