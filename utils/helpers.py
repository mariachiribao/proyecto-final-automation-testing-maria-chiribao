"""
Módulo de Funciones Auxiliares y Localizadores (Helpers)
-------------------------------------------------------
Este archivo contiene las constantes, localizadores de elementos web,
esperas explícitas y funciones reutilizables para automatizar los flujos de
SauceDemo con Selenium WebDriver.
"""

import os
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ==============================================================================
# CONSTANTES DE CONFIGURACIÓN Y CREDENCIALES
# ==============================================================================
BASE_URL = "https://www.saucedemo.com/"
INVENTORY_URL = "https://www.saucedemo.com/inventory.html"
CART_URL = "https://www.saucedemo.com/cart.html"

DEFAULT_USER = "standard_user"
DEFAULT_PASSWORD = "secret_sauce"

PAGE_TITLE_EXPECTED = "Swag Labs"
SECTION_TITLE_EXPECTED = "Products"


# ==============================================================================
# ESTRATEGIAS DE LOCALIZACIÓN (LOCATORS)
# ==============================================================================
# Login Page
LOCATOR_USERNAME_INPUT = (By.ID, "user-name")
LOCATOR_PASSWORD_INPUT = (By.ID, "password")
LOCATOR_LOGIN_BUTTON = (By.ID, "login-button")
LOCATOR_ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

# Inventory Page (Catálogo de productos)
LOCATOR_SECTION_TITLE = (By.CLASS_NAME, "title")
LOCATOR_INVENTORY_ITEMS = (By.CLASS_NAME, "inventory_item")
LOCATOR_ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
LOCATOR_ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")
LOCATOR_ITEM_ADD_BUTTON = (By.CSS_SELECTOR, "button.btn_inventory")

# Elementos de la interfaz (Inventario)
LOCATOR_BURGER_MENU_BUTTON = (By.ID, "react-burger-menu-btn")
LOCATOR_SORT_CONTAINER = (By.CLASS_NAME, "product_sort_container")
LOCATOR_CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
LOCATOR_CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")

# Cart Page (Carrito de compras)
LOCATOR_CART_ITEMS = (By.CLASS_NAME, "cart_item")
LOCATOR_CART_ITEM_NAME = (By.CLASS_NAME, "inventory_item_name")
LOCATOR_CART_ITEM_PRICE = (By.CLASS_NAME, "inventory_item_price")


# ==============================================================================
# FUNCIONES AUXILIARES DE ESPERAS EXPLÍCITAS (EXPLICIT WAITS)
# ==============================================================================
def esperar_elemento_visible(driver, locator, timeout=10):
    """
    Espera de forma explícita hasta que un elemento esté presente en el DOM y visible.
    
    :param driver: Instancia activa de Selenium WebDriver.
    :param locator: Tupla con la estrategia (By.*, selector).
    :param timeout: Tiempo máximo de espera en segundos.
    :return: WebElement una vez visible.
    """
    return WebDriverWait(driver, timeout).until(
        EC.visibility_of_element_located(locator)
    )


def esperar_elemento_clickeable(driver, locator, timeout=10):
    """
    Espera de forma explícita hasta que un elemento sea interactuable (clickable).
    
    :param driver: Instancia activa de Selenium WebDriver.
    :param locator: Tupla con la estrategia (By.*, selector).
    :param timeout: Tiempo máximo de espera en segundos.
    :return: WebElement listo para hacer click.
    """
    return WebDriverWait(driver, timeout).until(
        EC.element_to_be_clickable(locator)
    )


def esperar_url_contiene(driver, fragmento_url, timeout=10):
    """
    Espera explícitamente a que la URL actual contenga un fragmento esperado.
    
    :param driver: Instancia activa de Selenium WebDriver.
    :param fragmento_url: Texto que debe formar parte de la URL.
    :param timeout: Tiempo máximo de espera en segundos.
    :return: True cuando la condición se cumple.
    """
    return WebDriverWait(driver, timeout).until(
        EC.url_contains(fragmento_url)
    )


# ==============================================================================
# FUNCIONES DE FLUJO Y NEGOCIO (HELPERS)
# ==============================================================================
def realizar_login(driver, username=DEFAULT_USER, password=DEFAULT_PASSWORD):
    """
    Automatiza el inicio de sesión en SauceDemo con esperas explícitas.
    
    1. Navega a la URL base de SauceDemo.
    2. Ingresa el nombre de usuario y contraseña en sus respectivos campos.
    3. Hace clic en el botón de login.
    4. Espera explícitamente la redirección a /inventory.html.
    """
    driver.get(BASE_URL)
    
    # Localizar e interactuar con los campos de entrada
    user_field = esperar_elemento_visible(driver, LOCATOR_USERNAME_INPUT)
    user_field.clear()
    user_field.send_keys(username)
    
    pass_field = esperar_elemento_visible(driver, LOCATOR_PASSWORD_INPUT)
    pass_field.clear()
    pass_field.send_keys(password)
    
    # Hacer clic en el botón de login
    login_btn = esperar_elemento_clickeable(driver, LOCATOR_LOGIN_BUTTON)
    login_btn.click()
    
    # Espera explícita a la redirección
    esperar_url_contiene(driver, "/inventory.html")


