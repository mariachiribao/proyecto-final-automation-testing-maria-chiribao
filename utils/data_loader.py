"""
Cargador de Datos Externos (JSON y CSV)
---------------------------------------
Provee funciones reutilizables para leer conjuntos de datos de prueba
desde la carpeta `data/` y alimentar pruebas parametrizadas en Pytest.
"""

import csv
import json
import os
from typing import Any, Dict, List

from utils.helpers import DATA_DIR
from utils.logger import get_logger

logger = get_logger(__name__)


def cargar_json(nombre_archivo: str) -> Any:
    """
    Lee y deserializa un archivo JSON ubicado en el directorio `data/`.

    :param nombre_archivo: Nombre del archivo (ej. 'login_data.json').
    :return: Contenido parseado (dict o list).
    """
    ruta = os.path.join(DATA_DIR, nombre_archivo)
    logger.debug("Cargando datos JSON desde: %s", ruta)
    with open(ruta, mode="r", encoding="utf-8") as archivo:
        return json.load(archivo)


def cargar_csv(nombre_archivo: str) -> List[Dict[str, str]]:
    """
    Lee un archivo CSV ubicado en el directorio `data/` y retorna una lista
    de diccionarios (una entrada por fila usando los encabezados como claves).

    :param nombre_archivo: Nombre del archivo (ej. 'productos.csv').
    :return: Lista de diccionarios con los registros del CSV.
    """
    ruta = os.path.join(DATA_DIR, nombre_archivo)
    logger.debug("Cargando datos CSV desde: %s", ruta)
    with open(ruta, mode="r", encoding="utf-8", newline="") as archivo:
        lector = csv.DictReader(archivo)
        return [dict(fila) for fila in lector]
