"""
Constantes Globales y Utilidades de Evidencias (Screenshots)
------------------------------------------------------------
Centraliza URLs, rutas del proyecto y funciones para capturar y nombrar
automáticamente capturas de pantalla ante fallos o hitos clave.
"""

import os
import re
from datetime import datetime
from typing import Tuple

from utils.logger import get_logger

logger = get_logger(__name__)

# ==============================================================================
# RUTAS DEL PROYECTO
# ==============================================================================
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
REPORTS_DIR = os.path.join(PROJECT_ROOT, "reports")
SCREENSHOTS_DIR = os.path.join(REPORTS_DIR, "screenshots")

# ==============================================================================
# URLS Y CONSTANTES DE APLICACIÓN
# ==============================================================================
BASE_URL = "https://www.saucedemo.com/"
INVENTORY_URL = "https://www.saucedemo.com/inventory.html"
CART_URL = "https://www.saucedemo.com/cart.html"
CHECKOUT_STEP_ONE_URL = "https://www.saucedemo.com/checkout-step-one.html"
CHECKOUT_STEP_TWO_URL = "https://www.saucedemo.com/checkout-step-two.html"
CHECKOUT_COMPLETE_URL = "https://www.saucedemo.com/checkout-complete.html"

PAGE_TITLE_EXPECTED = "Swag Labs"
SECTION_TITLE_INVENTORY = "Products"
SECTION_TITLE_CART = "Your Cart"

# API Pública utilizada para la suite de pruebas de API (Restful-Booker)
API_BASE_URL = "https://restful-booker.herokuapp.com"


# ==============================================================================
# GESTIÓN DE CAPTURAS DE PANTALLA
# ==============================================================================
def _sanitizar_nombre(texto: str) -> str:
    """Reemplaza caracteres no válidos en nombres de archivo por guiones bajos."""
    sanitizado = re.sub(r"[^a-zA-Z0-9_-]+", "_", texto)
    return sanitizado.strip("_")[:100]


def tomar_captura(driver, nombre_archivo: str) -> str:
    """
    Guarda una captura de pantalla en `reports/screenshots/`.

    :param driver: Instancia activa de Selenium WebDriver.
    :param nombre_archivo: Nombre del archivo destino.
    :return: Ruta absoluta de la imagen guardada.
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    if not nombre_archivo.endswith(".png"):
        nombre_archivo += ".png"
    ruta_completa = os.path.join(SCREENSHOTS_DIR, nombre_archivo)
    driver.save_screenshot(ruta_completa)
    logger.info("Captura de pantalla guardada en: %s", ruta_completa)
    return ruta_completa


def tomar_captura_fallo(driver, test_name: str) -> Tuple[str, str, str]:
    """
    Captura pantalla automáticamente cuando falla una prueba UI.
    El nombre incluye el nombre del test y la fecha/hora exacta de ejecución.

    :param driver: Instancia activa de Selenium WebDriver.
    :param test_name: Nombre del test de Pytest (incluyendo parámetros si aplica).
    :return: Tupla (nombre_archivo, ruta_completa, imagen_base64).
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    nombre_limpio = _sanitizar_nombre(test_name)
    nombre_archivo = f"FAIL_{nombre_limpio}_{timestamp}.png"
    ruta_completa = os.path.join(SCREENSHOTS_DIR, nombre_archivo)

    driver.save_screenshot(ruta_completa)
    imagen_base64 = driver.get_screenshot_as_base64()
    logger.error("Test fallido '%s'. Captura guardada en: %s", test_name, ruta_completa)
    return nombre_archivo, ruta_completa, imagen_base64
