"""
InventoryPage (Page Object de Catálogo de Productos)
----------------------------------------------------
Encapsula las acciones sobre la pantalla de inventario de SauceDemo:
listado de productos, ordenamiento, adición/eliminación del carrito,
navegación al carrito y cierre de sesión.
"""

from typing import Dict, List

from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select, WebDriverWait

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Page Object correspondiente a `/inventory.html`."""

    # Localizadores
    SECTION_TITLE = (By.CLASS_NAME, "title")
    INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
    ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
    ITEM_BUTTON = (By.CSS_SELECTOR, "button.btn_inventory")

    BURGER_MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    SORT_SELECT = (By.CLASS_NAME, "product_sort_container")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

    def esperar_carga(self) -> "InventoryPage":
        """Espera a que la URL de inventario y el listado de productos estén visibles."""
        self.esperar_url_contiene("/inventory.html")
        self.esperar_visible(self.SECTION_TITLE)
        self.esperar_visible(self.INVENTORY_ITEMS)
        self.logger.info("Página de inventario cargada correctamente.")
        return self

    def obtener_titulo_seccion(self) -> str:
        """Retorna el encabezado principal de la sección (ej. 'Products')."""
        return self.obtener_texto(self.SECTION_TITLE)

    def obtener_lista_productos(self) -> List[Dict[str, object]]:
        """
        Devuelve todos los productos visibles en el catálogo con su nombre,
        precio en texto y precio numérico en formato float.
        """
        self.esperar_visible(self.INVENTORY_ITEMS)
        tarjetas = self.driver.find_elements(*self.INVENTORY_ITEMS)
        productos = []
        for tarjeta in tarjetas:
            nombre = tarjeta.find_element(*self.ITEM_NAME).text
            precio_texto = tarjeta.find_element(*self.ITEM_PRICE).text
            precio_float = float(precio_texto.replace("$", "").strip())
            productos.append(
                {
                    "nombre": nombre,
                    "precio": precio_texto,
                    "precio_float": precio_float,
                }
            )
        self.logger.info("Se obtuvieron %d productos del catálogo.", len(productos))
        return productos

    def obtener_datos_primer_producto(self) -> Dict[str, object]:
        """Retorna el diccionario con los datos del primer producto del inventario."""
        productos = self.obtener_lista_productos()
        if not productos:
            raise ValueError("No se encontraron productos visibles en el inventario.")
        return productos[0]

    def elementos_principales_visibles(self) -> Dict[str, bool]:
        """Verifica la visibilidad de menú lateral, selector de orden y carrito."""
        estado = {
            "menu": self.es_visible(self.BURGER_MENU_BUTTON),
            "filtro": self.es_visible(self.SORT_SELECT),
            "carrito": self.es_visible(self.CART_LINK),
        }
        self.logger.info("Visibilidad de elementos UI principales: %s", estado)
        return estado

    def ordenar_por(self, valor_opcion: str) -> None:
        """
        Selecciona un criterio de ordenamiento en el catálogo.
        Valores válidos en SauceDemo: 'az', 'za', 'lohi', 'hilo'.
        """
        self.logger.info("Ordenando catálogo por criterio: '%s'", valor_opcion)
        dropdown = self.esperar_visible(self.SORT_SELECT)
        Select(dropdown).select_by_value(valor_opcion)

    def _buscar_tarjeta_por_nombre(self, nombre_producto: str):
        """Localiza el contenedor WebElement de un producto por su nombre exacto."""
        tarjetas = self.driver.find_elements(*self.INVENTORY_ITEMS)
        for tarjeta in tarjetas:
            nombre = tarjeta.find_element(*self.ITEM_NAME).text
            if nombre == nombre_producto:
                return tarjeta
        return None

    def agregar_producto_por_nombre(self, nombre_producto: str) -> Dict[str, str]:
        """
        Agrega al carrito el producto indicado por nombre y espera explícitamente
        a que el botón cambie su estado a 'Remove'.
        """
        self.logger.info("Agregando producto al carrito: '%s'", nombre_producto)
        self.esperar_visible(self.INVENTORY_ITEMS)
        tarjeta = self._buscar_tarjeta_por_nombre(nombre_producto)
        if tarjeta is None:
            raise ValueError(f"Producto no encontrado en el inventario: '{nombre_producto}'")

        precio = tarjeta.find_element(*self.ITEM_PRICE).text
        boton = tarjeta.find_element(*self.ITEM_BUTTON)
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)

        if boton.text.lower() != "remove":
            try:
                boton.click()
            except Exception:
                self.driver.execute_script("arguments[0].click();", boton)

        wait = WebDriverWait(
            self.driver,
            self.timeout,
            ignored_exceptions=(StaleElementReferenceException, NoSuchElementException),
        )

        def _boton_es_remove(driver):
            card = self._buscar_tarjeta_por_nombre(nombre_producto)
            if card is None:
                return False
            btn = card.find_element(*self.ITEM_BUTTON)
            if btn.text.lower() == "remove":
                return btn
            driver.execute_script("arguments[0].click();", btn)
            return False

        boton_actualizado = wait.until(_boton_es_remove)
        self.logger.info(
            "Producto '%s' (%s) agregado. Texto del botón: '%s'",
            nombre_producto,
            precio,
            boton_actualizado.text,
        )
        return {
            "nombre": nombre_producto,
            "precio": precio,
            "boton_texto": boton_actualizado.text,
        }

    def obtener_contador_carrito(self) -> int:
        """Retorna la cantidad numérica mostrada en la insignia del carrito (0 si está vacío)."""
        badges = self.driver.find_elements(*self.CART_BADGE)
        if badges:
            return int(badges[0].text.strip())
        return 0

    def ir_al_carrito(self) -> None:
        """Navega hacia la pantalla del carrito de compras (`/cart.html`)."""
        self.logger.info("Navegando al carrito de compras.")
        self.hacer_clic(self.CART_LINK)
        self.esperar_url_contiene("/cart.html")

    def cerrar_sesion(self) -> None:
        """Abre el menú lateral y hace clic en Logout."""
        self.logger.info("Cerrando sesión desde el menú hamburguesa.")
        self.hacer_clic(self.BURGER_MENU_BUTTON)
        self.hacer_clic(self.LOGOUT_LINK)
