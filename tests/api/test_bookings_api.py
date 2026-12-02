"""
Pruebas de API REST - Restful-Booker (`requests`)
-------------------------------------------------
Cubre operaciones GET, POST, PUT y DELETE, validación de códigos de estado
HTTP, verificación de estructura y contenido JSON, escenarios negativos
(404 y 403) y un flujo completo de encadenamiento de peticiones (Opcional).
"""

import pytest

from utils.data_loader import cargar_json
from utils.logger import get_logger

logger = get_logger(__name__)

API_DATA = cargar_json("api_bookings.json")


def _validar_estructura_reserva(booking: dict) -> None:
    """Valida que un objeto JSON de reserva posea las claves y tipos esperados."""
    claves_esperadas = {
        "firstname": str,
        "lastname": str,
        "totalprice": int,
        "depositpaid": bool,
        "bookingdates": dict,
    }
    for clave, tipo in claves_esperadas.items():
        assert clave in booking, f"Falta la clave obligatoria '{clave}' en la respuesta JSON."
        assert isinstance(booking[clave], tipo), (
            f"La clave '{clave}' debería ser {tipo.__name__}, recibido {type(booking[clave]).__name__}."
        )
    assert "checkin" in booking["bookingdates"] and "checkout" in booking["bookingdates"], (
        f"'bookingdates' incompleto: {booking['bookingdates']}"
    )


