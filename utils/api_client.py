"""
Cliente HTTP para la API Pública Restful-Booker
-----------------------------------------------
Encapsula las peticiones REST con `requests.Session`, reintentos automáticos
ante fallos transitorios de red o servidor (5xx) y registro detallado en el
sistema de logging.
"""

from typing import Any, Dict, Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from utils.helpers import API_BASE_URL
from utils.logger import get_logger

logger = get_logger(__name__)


class RestfulBookerClient:
    """Cliente REST reutilizable para interactuar con Restful-Booker."""

    def __init__(self, base_url: str = API_BASE_URL, timeout: int = 30):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
        )

        # Reintentos ante fallos transitorios de red o errores 5xx del servicio público
        retry_strategy = Retry(
            total=3,
            connect=3,
            read=3,
            backoff_factor=0.5,
            status_forcelist=[500, 502, 503, 504],
            allowed_methods=["GET", "POST", "PUT", "DELETE"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """Ejecuta una petición HTTP registrando método, URL, status y tiempo."""
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)
        logger.info("API %s %s", method, url)
        response = self.session.request(method=method, url=url, **kwargs)
        logger.info(
            "API Respuesta %s %s -> HTTP %s (%.2fs)",
            method,
            endpoint,
            response.status_code,
            response.elapsed.total_seconds(),
        )
        return response

    def ping(self) -> requests.Response:
        """Verifica la disponibilidad del servicio (`GET /ping`)."""
        return self._request("GET", "/ping")

    def crear_token(self, username: str, password: str) -> requests.Response:
        """Genera un token de autenticación (`POST /auth`)."""
        return self._request(
            "POST", "/auth", json={"username": username, "password": password}
        )

    def listar_reservas(self, params: Optional[Dict[str, Any]] = None) -> requests.Response:
        """Obtiene el listado de IDs de reservas (`GET /booking`)."""
        return self._request("GET", "/booking", params=params)

    def obtener_reserva(self, booking_id: int) -> requests.Response:
        """Obtiene el detalle de una reserva por ID (`GET /booking/{id}`)."""
        return self._request("GET", f"/booking/{booking_id}")

    def crear_reserva(self, payload: Dict[str, Any]) -> requests.Response:
        """Crea una nueva reserva (`POST /booking`)."""
        return self._request("POST", "/booking", json=payload)

    def actualizar_reserva(
        self, booking_id: int, payload: Dict[str, Any], token: Optional[str] = None
    ) -> requests.Response:
        """Actualiza completamente una reserva existente (`PUT /booking/{id}`)."""
        headers = {"Cookie": f"token={token}"} if token else {}
        return self._request("PUT", f"/booking/{booking_id}", json=payload, headers=headers)

    def eliminar_reserva(
        self, booking_id: int, token: Optional[str] = None
    ) -> requests.Response:
        """Elimina una reserva por ID (`DELETE /booking/{id}`)."""
        headers = {"Cookie": f"token={token}"} if token else {}
        return self._request("DELETE", f"/booking/{booking_id}", headers=headers)

    def cerrar(self) -> None:
        """Cierra la sesión HTTP subyacente."""
        self.session.close()
