# Init Selenium

Librería para la inicialización robusta de Selenium con soporte especializado para la automatización de logins en Google y Microsoft.

## Características

- **Arquitectura Modular**: Colecciones de funciones (`EFSCollection`) que separan la lógica de autenticación de la configuración del driver.
- **Detección de Estados**: Motor de ejecución basado en `EndpointFunctionCaller` que maneja transiciones de estado complejas (URL regex + detección DOM).
- **Anti-Detección**: Integración opcional con `undetected-chromedriver`.
- **Gestión de Idiomas**: Soporte multilingüe configurado a través de `LanguageManager`.
- **Optimización de Drivers**: Uso automático de `webdriver-manager` para asegurar compatibilidad.

## Instalación

```bash
pip install -r requirements.txt
```

## Uso Básico

```python
from init_selenium.init_driver import DriverInit

# Inicializar configuración
init = DriverInit()

# Crear Driver
driver, wait = init.create_driver(window_size="max")

# Login en Gmail de forma automática
init.pass_gmail_login(
    driver=driver,
    wait=wait,
    mail="tu_correo@gmail.com",
    password="tu_password",
    phone="600000000"
)
```

## Estructura del Proyecto

- `src/init_selenium/init_driver.py`: Punto de entrada principal y configuración del driver.
- `src/init_selenium/efs_collections/`: Contiene las clases de lógica para cada proveedor (Gmail, Microsoft).
- `src/init_selenium/endpoint_detection.py`: El motor de bucle que detecta estados y ejecuta acciones.
- `src/init_selenium/templates.py`: Modelos de datos (Pydantic).

## Mejoras Recientes

- **Refactorización de Clases**: Eliminación de funciones anidadas gigantes en favor de métodos de clase testeables.
- **Eliminación de Esperas Fijas**: Sustitución de `time.sleep()` por `WebDriverWait` (donde ha sido posible) para mejorar el tiempo de ejecución.
- **Robustez**: Mejorado el sistema de recolección de funciones para evitar errores de índice.
