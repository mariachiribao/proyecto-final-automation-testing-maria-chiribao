"""
CartPage (Page Object de Carrito de Compras)
--------------------------------------------
Encapsula la visualización de artículos añadidos, eliminación de ítems y
transición hacia el proceso de checkout en SauceDemo.
"""

from typing import Dict, List

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Page Object correspondiente a `/cart.html`."""

    # Localizadores
    SECTION_TITLE = (By.CLASS_NAME, "title")
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    REMOVE_BUTTON = (By.CSS_SELECTOR, "button.cart_button")
    CHECKOUT_BUTTON = (By.ID, "checkout")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")

    def esperar_carga(self) -> "CartPage":
        """Espera a que la pantalla del carrito esté visible."""
        self.esperar_url_contiene("/cart.html")
        self.esperar_visible(self.SECTION_TITLE)
        self.logger.info("Página del carrito cargada correctamente.")
        return self

    def obtener_titulo_seccion(self) -> str:
        """Retorna el encabezado de la página del carrito ('Your Cart')."""
        return self.obtener_texto(self.SECTION_TITLE)

    def obtener_items(self) -> List[Dict[str, str]]:
        """Obtiene la lista de productos presentes actualmente en el carrito."""
        elementos = self.driver.find_elements(*self.CART_ITEMS)
        items = []
        for elem in elementos:
            items.append(
                {
                    "nombre": elem.find_element(*self.ITEM_NAME).text,
                    "precio": elem.find_element(*self.ITEM_PRICE).text,
                }
            )
        self.logger.info("Items encontrados en el carrito: %d", len(items))
        return items

    def remover_producto_por_nombre(self, nombre_producto: str) -> None:
        """Elimina del carrito el producto que coincide con `nombre_producto`."""
        self.logger.info("Removiendo producto del carrito: '%s'", nombre_producto)
        elementos = self.driver.find_elements(*self.CART_ITEMS)
        for elem in elementos:
            nombre = elem.find_element(*self.ITEM_NAME).text
            if nombre == nombre_producto:
                boton = elem.find_element(*self.REMOVE_BUTTON)
                self.driver.execute_script(
                    "arguments[0].scrollIntoView({block: 'center'});", boton
                )
                boton.click()
                self.logger.info("Producto '%s' removido del carrito.", nombre_producto)
                return
        raise ValueError(f"No se encontró '{nombre_producto}' en el carrito para remover.")

    def proceder_al_checkout(self) -> None:
        """Hace clic en el botón Checkout y espera la redirección a Step One."""
        self.logger.info("Iniciando proceso de Checkout.")
        self.hacer_clic(self.CHECKOUT_BUTTON)
        self.esperar_url_contiene("/checkout-step-one.html")
