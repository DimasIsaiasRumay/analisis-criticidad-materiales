"""Punto de entrada para ejecutar el dashboard.

Uso: python run.py
Abre el navegador en http://127.0.0.1:8050
"""

import os
import sys

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from dashboard.app import app

if __name__ == '__main__':
    config = app.server.config['CONFIG']
    host = config['dashboard']['host']
    port = config['dashboard']['port']
    print(f"Iniciando Dashboard en http://{host}:{port}")
    app.run(
        debug=config['dashboard']['debug'],
        host=host,
        port=port
    )
