# Framework de Automatización de Pruebas — Proyecto Final Integrador

## Propósito del Proyecto

Este proyecto implementa un **framework integral de automatización de pruebas** en Python que combina:

* **Pruebas funcionales de Interfaz de Usuario (UI)** sobre [SauceDemo](https://www.saucedemo.com/) aplicando el patrón **Page Object Model (POM)**, esperas explícitas y pruebas parametrizadas con fuentes de datos externas (**JSON** y **CSV**).
* **Pruebas de API REST** sobre [Restful-Booker](https://restful-booker.herokuapp.com/) utilizando la librería **Requests**, cubriendo métodos `GET`, `POST`, `PUT` y `DELETE`, validaciones de esquema/estado (éxito y error) y un flujo completo de **encadenamiento de peticiones**.
* **Reportes HTML autocontenidos** con **capturas de pantalla automáticas ante fallos** incrustadas en el reporte, **logging estructurado** y ejecución continua mediante **GitHub Actions**.

Cada prueba se ejecuta de forma **totalmente independiente** (`scope="function"`), asegurando que la falla de un caso no afecte a los demás.

---

## Tecnologías Utilizadas

* **Lenguaje:** Python 3.10+
* **Framework de Testing:** [Pytest](https://pytest.org/)
* **Automatización Web (UI):** [Selenium WebDriver](https://www.selenium.dev/) (4.x) + Selenium Manager / WebDriver Manager
* **Pruebas de API REST:** [Requests](https://requests.readthedocs.io/)
* **Reportes Visuales:** [pytest-html](https://pytest-html.readthedocs.io/) (`--self-contained-html`)
* **Logging:** Módulo estándar `logging` de Python (consola, archivo y reporte HTML)
* **Control de Versiones & CI/CD:** Git, GitHub y GitHub Actions

---

## Estructura del Proyecto

```text
proyecto-final-automation-testing-maria-chiribao/
├── .github/
│   └── workflows/
│       └── tests.yml                  # Pipeline CI/CD en GitHub Actions (artefactos)
├── data/                              # Fuentes externas de datos para parametrización
│   ├── api_bookings.json              # Credenciales y payloads para pruebas de API
│   ├── checkout_data.json             # Datos de checkout (flujo E2E y negativos)
│   ├── login_data.json                # Usuarios válidos e inválidos / bloqueados
│   └── productos.csv                  # Catálogo parametrizado de productos (CSV)
├── logs/
│   └── execution.log                  # Log detallado generado en cada ejecución
├── pages/                             # Patrón Page Object Model (UI)
│   ├── base_page.py                   # Clase base con esperas explícitas y acciones comunes
│   ├── login_page.py                  # Pantalla de autenticación
│   ├── inventory_page.py              # Catálogo, ordenamiento, carrito y logout
│   ├── cart_page.py                   # Carrito de compras y eliminación de ítems
│   └── checkout_page.py               # Checkout Step 1, Step 2 (Overview) y Confirmación
├── reports/
│   ├── reporte.html                   # Reporte HTML interactivo generado por pytest-html
│   └── screenshots/                   # Capturas automáticas ante fallos (FAIL_<test>_<fecha>.png)
├── tests/
│   ├── api/
│   │   ├── conftest.py                # Fixtures de cliente HTTP y token de autenticación
│   │   └── test_bookings_api.py       # Pruebas GET, POST, PUT, DELETE, 404/403 y encadenamiento
│   └── ui/
│       ├── conftest.py                # Fixture de sesión autenticada independiente
│       ├── test_login.py              # Login exitoso y escenarios negativos (JSON)
│       ├── test_inventory.py          # Catálogo, elementos UI, ordenamiento y logout
│       ├── test_cart.py               # Adición (CSV) y eliminación de productos en carrito
│       └── test_checkout.py           # Compra completa E2E y validaciones negativas (JSON)
├── utils/
│   ├── api_client.py                  # Cliente REST con Session, reintentos y logging
│   ├── data_loader.py                 # Lectores de archivos JSON y CSV
│   ├── helpers.py                     # Constantes globales y utilidades de screenshots
│   └── logger.py                      # Configuración centralizada de logging
├── conftest.py                        # Fixture driver (function), --headless y hook de fallos
├── pytest.ini                         # Configuración de Pytest, marcadores, HTML y logs
├── requirements.txt                   # Dependencias del proyecto
└── README.md                          # Documentación completa
```

---

## Cobertura de Casos de Prueba

### 1. Pruebas de UI — SauceDemo (18 ejecuciones independientes)

| Módulo | Caso de Prueba | Tipo / Datos Externos |
| :--- | :--- | :--- |
| `tests/ui/test_login.py` | `test_login_exitoso` | Positivo / Smoke (`data/login_data.json`) |
| `tests/ui/test_login.py` | `test_login_credenciales_invalidas` (4 casos) | Negativo parametrizado (`data/login_data.json`: bloqueado, password erróneo, campos vacíos) |
| `tests/ui/test_inventory.py` | `test_navegacion_catalogo_y_elementos_ui` | Positivo / Smoke (títulos, productos, menú, filtros, carrito) |
| `tests/ui/test_inventory.py` | `test_ordenamiento_productos` (3 casos) | Parametrizado (`lohi`, `hilo`, `za`) |
| `tests/ui/test_inventory.py` | `test_logout_exitoso` | Positivo (menú hamburguesa → logout) |
| `tests/ui/test_cart.py` | `test_agregar_producto_al_carrito` (3 casos) | Parametrizado desde CSV (`data/productos.csv`) |
| `tests/ui/test_cart.py` | `test_remover_producto_desde_carrito` | Positivo (verificar carrito vacío tras eliminar) |
| `tests/ui/test_checkout.py` | `test_checkout_flujo_completo_e2e` | E2E completo (`data/checkout_data.json`, valida subtotal + tax = total y confirmación) |
| `tests/ui/test_checkout.py` | `test_checkout_campos_obligatorios_negativo` (3 casos) | Negativo parametrizado (`data/checkout_data.json`: falta nombre, apellido o código postal) |

### 2. Pruebas de API — Restful-Booker (7 ejecuciones independientes)

| Caso de Prueba | Métodos HTTP | Validaciones Principales |
| :--- | :---: | :--- |
| `test_get_listar_reservas` | `GET` | HTTP 200, respuesta lista JSON no vacía, presencia de `bookingid` entero |
| `test_post_crear_reserva` (2 casos) | `POST`, `DELETE` | Parametrizado desde `data/api_bookings.json`, HTTP 200, estructura JSON completa, limpieza |
| `test_delete_reserva_autenticado` | `POST`, `DELETE`, `GET` | Eliminación autenticada (HTTP 201) y confirmación de borrado (HTTP 404) |
| `test_get_reserva_inexistente_retorna_404` | `GET` | Escenario negativo: recurso inexistente devuelve HTTP 404 |
| `test_delete_sin_autenticacion_retorna_403` | `POST`, `DELETE` | Escenario negativo: eliminación sin token devuelve HTTP 403 |
| `test_flujo_encadenado_crud_completo` | `POST → POST → GET → PUT → DELETE → GET` | **Encadenamiento completo**: token → crear reserva → consultar → actualizar → eliminar → verificar 404 |

---

## Cómo Instalar las Dependencias

### 1. Prerrequisitos
* **Python 3.10 o superior**
* **Google Chrome** instalado
* **Git**

### 2. Clonar el repositorio y crear el entorno virtual

```powershell
git clone https://github.com/mariachiribao/proyecto-final-automation-testing-maria-chiribao.git
cd proyecto-final-automation-testing-maria-chiribao

# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual en Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# Activar entorno virtual en Linux / macOS:
source .venv/bin/activate
```

### 3. Instalar dependencias

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Cómo Ejecutar las Pruebas

La configuración en `pytest.ini` genera automáticamente el reporte HTML y muestra logs en vivo:

```powershell
# Ejecutar toda la suite completa (UI con navegador visible + API)
pytest

# Ejecutar toda la suite en modo headless (sin abrir ventana de Chrome)
pytest --headless

# Ejecutar únicamente pruebas de UI
pytest -m ui --headless

# Ejecutar únicamente pruebas de API
pytest -m api

# Ejecutar solo pruebas de humo (smoke), negativas o E2E
pytest -m smoke --headless
pytest -m negative --headless
pytest -m e2e --headless
```

---

## Cómo Interpretar los Reportes Generados

Tras cada ejecución se producen tres fuentes complementarias de diagnóstico:

### 1. Reporte Visual HTML (`reports/reporte.html`)
Abrí el archivo `reports/reporte.html` en cualquier navegador web. El archivo es **autocontenido** (`--self-contained-html`), por lo que puede compartirse o descargarse sin perder estilos ni imágenes.

* **Encabezado y Resumen (Summary):** Muestra fecha/hora de ejecución, versión de Python/Pytest y totales de pruebas ejecutadas (`Passed`, `Failed`, `Skipped`, `Errors`) junto con el tiempo total.
* **Filtros de Estado:** Permiten ocultar o mostrar rápidamente solo las pruebas `Failed` o `Passed` mediante casillas de verificación.
* **Tabla de Resultados:** Cada fila muestra:
  * **Result:** Estado en color verde (`Passed`) o rojo (`Failed`).
  * **Test:** Ruta completa del archivo, clase, método y parámetro ejecutado (por ejemplo, `[usuario_bloqueado]` o `[sauce_labs_backpack]`).
  * **Duration:** Tiempo exacto de ejecución individual.
  * **Links / Detalle desplegable:** Al hacer clic en una fila se despliega el detalle paso a paso con los **logs capturados** (`Captured log setup/call/teardown`), el **traceback** en caso de error y, para fallos de UI, la **captura de pantalla embebida** directamente en el reporte.

### 2. Capturas de Pantalla Automáticas ante Fallos (`reports/screenshots/`)
* Cuando cualquier prueba de UI falla (ya sea en `setup` o en `call`), el hook `pytest_runtest_makereport` de `conftest.py` toma una captura automáticamente.
* El archivo se guarda con un nombre descriptivo que identifica exactamente qué falló y cuándo:
  `reports/screenshots/FAIL_<nombre_del_test>_<YYYY-MM-DD_HH-MM-SS>.png`
* La misma imagen queda incrustada en base64 dentro del bloque de la prueba fallida en `reports/reporte.html`.

### 3. Archivo de Logs Detallado (`logs/execution.log`)
* Registra cronológicamente cada acción ejecutada por los Page Objects, el WebDriver y el cliente REST con el formato:
  `YYYY-MM-DD HH:MM:SS | NIVEL    | automation.<modulo> | Mensaje`
* Permite rastrear rápidamente el último paso ejecutado antes de una falla (URL visitada, producto interactuado, código HTTP y tiempo de respuesta de cada endpoint).

### 4. Reportes en CI/CD (GitHub Actions)
* En cada `push` o `pull_request` se ejecuta automáticamente el workflow `.github/workflows/tests.yml` en modo headless.
* Al finalizar (incluso si alguna prueba falla), el workflow publica el artefacto **`test-reports-and-logs`** en la pestaña **Actions** del repositorio, conteniendo `reports/reporte.html`, `reports/screenshots/` y `logs/execution.log`.

---

## Flujo de Trabajo con Git

El desarrollo se estructuró mediante ramas por funcionalidad fusionadas hacia `main` conservando el historial de merges:

* `feature/logging-and-reporting`: Logging centralizado, fixture `driver` aislada (`scope="function"`), soporte `--headless` y hook de capturas automáticas en reporte HTML.
* `feature/pom-and-ui-tests`: Arquitectura Page Object Model (`pages/`), datos externos JSON/CSV (`data/`) y suite de 18 pruebas UI.
* `feature/api-tests`: Cliente REST (`utils/api_client.py`) y suite de 7 pruebas sobre Restful-Booker incluyendo encadenamiento CRUD.
* `feature/ci-cd-and-docs`: Workflow de GitHub Actions y documentación final.
