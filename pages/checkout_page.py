"""
CheckoutPage (Page Object del Flujo de Checkout)
------------------------------------------------
Encapsula los tres pasos del checkout en SauceDemo:
1. Checkout: Your Information (`/checkout-step-one.html`)
2. Checkout: Overview (`/checkout-step-two.html`)
3. Checkout: Complete! (`/checkout-complete.html`)
"""

import re
from typing import Dict

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Page Object para el flujo completo de finalización de compra."""

    # Step 1: Información del comprador
    FIRST_NAME_INPUT = (By.ID, "first-name")
    LAST_NAME_INPUT = (By.ID, "last-name")
    POSTAL_CODE_INPUT = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")

    # Step 2: Resumen (Overview)
    SUMMARY_SUBTOTAL = (By.CLASS_NAME, "summary_subtotal_label")
    SUMMARY_TAX = (By.CLASS_NAME, "summary_tax_label")
    SUMMARY_TOTAL = (By.CLASS_NAME, "summary_total_label")
    FINISH_BUTTON = (By.ID, "finish")

    # Step 3: Confirmación (Complete)
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    COMPLETE_TEXT = (By.CLASS_NAME, "complete-text")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")

    def completar_datos_comprador(
        self, first_name: str, last_name: str, postal_code: str
    ) -> None:
        """Completa los campos del formulario de envío en Step One."""
        self.logger.info(
            "Completando datos de checkout -> Nombre: '%s', Apellido: '%s', CP: '%s'",
            first_name,
            last_name,
            postal_code,
        )
        self.escribir(self.FIRST_NAME_INPUT, first_name)
        self.escribir(self.LAST_NAME_INPUT, last_name)
        self.escribir(self.POSTAL_CODE_INPUT, postal_code)

    def hacer_clic_continuar(self) -> None:
        """Presiona el botón Continue en el paso 1 del checkout."""
        self.logger.info("Haciendo clic en 'Continue' en Checkout Step One.")
        self.hacer_clic(self.CONTINUE_BUTTON)

    def obtener_mensaje_error(self) -> str:
        """Obtiene el mensaje de validación cuando faltan campos obligatorios."""
        mensaje = self.obtener_texto(self.ERROR_MESSAGE)
        self.logger.info("Mensaje de error en Checkout: '%s'", mensaje)
        return mensaje

    def esperar_resumen(self) -> "CheckoutPage":
        """Espera la carga de la pantalla de resumen (`/checkout-step-two.html`)."""
        self.esperar_url_contiene("/checkout-step-two.html")
        self.esperar_visible(self.FINISH_BUTTON)
        self.logger.info("Pantalla de resumen de compra (Overview) cargada.")
        return self

    @staticmethod
    def _extraer_monto(texto: str) -> float:
        """Extrae el valor numérico decimal de cadenas como 'Item total: $29.99'."""
        match = re.search(r"(\d+\.\d+)", texto)
        if not match:
            raise ValueError(f"No se pudo extraer un monto numérico de: '{texto}'")
        return float(match.group(1))

    def obtener_resumen_totales(self) -> Dict[str, float]:
        """Retorna subtotal, impuestos y total mostrados en el resumen de compra."""
        subtotal = self._extraer_monto(self.obtener_texto(self.SUMMARY_SUBTOTAL))
        tax = self._extraer_monto(self.obtener_texto(self.SUMMARY_TAX))
        total = self._extraer_monto(self.obtener_texto(self.SUMMARY_TOTAL))
        resumen = {"subtotal": subtotal, "tax": tax, "total": total}
        self.logger.info("Totales en Overview: %s", resumen)
        return resumen

    def finalizar_compra(self) -> None:
        """Presiona Finish y espera la pantalla de confirmación de orden."""
        self.logger.info("Finalizando compra (clic en Finish).")
        self.hacer_clic(self.FINISH_BUTTON)
        self.esperar_url_contiene("/checkout-complete.html")
        self.esperar_visible(self.COMPLETE_HEADER)

    def obtener_mensaje_confirmacion(self) -> str:
        """Retorna el título de confirmación de orden ('Thank you for your order!')."""
        confirmacion = self.obtener_texto(self.COMPLETE_HEADER)
        self.logger.info("Mensaje de confirmación de compra: '%s'", confirmacion)
        return confirmacion
