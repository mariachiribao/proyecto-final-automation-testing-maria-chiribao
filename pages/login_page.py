"""
LoginPage (Page Object de Inicio de Sesión)
-------------------------------------------
Encapsula los localizadores y acciones de la página de autenticación de SauceDemo.
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utils.helpers import BASE_URL


class LoginPage(BasePage):
    """Page Object correspondiente a la pantalla de Login (`https://www.saucedemo.com/`)."""

    # Localizadores
    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    def cargar(self) -> "LoginPage":
        """Abre la página principal de login y espera que el formulario esté listo."""
        self.abrir(BASE_URL)
        self.esperar_visible(self.USERNAME_INPUT)
        return self

    def ingresar_usuario(self, username: str) -> None:
        """Escribe el nombre de usuario en el campo correspondiente."""
        self.logger.info("Ingresando usuario: '%s'", username or "<vacío>")
        self.escribir(self.USERNAME_INPUT, username)

    def ingresar_password(self, password: str) -> None:
        """Escribe la contraseña en el campo correspondiente (sin exponerla en logs)."""
        self.logger.info("Ingresando contraseña (%s)", "informada" if password else "vacía")
        self.escribir(self.PASSWORD_INPUT, password)

    def hacer_clic_login(self) -> None:
        """Presiona el botón de inicio de sesión."""
        self.logger.info("Haciendo clic en el botón Login")
        self.hacer_clic(self.LOGIN_BUTTON)

    def iniciar_sesion(self, username: str, password: str) -> None:
        """Ejecuta el flujo completo de ingreso de credenciales y envío del formulario."""
        self.ingresar_usuario(username)
        self.ingresar_password(password)
        self.hacer_clic_login()

    def obtener_mensaje_error(self) -> str:
        """Retorna el texto del mensaje de error desplegado tras un intento fallido."""
        mensaje = self.obtener_texto(self.ERROR_MESSAGE)
        self.logger.info("Mensaje de error visualizado en Login: '%s'", mensaje)
        return mensaje

    def esta_en_pagina_login(self) -> bool:
        """Verifica si el botón de Login se encuentra visible en pantalla."""
        return self.es_visible(self.LOGIN_BUTTON)
