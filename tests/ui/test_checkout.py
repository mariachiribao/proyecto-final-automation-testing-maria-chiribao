"""
Pruebas de UI - Flujo de Checkout (E2E y Escenarios Negativos)
--------------------------------------------------------------
Cubre el proceso completo de compra desde el inventario hasta la pantalla
de confirmación, además de validar errores cuando faltan datos obligatorios.
Todos los datos se cargan desde `data/checkout_data.json`.
"""

import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from utils.data_loader import cargar_json
from utils.logger import get_logger

logger = get_logger(__name__)

CHECKOUT_DATA = cargar_json("checkout_data.json")


@pytest.mark.ui
class TestCheckout:
    """Casos de prueba para el flujo completo de Checkout en SauceDemo."""

    @pytest.mark.e2e
    @pytest.mark.smoke
    def test_checkout_flujo_completo_e2e(self, driver, authenticated_inventory):
        """
        Flujo E2E completo:
        Login -> Agregar producto -> Carrito -> Datos de envío ->
        Validar totales en Overview -> Finalizar y confirmar orden.
        """
        datos = CHECKOUT_DATA["valid_checkout"]
        inventory_page = authenticated_inventory

        # 1. Agregar producto e ir al carrito
        inventory_page.agregar_producto_por_nombre(datos["product_name"])
        inventory_page.ir_al_carrito()

        # 2. Verificar carrito e iniciar checkout
        cart_page = CartPage(driver).esperar_carga()
        items = cart_page.obtener_items()
        assert len(items) == 1
        assert items[0]["nombre"] == datos["product_name"]
        cart_page.proceder_al_checkout()

        # 3. Completar datos del comprador
        checkout_page = CheckoutPage(driver)
        checkout_page.completar_datos_comprador(
            datos["first_name"], datos["last_name"], datos["postal_code"]
        )
        checkout_page.hacer_clic_continuar()

        # 4. Validar resumen de totales (subtotal + tax == total)
        checkout_page.esperar_resumen()
        totales = checkout_page.obtener_resumen_totales()
        precio_esperado = float(datos["expected_price"].replace("$", ""))

        assert totales["subtotal"] == pytest.approx(precio_esperado, abs=0.01), (
            f"Subtotal esperado {precio_esperado}, obtenido {totales['subtotal']}"
        )
        assert totales["total"] == pytest.approx(
            totales["subtotal"] + totales["tax"], abs=0.01
        ), f"El total ({totales['total']}) no coincide con subtotal + impuesto."

        # 5. Finalizar compra y validar confirmación
        checkout_page.finalizar_compra()
        mensaje = checkout_page.obtener_mensaje_confirmacion()
        assert mensaje == datos["expected_confirmation"], (
            f"Confirmación esperada '{datos['expected_confirmation']}', obtenida '{mensaje}'"
        )

    @pytest.mark.negative
    @pytest.mark.parametrize(
        "caso",
        CHECKOUT_DATA["invalid_checkout"],
        ids=[c["id"] for c in CHECKOUT_DATA["invalid_checkout"]],
    )
    def test_checkout_campos_obligatorios_negativo(
        self, driver, authenticated_inventory, caso
    ):
        """Verifica validaciones del formulario cuando faltan campos obligatorios."""
        producto = CHECKOUT_DATA["valid_checkout"]["product_name"]
        inventory_page = authenticated_inventory
        inventory_page.agregar_producto_por_nombre(producto)
        inventory_page.ir_al_carrito()

        cart_page = CartPage(driver).esperar_carga()
        cart_page.proceder_al_checkout()

        checkout_page = CheckoutPage(driver)
        checkout_page.completar_datos_comprador(
            caso["first_name"], caso["last_name"], caso["postal_code"]
        )
        checkout_page.hacer_clic_continuar()

        error_mostrado = checkout_page.obtener_mensaje_error()
        logger.info("Error validado en checkout (%s): %s", caso["id"], error_mostrado)
        assert caso["expected_error"] in error_mostrado, (
            f"Se esperaba '{caso['expected_error']}', pero se mostró '{error_mostrado}'"
        )
        assert "/checkout-step-one.html" in checkout_page.obtener_url_actual()
