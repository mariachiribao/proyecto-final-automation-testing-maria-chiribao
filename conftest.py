"""
Configuración Global de Pytest (Fixtures y Hooks)
-------------------------------------------------
- Proveedor de Chrome WebDriver independiente por prueba (`scope="function"`).
- Soporte de modo headless por CLI (`--headless`) o variable de entorno (`HEADLESS=true`).
- Hook automático de capturas de pantalla ante fallos con incrustación en reporte HTML.
- Registro centralizado de inicio y fin de cada prueba mediante `logging`.
"""

import os

import pytest
from pytest_html import extras
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

from utils.helpers import tomar_captura_fallo
from utils.logger import get_logger

logger = get_logger("conftest")


def pytest_addoption(parser):
    """Agrega opciones personalizadas de línea de comandos para Pytest."""
    parser.addoption(
        "--headless",
        action="store_true",
        default=False,
        help="Ejecuta el navegador Chrome en modo headless (sin interfaz gráfica).",
    )


def pytest_html_report_title(report):
    """Personaliza el título principal del reporte HTML generado por pytest-html."""
    report.title = "Reporte de Automatización de Pruebas - UI (SauceDemo) & API (Restful-Booker)"


@pytest.fixture(scope="function")
def driver(request):
    """
    Fixture que crea una instancia limpia e independiente de Chrome WebDriver
    para cada caso de prueba UI (`scope="function"`).

    Garantiza aislamiento total entre pruebas: el estado o fallo de un test
    nunca afecta a los siguientes.
    """
    headless_cli = request.config.getoption("--headless")
    headless_env = os.getenv("HEADLESS", "false").lower() in ("1", "true", "yes")
    use_headless = headless_cli or headless_env

    chrome_options = Options()
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-infobars")
    chrome_options.add_argument("--disable-extensions")
    chrome_options.add_argument("--disable-notifications")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--guest")

    # Evitar popups del gestor de contraseñas / detección de filtración en Chrome
    chrome_options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )

    if use_headless:
        chrome_options.add_argument("--headless=new")
    else:
        chrome_options.add_argument("--start-maximized")

    logger.info(
        "Iniciando Chrome WebDriver para '%s' (headless=%s)",
        request.node.name,
        use_headless,
    )

    try:
        driver_instance = webdriver.Chrome(options=chrome_options)
    except Exception as exc:
        logger.warning(
            "Selenium Manager falló (%s); usando fallback con ChromeDriverManager.", exc
        )
        service = Service(ChromeDriverManager().install())
        driver_instance = webdriver.Chrome(service=service, options=chrome_options)

    yield driver_instance

    logger.info("Cerrando Chrome WebDriver para '%s'", request.node.name)
    driver_instance.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Hook ejecutado tras cada fase del test (`setup`, `call`, `teardown`).
    Si una prueba UI falla, toma automáticamente una captura de pantalla con
    nombre del test + fecha/hora y la incrusta en el reporte HTML.
    """
    outcome = yield
    report = outcome.get_result()

    if report.when in ("setup", "call") and report.failed:
        driver_instance = item.funcargs.get("driver")
        if driver_instance is not None:
            try:
                nombre_archivo, _, screenshot_b64 = tomar_captura_fallo(
                    driver_instance, item.name
                )
                report_extras = getattr(report, "extras", [])
                report_extras.append(
                    extras.png(screenshot_b64, name=f"Captura de fallo ({nombre_archivo})")
                )
                report.extras = report_extras
            except Exception as exc:
                logger.error(
                    "No se pudo tomar o adjuntar la captura de pantalla para '%s': %s",
                    item.name,
                    exc,
                )
