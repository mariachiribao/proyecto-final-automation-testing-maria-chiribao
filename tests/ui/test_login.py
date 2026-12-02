"""
Pruebas de UI - Autenticación (Login)
-------------------------------------
Valida tanto el inicio de sesión exitoso como escenarios negativos
parametrizados desde el archivo externo `data/login_data.json`.
"""

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.data_loader import cargar_json
from utils.helpers import PAGE_TITLE_EXPECTED, SECTION_TITLE_INVENTORY
from utils.logger import get_logger

logger = get_logger(__name__)

LOGIN_DATA = cargar_json("login_data.json")


@pytest.mark.ui
class TestLogin:
    """Casos de prueba para la pantalla de inicio de sesión de SauceDemo."""

    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "credenciales",
        LOGIN_DATA["valid_users"],
        ids=[u["id"] for u in LOGIN_DATA["valid_users"]],
    )
    def test_login_exitoso(self, driver, credenciales):
        """Verifica acceso exitoso con credenciales válidas y redirección a inventario."""
        logger.info("Iniciando test_login_exitoso con usuario '%s'", credenciales["username"])
        login_page = LoginPage(driver).cargar()
        login_page.iniciar_sesion(credenciales["username"], credenciales["password"])

        inventory_page = InventoryPage(driver).esperar_carga()

        assert "/inventory.html" in inventory_page.obtener_url_actual(), (
            f"Se esperaba redirección a /inventory.html, URL actual: {inventory_page.obtener_url_actual()}"
        )
        assert inventory_page.obtener_titulo_pagina() == PAGE_TITLE_EXPECTED, (
            f"Título esperado '{PAGE_TITLE_EXPECTED}', obtenido '{inventory_page.obtener_titulo_pagina()}'"
        )
        assert inventory_page.obtener_titulo_seccion() == SECTION_TITLE_INVENTORY, (
            f"Encabezado esperado '{SECTION_TITLE_INVENTORY}', obtenido '{inventory_page.obtener_titulo_seccion()}'"
        )

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "caso",
        LOGIN_DATA["invalid_users"],
        ids=[u["id"] for u in LOGIN_DATA["invalid_users"]],
    )
    def test_login_credenciales_invalidas(self, driver, caso):
        """Valida los mensajes de error en escenarios negativos de login."""
        logger.info("Ejecutando escenario negativo de login: %s", caso["id"])
        login_page = LoginPage(driver).cargar()
        login_page.iniciar_sesion(caso["username"], caso["password"])

        mensaje_error = login_page.obtener_mensaje_error()
        assert caso["expected_error"] in mensaje_error, (
            f"Se esperaba el texto '{caso['expected_error']}' en el error, "
            f"pero se obtuvo: '{mensaje_error}'"
        )
        assert "/inventory.html" not in login_page.obtener_url_actual(), (
            "Un intento de login inválido no debería redirigir al inventario."
        )
