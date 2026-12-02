"""
Pruebas de UI - Inventario, Ordenamiento y Cierre de Sesión
-----------------------------------------------------------
Valida la integridad del catálogo de productos, los controles principales
de la interfaz, el ordenamiento por precio/nombre y el flujo de logout.
"""

import pytest

from pages.login_page import LoginPage
from utils.helpers import PAGE_TITLE_EXPECTED, SECTION_TITLE_INVENTORY
from utils.logger import get_logger

logger = get_logger(__name__)


@pytest.mark.ui
class TestInventory:
    """Casos de prueba para la navegación e interacción en el catálogo."""

    @pytest.mark.smoke
    def test_navegacion_catalogo_y_elementos_ui(self, authenticated_inventory):
        """Verifica carga del catálogo, primer producto y elementos clave de la UI."""
        inventory_page = authenticated_inventory

        assert inventory_page.obtener_titulo_pagina() == PAGE_TITLE_EXPECTED
        assert inventory_page.obtener_titulo_seccion() == SECTION_TITLE_INVENTORY

        productos = inventory_page.obtener_lista_productos()
        assert len(productos) > 0, "El catálogo debe mostrar al menos un producto visible."

        primer_producto = productos[0]
        assert primer_producto["nombre"], "El nombre del primer producto no debe estar vacío."
        assert primer_producto["precio"].startswith("$"), (
            f"Formato de precio inesperado: {primer_producto['precio']}"
        )
        logger.info(
            "Primer producto verificado: %s (%s)",
            primer_producto["nombre"],
            primer_producto["precio"],
        )

        elementos_ui = inventory_page.elementos_principales_visibles()
        assert elementos_ui["menu"], "El botón de menú hamburguesa debe ser visible."
        assert elementos_ui["filtro"], "El selector de ordenamiento debe ser visible."
        assert elementos_ui["carrito"], "El enlace del carrito debe ser visible."

    @pytest.mark.parametrize(
        "criterio,campo,reverso",
        [
            ("lohi", "precio_float", False),
            ("hilo", "precio_float", True),
            ("za", "nombre", True),
        ],
        ids=["precio_ascendente", "precio_descendente", "nombre_z_a"],
    )
    def test_ordenamiento_productos(self, authenticated_inventory, criterio, campo, reverso):
        """Verifica que el selector de ordenamiento ordene correctamente el catálogo."""
        inventory_page = authenticated_inventory
        inventory_page.ordenar_por(criterio)

        productos = inventory_page.obtener_lista_productos()
        valores_obtenidos = [p[campo] for p in productos]
        valores_esperados = sorted(valores_obtenidos, reverse=reverso)

        assert valores_obtenidos == valores_esperados, (
            f"Ordenamiento '{criterio}' incorrecto. "
            f"Obtenido: {valores_obtenidos} | Esperado: {valores_esperados}"
        )

    def test_logout_exitoso(self, driver, authenticated_inventory):
        """Valida que cerrar sesión desde el menú lateral retorne a la pantalla de Login."""
        authenticated_inventory.cerrar_sesion()
        login_page = LoginPage(driver)

        assert login_page.esta_en_pagina_login(), (
            "Tras cerrar sesión debe mostrarse nuevamente el formulario de Login."
        )
        assert "/inventory.html" not in login_page.obtener_url_actual()