@pytest.mark.api
class TestRestfulBookerAPI:
    """Suite de pruebas automatizadas sobre la API pública Restful-Booker."""

    @pytest.mark.smoke
    def test_get_listar_reservas(self, api_client):
        """GET /booking: valida estado 200, tipo lista y estructura de cada elemento."""
        response = api_client.listar_reservas()

        assert response.status_code == 200, (
            f"Se esperaba HTTP 200, recibido {response.status_code}"
        )
        data = response.json()
        assert isinstance(data, list), "La respuesta de /booking debe ser una lista JSON."
        assert len(data) > 0, "El listado de reservas no debería estar vacío."
        assert "bookingid" in data[0] and isinstance(data[0]["bookingid"], int), (
            f"Estructura inesperada en el primer elemento: {data[0]}"
        )
        logger.info("Se recibieron %d reservas activas en la API.", len(data))

    @pytest.mark.smoke
    @pytest.mark.parametrize(
        "caso",
        API_DATA["create_bookings"],
        ids=[c["id"] for c in API_DATA["create_bookings"]],
    )
    def test_post_crear_reserva(self, api_client, auth_token, caso):
        """
        POST /booking: crea una reserva con datos desde `data/api_bookings.json`,
        valida HTTP 200, estructura JSON y coincidencia exacta de campos.
        """
        payload = caso["payload"]
        response = api_client.crear_reserva(payload)

        assert response.status_code == 200, (
            f"Se esperaba HTTP 200 al crear reserva, recibido {response.status_code}: {response.text}"
        )
        body = response.json()
        assert "bookingid" in body and isinstance(body["bookingid"], int), (
            f"La respuesta debe incluir un 'bookingid' entero: {body}"
        )
        assert "booking" in body, f"La respuesta debe incluir el objeto 'booking': {body}"

        reserva_creada = body["booking"]
        _validar_estructura_reserva(reserva_creada)
        assert reserva_creada["firstname"] == payload["firstname"]
        assert reserva_creada["lastname"] == payload["lastname"]
        assert reserva_creada["totalprice"] == payload["totalprice"]
        assert reserva_creada["depositpaid"] == payload["depositpaid"]
        assert reserva_creada["bookingdates"] == payload["bookingdates"]
        assert reserva_creada["additionalneeds"] == payload["additionalneeds"]

        # Limpieza del recurso creado para mantener independencia
        cleanup = api_client.eliminar_reserva(body["bookingid"], token=auth_token)
        assert cleanup.status_code == 201

    def test_delete_reserva_autenticado(self, api_client, auth_token):
        """
        DELETE /booking/{id}: crea un recurso aislado, lo elimina con token
        y confirma que la API retorne HTTP 201 y luego 404 al consultarlo.
        """
        payload = API_DATA["create_bookings"][0]["payload"]
        creacion = api_client.crear_reserva(payload)
        assert creacion.status_code == 200
        booking_id = creacion.json()["bookingid"]

        eliminacion = api_client.eliminar_reserva(booking_id, token=auth_token)
        assert eliminacion.status_code == 201, (
            f"Restful-Booker retorna HTTP 201 al eliminar; obtenido: {eliminacion.status_code}"
        )

        verificacion = api_client.obtener_reserva(booking_id)
        assert verificacion.status_code == 404, (
            f"Tras eliminar el recurso {booking_id}, GET debe retornar 404; obtenido: {verificacion.status_code}"
        )

    @pytest.mark.negative
    def test_get_reserva_inexistente_retorna_404(self, api_client):
        """Escenario negativo: consultar un ID inexistente debe retornar HTTP 404."""
        id_inexistente = API_DATA["non_existent_id"]
        response = api_client.obtener_reserva(id_inexistente)

        assert response.status_code == 404, (
            f"Se esperaba HTTP 404 para ID {id_inexistente}, obtenido {response.status_code}"
        )

    @pytest.mark.negative
    def test_delete_sin_autenticacion_retorna_403(self, api_client):
        """Escenario negativo: intentar eliminar una reserva sin token debe retornar HTTP 403."""
        payload = API_DATA["create_bookings"][0]["payload"]
        creacion = api_client.crear_reserva(payload)
        assert creacion.status_code == 200
        booking_id = creacion.json()["bookingid"]

        response = api_client.eliminar_reserva(booking_id, token=None)
        assert response.status_code == 403, (
            f"Eliminar sin autenticación debe retornar HTTP 403; obtenido: {response.status_code}"
        )

    @pytest.mark.e2e
    def test_flujo_encadenado_crud_completo(self, api_client):
        """
        Encadenamiento de peticiones (POST auth -> POST -> GET -> PUT -> DELETE -> GET 404):
        Cada petición depende directamente de los datos devueltos por la anterior.
        """
        creds = API_DATA["auth"]
        payload_inicial = API_DATA["create_bookings"][0]["payload"]
        payload_actualizado = API_DATA["update_booking"]

        # Paso 1: Autenticación -> obtener token
        logger.info("Paso 1: Solicitando token de autenticación")
        auth_resp = api_client.crear_token(creds["username"], creds["password"])
        assert auth_resp.status_code == 200
        token = auth_resp.json()["token"]
        assert token, "El token de autenticación no puede estar vacío."

        # Paso 2: Crear reserva -> obtener bookingid
        logger.info("Paso 2: Creando reserva inicial mediante POST")
        create_resp = api_client.crear_reserva(payload_inicial)
        assert create_resp.status_code == 200
        booking_id = create_resp.json()["bookingid"]
        logger.info("Reserva creada con bookingid=%s", booking_id)

        # Paso 3: Consultar reserva creada -> validar persistencia
        logger.info("Paso 3: Consultando reserva %s mediante GET", booking_id)
        get_resp = api_client.obtener_reserva(booking_id)
        assert get_resp.status_code == 200
        reserva_obtenida = get_resp.json()
        _validar_estructura_reserva(reserva_obtenida)
        assert reserva_obtenida["firstname"] == payload_inicial["firstname"]
        assert reserva_obtenida["totalprice"] == payload_inicial["totalprice"]

        # Paso 4: Actualizar reserva usando el token y bookingid
        logger.info("Paso 4: Actualizando reserva %s mediante PUT", booking_id)
        put_resp = api_client.actualizar_reserva(booking_id, payload_actualizado, token=token)
        assert put_resp.status_code == 200
        reserva_actualizada = put_resp.json()
        assert reserva_actualizada["totalprice"] == payload_actualizado["totalprice"]
        assert reserva_actualizada["additionalneeds"] == payload_actualizado["additionalneeds"]

        # Paso 5: Eliminar la reserva creada
        logger.info("Paso 5: Eliminando reserva %s mediante DELETE", booking_id)
        delete_resp = api_client.eliminar_reserva(booking_id, token=token)
        assert delete_resp.status_code == 201

        # Paso 6: Verificar que la reserva ya no existe (404)
        logger.info("Paso 6: Confirmando eliminación (HTTP 404) con GET")
        verify_deleted = api_client.obtener_reserva(booking_id)
        assert verify_deleted.status_code == 404
