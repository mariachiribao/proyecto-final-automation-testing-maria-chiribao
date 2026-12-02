"""
Fixtures específicos para la suite de pruebas de API (Restful-Booker)
---------------------------------------------------------------------
Provee un cliente HTTP independiente por test y generación de token
de autenticación para operaciones protegidas (`PUT`, `DELETE`).
"""

import pytest

from utils.api_client import RestfulBookerClient
from utils.data_loader import cargar_json


@pytest.fixture(scope="function")
def api_client() -> RestfulBookerClient:
    """Entrega una instancia limpia de RestfulBookerClient para cada test."""
    client = RestfulBookerClient()
    yield client
    client.cerrar()


@pytest.fixture(scope="function")
def auth_token(api_client: RestfulBookerClient) -> str:
    """Obtiene un token válido mediante `POST /auth` para pruebas autenticadas."""
    creds = cargar_json("api_bookings.json")["auth"]
    response = api_client.crear_token(creds["username"], creds["password"])
    assert response.status_code == 200, (
        f"No se pudo obtener token de autenticación. HTTP {response.status_code}: {response.text}"
    )
    body = response.json()
    assert "token" in body and body["token"], f"Respuesta sin token: {body}"
    return body["token"]
