# Proyecto de Automatización de Pruebas Web - SauceDemo

Este proyecto implementa la automatización de flujos básicos de navegación y comercio electrónico sobre el sitio de práctica [SauceDemo](https://www.saucedemo.com/) utilizando **Python**, **Selenium WebDriver** y el framework de pruebas **Pytest**.

---

## Tecnologías y Librerías

- **Lenguaje:** [Python](https://www.python.org/) (3.10+)
- **Automatización de Navegador:** [Selenium WebDriver](https://www.selenium.dev/) (4.x)
- **Framework de Testing:** [Pytest](https://pytest.org/)
- **Gestión de Drivers:** [WebDriver Manager](https://github.com/SergeyPirogov/webdriver_manager) / Selenium Manager
- **Reportes:** [Pytest-HTML](https://pytest-html.readthedocs.io/)
- **Control de Versiones:** Git y GitHub

---

## Estructura del Proyecto

El código está organizado de manera modular separando la lógica de pruebas de las funciones auxiliares y localizadores:

```text
Pre-entrega-automation-2026/
├── conftest.py              # Configuración global y ciclo de vida de fixtures (WebDriver)
├── pytest.ini               # Parámetros de ejecución de Pytest y generación de reportes
├── requirements.txt         # Dependencias del proyecto
├── README.md                # Documentación detallada del proyecto
├── .gitignore               # Exclusión de entornos virtuales, cachés y temporales
├── reports/                 # Directorio de reportes y evidencias generadas
│   ├── reporte.html         # Reporte visual HTML de la ejecución de tests
│   └── screenshots/         # Evidencias fotográficas (capturas de pantalla)
│       ├── 01_login_exitoso.png
│       ├── 02_navegacion_inventario.png
│       ├── 03_producto_agregado.png
│       └── 04_producto_en_carrito.png
├── tests/
│   └── test_saucedemo.py    # Suite de pruebas automatizadas (Fases 1, 2 y 3)
└── utils/
    └── helpers.py           # Funciones auxiliares, esperas explícitas, localizadores y screenshots
```

### Descripción de Módulos

1. **`utils/helpers.py`**:
   - **Localizadores (Locators):** Centraliza tuplas `(By, Selector)` para campos de login, elementos de inventario, botones, menús y carrito de compras.
   - **Esperas Explícitas:** Funciones como `esperar_elemento_visible`, `esperar_elemento_clickeable` y `esperar_url_contiene` mediante `WebDriverWait` y `expected_conditions`, evitando esperas estáticas (`time.sleep`).
   - **Funciones de Negocio:** Encapsula acciones como `realizar_login`, `obtener_datos_primer_producto`, `agregar_primer_producto_al_carrito`, `obtener_contador_carrito`, etc.
   - **Manejo de StaleElementReference:** Maneja dinámicamente los cambios de estado en el DOM al interactuar con botones React.

2. **`tests/test_saucedemo.py`**:
   - Contiene la clase de pruebas `TestSauceDemoAutomation`.
   - Implementa assertions con mensajes descriptivos ante fallos.
   - Permite ejecución encadenada en una misma sesión o ejecución independiente por test.

3. **`conftest.py`**:
   - Provee la fixture `driver` con alcance a nivel de módulo (`scope="module"`).
   - Configura opciones del navegador (maximizada, supresión de barras informativas y notificaciones).
   - Garantiza el cierre limpio (`driver.quit()`) al finalizar la suite.

4. **`pytest.ini`**:
   - Configura salida verbosa (`-v -s`) y genera automáticamente el reporte HTML interactivo en `reports/reporte.html`.

---

## Casos de Prueba Implementados

### Fase 1: Automatización de Login (`test_01_automatizacion_login`)
- **Objetivo:** Verificar el acceso seguro y la redirección a la página de inventario.
- **Acciones:**
  1. Navegar a `https://www.saucedemo.com/`.
  2. Ingresar usuario válido (`standard_user`) y contraseña (`secret_sauce`).
  3. Clic en el botón **Login**.
- **Criterios y Validaciones Mínimas:**
  - Redirección con espera explícita a la URL que contenga `/inventory.html`.
  - Título de la pestaña de navegación igual a `"Swag Labs"`.
  - Encabezado visible de la sección igual a `"Products"`.

---

### Fase 2: Caso de Prueba de Navegación (`test_02_caso_navegacion_inventario`)
- **Objetivo:** Verificar la integridad visual y funcional del catálogo de productos.
- **Acciones y Validaciones:**
  1. Validar título de página y de sección.
  2. Verificar que existan productos visibles en el catálogo (`len(productos) > 0`).
  3. **Listar primer producto:** Extraer, imprimir y validar el nombre y precio del primer producto (`Sauce Labs Backpack` - `$29.99`).
  4. **Validación de interfaz:** Comprobar la visibilidad de elementos clave:
     - Botón de menú lateral hamburguesa (`#react-burger-menu-btn`).
     - Selector desplegable de filtros y ordenamiento (`.product_sort_container`).
     - Icono/enlace del carrito de compras (`.shopping_cart_link`).

---

### Fase 3: Interacción con Productos y Carrito (`test_03_caso_carrito_compras`)
- **Objetivo:** Validar el flujo de adición de un artículo al carrito y su persistencia.
- **Acciones y Validaciones:**
  1. Clic en el botón **Add to cart** del primer producto del inventario.
  2. Validar que el botón cambie su texto a `"Remove"`.
  3. Validar que el contador numérico (badge) del carrito se incremente a `"1"`.
  4. Navegar a la página del carrito (`/cart.html`).
  5. Comprobar que el producto agregado figure en el carrito y que su **nombre** y **precio** coincidan con los del catálogo.

---

## Datos de Prueba (SauceDemo Credentials)

| Usuario | Contraseña | Descripción / Comportamiento |
| :--- | :--- | :--- |
| `standard_user` *(Usado)* | `secret_sauce` | Usuario estándar funcional |
| `locked_out_user` | `secret_sauce` | Usuario bloqueado (muestra mensaje de error) |
| `problem_user` | `secret_sauce` | Usuario con problemas de renderizado de imágenes |
| `performance_glitch_user` | `secret_sauce` | Usuario con retardo deliberado de respuesta |
| `error_user` | `secret_sauce` | Usuario que dispara errores en acciones |
| `visual_user` | `secret_sauce` | Usuario con desalineaciones visuales intencionales |

---

## Guía de Instalación y Ejecución

### 1. Prerrequisitos
- Tener instalado **Python 3.10+**.
- Tener instalado el navegador **Google Chrome**.

### 2. Configuración del Entorno Virtual

En la raíz del proyecto (`Pre-entrega-automation-2026`), ejecuta en tu terminal:

```powershell
# Crear entorno virtual
python -m venv .venv

# Activar entorno virtual
# En Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# En Windows (CMD):
.\.venv\Scripts\activate.bat

# En Linux / macOS:
source .venv/bin/activate
```

### 3. Instalar Dependencias

```powershell
pip install -r requirements.txt
```

### 4. Ejecución de las Pruebas

```powershell
# Ejecutar toda la suite de pruebas y generar reporte HTML
pytest

# Ejecutar con salida detallada por consola
pytest -v -s

# Ejecutar una fase o prueba específica:
pytest -k test_01_automatizacion_login
pytest -k test_02_caso_navegacion_inventario
pytest -k test_03_caso_carrito_compras
```

### 5. Ver el Reporte de Pruebas y Evidencias Visuales

Al finalizar la ejecución, se genera un reporte visual en la carpeta `reports/` junto con las capturas de pantalla de cada fase:
- **Reporte HTML:** `reports/reporte.html`
- **Capturas de evidencia:** Carpeta `reports/screenshots/`
  - `01_login_exitoso.png`: Validación visual de acceso y redirección a `/inventory.html`.
  - `02_navegacion_inventario.png`: Validación visual del catálogo cargado y elementos UI.
  - `03_producto_agregado.png`: Validación visual del botón "Remove" y contador del carrito en "1".
  - `04_producto_en_carrito.png`: Validación visual del artículo dentro de `/cart.html`.



