"""
Pruebas de UI - Carrito de Compras
----------------------------------
Valida la adición de productos parametrizados desde `data/productos.csv`,
la persistencia en el carrito y la eliminación de ítems.
"""

import pytest

from pages.cart_page import CartPage
from utils.data_loader import cargar_csv
from utils.helpers import SECTION_TITLE_CART
from utils.logger import get_logger

logger = get_logger(__name__)

PRODUCTOS_CSV = cargar_csv("productos.csv")


@pytest.mark.ui
class TestCart:
    """Casos de prueba para la gestión del carrito de compras."""

    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "producto",
        PRODUCTOS_CSV,
        ids=[p["nombre"].lower().replace(" ", "_") for p in PRODUCTOS_CSV],
    )
    def test_agregar_producto_al_carrito(self, driver, authenticated_inventory, producto):
        """
        Agrega un producto leído desde CSV al carrito, valida el badge y confirma
        que el nombre y precio coincidan dentro de `/cart.html`.
        """
        inventory_page = authenticated_inventory
        resultado = inventory_page.agregar_producto_por_nombre(producto["nombre"])

        assert resultado["boton_texto"].lower() == "remove", (
            f"El botón debería cambiar a 'Remove', obtenido: '{resultado['boton_texto']}'"
        )
        assert resultado["precio"] == producto["precio"], (
            f"Precio en inventario '{resultado['precio']}' difiere del CSV '{producto['precio']}'"
        )
        assert inventory_page.obtener_contador_carrito() == 1, (
            "El badge del carrito debería indicar 1 producto."
        )

        inventory_page.ir_al_carrito()
        cart_page = CartPage(driver).esperar_carga()

        assert cart_page.obtener_titulo_seccion() == SECTION_TITLE_CART
        items = cart_page.obtener_items()
        assert len(items) == 1, f"Se esperaba 1 ítem en el carrito, se encontraron {len(items)}."
        assert items[0]["nombre"] == producto["nombre"]
        assert items[0]["precio"] == producto["precio"]

    def test_remover_producto_desde_carrito(self, driver, authenticated_inventory):
        """Valida que un producto agregado pueda eliminarse desde la pantalla del carrito."""
        producto_objetivo = PRODUCTOS_CSV[0]["nombre"]
        inventory_page = authenticated_inventory
        inventory_page.agregar_producto_por_nombre(producto_objetivo)
        inventory_page.ir_al_carrito()

        cart_page = CartPage(driver).esperar_carga()
        assert len(cart_page.obtener_items()) == 1

        cart_page.remover_producto_por_nombre(producto_objetivo)
        items_restantes = cart_page.obtener_items()
        logger.info("Items restantes tras eliminar '%s': %d", producto_objetivo, len(items_restantes))

        assert len(items_restantes) == 0, (
            f"El carrito debería quedar vacío, pero aún contiene: {items_restantes}"
        )
