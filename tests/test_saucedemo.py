"""
Módulo de Pruebas Automatizadas para SauceDemo
----------------------------------------------
Cubre las tres fases requeridas:
1. Automatización de Login (con esperas explícitas y validación de URL/título).
2. Caso de prueba de navegación (título, presencia de productos, listado de primer producto y elementos UI).
3. Caso de prueba de carrito (agregar producto, verificar contador, navegar y validar producto en carrito).
Incluye generación de capturas de pantalla como evidencia visual en cada fase.
"""

import pytest
from utils.helpers import (
    BASE_URL,
    INVENTORY_URL,
    CART_URL,
    DEFAULT_USER,
    DEFAULT_PASSWORD,
    PAGE_TITLE_EXPECTED,
    SECTION_TITLE_EXPECTED,
    LOCATOR_SECTION_TITLE,
    LOCATOR_BURGER_MENU_BUTTON,
    LOCATOR_SORT_CONTAINER,
    LOCATOR_CART_LINK,
    realizar_login,
    esperar_elemento_visible,
    esperar_url_contiene,
    obtener_productos_visibles,
    obtener_datos_primer_producto,
    agregar_primer_producto_al_carrito,
    obtener_contador_carrito,
    navegar_al_carrito,
    obtener_items_del_carrito,
    tomar_captura,
)


