"""
BasePage (Clase Base del Patrón Page Object Model)
--------------------------------------------------
Centraliza las interacciones genéricas con Selenium WebDriver, esperas
explícitas y logging común para que todas las páginas hereden un
comportamiento consistente y sin esperas estáticas.
"""

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.logger import get_logger


class BasePage:
    """Clase padre para todos los Page Objects del sitio SauceDemo."""

    def __init__(self, driver, timeout: int = 10):
        self.driver = driver
        self.timeout = timeout
        self.wait = WebDriverWait(driver, timeout)
        self.logger = get_logger(self.__class__.__name__)

    def abrir(self, url: str) -> None:
        """Navega hacia la URL especificada."""
        self.logger.info("Navegando a URL: %s", url)
        self.driver.get(url)

    def esperar_visible(self, locator, timeout: int = None):
        """Espera explícitamente hasta que el elemento esté visible en el DOM."""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.visibility_of_element_located(locator))

    def esperar_clickeable(self, locator, timeout: int = None):
        """Espera explícitamente hasta que el elemento sea interactuable."""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.element_to_be_clickable(locator))

    def esperar_url_contiene(self, fragmento: str, timeout: int = None) -> bool:
        """Espera explícitamente hasta que la URL actual contenga `fragmento`."""
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.url_contains(fragmento))

    def escribir(self, locator, texto: str) -> None:
        """Limpia un campo de texto e ingresa el valor indicado."""
        elemento = self.esperar_visible(locator)
        elemento.clear()
        if texto:
            elemento.send_keys(texto)

    def hacer_clic(self, locator) -> None:
        """Desplaza el elemento al centro de la pantalla y ejecuta clic seguro."""
        elemento = self.esperar_clickeable(locator)
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});", elemento
        )
        try:
            elemento.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", elemento)

    def obtener_texto(self, locator) -> str:
        """Obtiene el texto visible de un elemento tras esperar su visibilidad."""
        return self.esperar_visible(locator).text

    def es_visible(self, locator, timeout: int = 5) -> bool:
        """Indica si un elemento es visible dentro del tiempo límite sin lanzar excepción."""
        try:
            self.esperar_visible(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def obtener_url_actual(self) -> str:
        """Retorna la URL actual del navegador."""
        return self.driver.current_url

    def obtener_titulo_pagina(self) -> str:
        """Retorna el título de la pestaña actual del navegador."""
        return self.driver.title