def obtener_productos_visibles(driver):
    """
    Retorna la lista de todos los elementos de producto visibles en la página.
    """
    esperar_elemento_visible(driver, LOCATOR_INVENTORY_ITEMS)
    return driver.find_elements(*LOCATOR_INVENTORY_ITEMS)


def obtener_datos_primer_producto(driver):
    """
    Localiza y extrae los datos del primer producto del catálogo.
    
    :return: Diccionario con 'nombre', 'precio' y el 'webelement_boton'.
    """
    items = obtener_productos_visibles(driver)
    if not items:
        raise ValueError("No se encontraron productos en el inventario.")
    
    primer_item = items[0]
    nombre = primer_item.find_element(*LOCATOR_ITEM_NAME).text
    precio = primer_item.find_element(*LOCATOR_ITEM_PRICE).text
    boton = primer_item.find_element(*LOCATOR_ITEM_ADD_BUTTON)
    
    return {
        "nombre": nombre,
        "precio": precio,
        "boton": boton,
        "elemento": primer_item
    }


def agregar_primer_producto_al_carrito(driver):
    """
    Hace clic en el botón 'Add to cart' del primer producto del inventario,
    espera explícitamente a que el botón cambie su estado a 'Remove' para evitar
    referencias obsoletas (StaleElementReference), y retorna la información del producto.
    
    :return: Diccionario con 'nombre', 'precio' y 'boton_texto'.
    """
    datos = obtener_datos_primer_producto(driver)
    nombre = datos["nombre"]
    precio = datos["precio"]
    boton = datos["boton"]
    
    # Asegurar visibilidad del botón en el viewport
    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
    
    # Si aún no ha sido agregado, hacer clic
    if boton.text.lower() != "remove":
        try:
            boton.click()
        except Exception:
            driver.execute_script("arguments[0].click();", boton)
    
    # Esperar de forma explícita la actualización del DOM con reintento si es necesario
    wait = WebDriverWait(
        driver, 10, ignored_exceptions=(StaleElementReferenceException, NoSuchElementException, IndexError)
    )
    
    def _verificar_boton_remove(d):
        items = d.find_elements(*LOCATOR_INVENTORY_ITEMS)
        if not items:
            return False
        btn = items[0].find_element(*LOCATOR_ITEM_ADD_BUTTON)
        if btn.text.lower() == "remove":
            return btn
        # Reintento si por algún motivo no se procesó el evento de click
        d.execute_script("arguments[0].click();", btn)
        return False

    boton_actualizado = wait.until(_verificar_boton_remove)
    
    return {
        "nombre": nombre,
        "precio": precio,
        "boton_texto": boton_actualizado.text
    }


def obtener_contador_carrito(driver):
    """
    Retorna el valor numérico (en texto) mostrado en la insignia/badge del carrito.
    Si la insignia no está visible (carrito vacío), retorna '0'.
    """
    badges = driver.find_elements(*LOCATOR_CART_BADGE)
    if badges:
        return badges[0].text
    return "0"


def navegar_al_carrito(driver):
    """
    Hace clic en el enlace/icono del carrito y espera la carga de /cart.html.
    """
    cart_link = esperar_elemento_clickeable(driver, LOCATOR_CART_LINK)
    cart_link.click()
    esperar_url_contiene(driver, "/cart.html")


def obtener_items_del_carrito(driver):
    """
    Obtiene la lista de productos presentes dentro de la página del carrito.
    
    :return: Lista de diccionarios con 'nombre' y 'precio' de cada artículo.
    """
    cart_elements = driver.find_elements(*LOCATOR_CART_ITEMS)
    items_carrito = []
    for elem in cart_elements:
        nombre = elem.find_element(*LOCATOR_CART_ITEM_NAME).text
        precio = elem.find_element(*LOCATOR_CART_ITEM_PRICE).text
        items_carrito.append({
            "nombre": nombre,
            "precio": precio
        })
    return items_carrito


# ==============================================================================
# GESTIÓN DE EVIDENCIAS (SCREENSHOTS)
# ==============================================================================
SCREENSHOTS_DIR = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "reports", "screenshots"
)


def tomar_captura(driver, nombre_archivo):
    """
    Guarda una captura de pantalla del estado actual del navegador como evidencia visual.
    Crea automáticamente el directorio reports/screenshots/ si no existe.

    :param driver: Instancia activa de Selenium WebDriver.
    :param nombre_archivo: Nombre del archivo de imagen (ej. '01_login_exitoso.png').
    :return: Ruta absoluta de la captura guardada.
    """
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
    if not nombre_archivo.endswith(".png"):
        nombre_archivo += ".png"
    ruta_completa = os.path.join(SCREENSHOTS_DIR, nombre_archivo)
    driver.save_screenshot(ruta_completa)
    print(f"\n[EVIDENCIA] Captura guardada: {ruta_completa}")
    return ruta_completa