class TestSauceDemoAutomation:
    """
    Suite de pruebas integradas para los flujos principales de navegación en SauceDemo.
    Las pruebas se ejecutan de manera secuencial compartiendo la sesión de navegador.
    """

    def test_01_automatizacion_login(self, driver):
        """
        FASE 1: Automatización de Login
        -------------------------------
        Consignas:
        - Navegar a la página de login de saucedemo.com
        - Ingresar credenciales válidas ("standard_user", "secret_sauce")
        - Validar login exitoso con esperas explícitas verificando /inventory.html,
          título de página ("Swag Labs") y encabezado ("Products").
        - Generar captura de pantalla como evidencia visual.
        """
        # Paso 1: Navegar y autenticarse con esperas explícitas
        realizar_login(driver, DEFAULT_USER, DEFAULT_PASSWORD)

        # Paso 2: Validación de URL de inventario
        assert "/inventory.html" in driver.current_url, (
            f"ERROR: La URL actual no contiene '/inventory.html'. URL obtenida: {driver.current_url}"
        )

        # Paso 3: Validación del título de la pestaña (ventana)
        assert driver.title == PAGE_TITLE_EXPECTED, (
            f"ERROR: Título de ventana incorrecto. Esperado '{PAGE_TITLE_EXPECTED}', obtenido '{driver.title}'"
        )

        # Paso 4: Validación del título visible de la sección ("Products")
        header_element = esperar_elemento_visible(driver, LOCATOR_SECTION_TITLE)
        assert header_element.text == SECTION_TITLE_EXPECTED, (
            f"ERROR: Encabezado de sección incorrecto. Esperado '{SECTION_TITLE_EXPECTED}', obtenido '{header_element.text}'"
        )

        # Captura de pantalla como evidencia visual
        tomar_captura(driver, "01_login_exitoso.png")
        print("\n[OK] Fase 1 - Login exitoso y redirección a inventario confirmada.")

    def test_02_caso_navegacion_inventario(self, driver):
        """
        FASE 2: Caso de prueba de navegación
        ------------------------------------
        Consignas:
        - Verificar que el título de la página de inventario sea correcto.
        - Comprobar que existan productos visibles en la página.
        - Listar (imprimir/validar) nombre y precio del primer producto.
        - Validar que elementos importantes de la interfaz estén presentes (menú, filtros, carrito).
        - Generar captura de pantalla como evidencia visual.
        """
        # Asegurar estado si se ejecuta individualmente
        if "/inventory.html" not in driver.current_url:
            realizar_login(driver)

        # 1. Validación de títulos
        assert driver.title == PAGE_TITLE_EXPECTED, "ERROR: Título de página incorrecto."
        titulo_seccion = esperar_elemento_visible(driver, LOCATOR_SECTION_TITLE).text
        assert titulo_seccion == SECTION_TITLE_EXPECTED, "ERROR: Título de sección incorrecto."

        # 2. Comprobar existencia de productos visibles (al menos uno)
        productos = obtener_productos_visibles(driver)
        cantidad_productos = len(productos)
        assert cantidad_productos > 0, "ERROR: No se encontraron productos visibles en el catálogo."

        # 3. Listar nombre y precio del primer producto
        primer_producto = obtener_datos_primer_producto(driver)
        nombre_producto = primer_producto["nombre"]
        precio_producto = primer_producto["precio"]

        assert nombre_producto != "", "ERROR: El nombre del primer producto está vacío."
        assert precio_producto != "", "ERROR: El precio del primer producto está vacío."

        print(f"\n[INFO] Catálogo cargado con {cantidad_productos} productos.")
        print(f"[INFO] Primer producto listado -> Nombre: '{nombre_producto}' | Precio: '{precio_producto}'")

        # 4. Validar presencia y visibilidad de elementos clave de la interfaz
        menu_button = esperar_elemento_visible(driver, LOCATOR_BURGER_MENU_BUTTON)
        filtro_dropdown = esperar_elemento_visible(driver, LOCATOR_SORT_CONTAINER)
        carrito_icon = esperar_elemento_visible(driver, LOCATOR_CART_LINK)

        assert menu_button.is_displayed(), "ERROR: El botón de menú lateral no está visible."
        assert filtro_dropdown.is_displayed(), "ERROR: El selector de ordenamiento/filtro no está visible."
        assert carrito_icon.is_displayed(), "ERROR: El icono del carrito de compras no está visible."

        # Captura de pantalla como evidencia visual
        tomar_captura(driver, "02_navegacion_inventario.png")
        print("[OK] Fase 2 - Navegación, listado de productos y elementos UI validados correctamente.")

    def test_03_caso_carrito_compras(self, driver):
        """
        FASE 3: Interacción con productos y prueba de carrito
        -----------------------------------------------------
        Consignas:
        - Añadir un producto al carrito haciendo clic en el botón correspondiente.
        - Verificar que el contador del carrito se incremente correctamente (badge = '1').
        - Navegar al carrito de compras (/cart.html).
        - Comprobar que el producto añadido aparezca correctamente en el carrito (nombre y precio).
        - Generar capturas de pantalla de la interacción y del estado final del carrito.
        """
        # Asegurar estado si se ejecuta individualmente
        if "/inventory.html" not in driver.current_url:
            realizar_login(driver)

        # 1. Añadir el primer producto al carrito con espera explícita
        producto_agregado = agregar_primer_producto_al_carrito(driver)
        nombre_esperado = producto_agregado["nombre"]
        precio_esperado = producto_agregado["precio"]
        texto_boton = producto_agregado["boton_texto"]

        # Validar cambio de texto en el botón a "Remove"
        assert texto_boton.lower() == "remove", (
            f"ERROR: Se esperaba que el botón cambiara a 'Remove', pero muestra '{texto_boton}'"
        )

        # 2. Verificar que el contador del carrito se incremente a '1'
        contador = obtener_contador_carrito(driver)
        assert contador == "1", (
            f"ERROR: El contador del carrito no se incrementó a 1. Valor obtenido: '{contador}'"
        )
        print(f"\n[INFO] Producto '{nombre_esperado}' añadido al carrito. Contador: {contador}")

        # Evidencia de producto agregado al carrito en el inventario
        tomar_captura(driver, "03_producto_agregado.png")

        # 3. Navegar al carrito de compras
        navegar_al_carrito(driver)
        assert "/cart.html" in driver.current_url, (
            f"ERROR: No se redirigió a /cart.html. URL obtenida: {driver.current_url}"
        )

        # 4. Comprobar que el producto añadido aparezca correctamente en el carrito
        items_en_carrito = obtener_items_del_carrito(driver)
        assert len(items_en_carrito) > 0, "ERROR: El carrito está vacío, no se encontró ningún producto."

        primer_item_carrito = items_en_carrito[0]
        assert primer_item_carrito["nombre"] == nombre_esperado, (
            f"ERROR: El nombre del producto en el carrito no coincide. "
            f"Esperado: '{nombre_esperado}', Obtenido: '{primer_item_carrito['nombre']}'"
        )
        assert primer_item_carrito["precio"] == precio_esperado, (
            f"ERROR: El precio del producto en el carrito no coincide. "
            f"Esperado: '{precio_esperado}', Obtenido: '{primer_item_carrito['precio']}'"
        )

        # Evidencia final del producto visualizado en el carrito
        tomar_captura(driver, "04_producto_en_carrito.png")

        print(f"[OK] Fase 3 - Producto verificado en el carrito: "
              f"'{primer_item_carrito['nombre']}' a {primer_item_carrito['precio']}.")