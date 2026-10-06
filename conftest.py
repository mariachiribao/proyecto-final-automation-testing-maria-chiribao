"""
Configuración global de Fixtures para Pytest
--------------------------------------------
Define el ciclo de vida del WebDriver para la ejecución de las pruebas.
"""

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager


@pytest.fixture(scope="module")
def driver():
    """
    Fixture que inicializa una instancia de Chrome WebDriver para el módulo de pruebas.
    
    - Configura opciones de estabilidad (maximizada, deshabilitar extensiones).
    - Entrega el driver a los tests mediante yield.
    - Cierra de manera limpia el navegador al finalizar todas las pruebas del módulo.
    """
    chrome_options = Options()
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-notifications")
    # Para ejecución en segundo plano (CI/CD), descomentar la siguiente línea:
    # chrome_options.add_argument("--headless=new")
    
    # Inicialización con Selenium Manager y fallback a ChromeDriverManager
    try:
        driver_instance = webdriver.Chrome(options=chrome_options)
    except Exception:
        service = Service(ChromeDriverManager().install())
        driver_instance = webdriver.Chrome(service=service, options=chrome_options)
    
    yield driver_instance
    
    # Teardown
    driver_instance.quit()
