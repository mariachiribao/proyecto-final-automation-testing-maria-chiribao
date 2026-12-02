"""
Fixtures específicos para la suite de pruebas UI (SauceDemo)
------------------------------------------------------------
Provee una sesión autenticada fresca por test apoyándose en la fixture
`driver` (scope="function") y los datos externos de `data/login_data.json`.
"""

import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.data_loader import cargar_json


@pytest.fixture(scope="function")
def authenticated_inventory(driver) -> InventoryPage:
    """Inicia sesión con el usuario estándar válido y retorna InventoryPage lista."""
    credenciales = cargar_json("login_data.json")["valid_users"][0]
    login_page = LoginPage(driver).cargar()
    login_page.iniciar_sesion(credenciales["username"], credenciales["password"])
    return InventoryPage(driver).esperar_carga()
