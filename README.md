# Proyecto Final Automation Testing — Inti Fernández

![CI Status](https://github.com/idweb2024/pre-entrega-automation-testing--Inti-Fernandez-/actions/workflows/ci.yml/badge.svg?branch=feature/ci-cd)

## Propósito del proyecto

Automatización de pruebas sobre [SauceDemo](https://www.saucedemo.com/) (interfaz web), [reqres.in](https://reqres.in/) y [JSONPlaceholder](https://jsonplaceholder.typicode.com/) (APIs REST), usando Selenium WebDriver, `requests` y Pytest.

- **UI:** login, navegación del catálogo y carrito de compras, validando en cada caso que la aplicación se comporte como se espera.
- **Page Object Model (POM):** los selectores y acciones de cada pantalla viven en clases dentro de `pages/`, y los tests solo describen el flujo y hacen las validaciones.
- **Data-driven:** los datos de prueba están separados del código, en archivos CSV y JSON dentro de `datos/`, y se usan con `@pytest.mark.parametrize`.
- **API:** pruebas de login, listado y creación de usuarios (reqres.in), y un flujo de ciclo de vida de un post (POST, PATCH y DELETE con datos de Faker en JSONPlaceholder), validando códigos de estado, esquema, tipos y tiempos de respuesta.
- **Reportes y logging:** cada ejecución genera un reporte HTML autocontenido con título y metadatos del proyecto, adjunta una captura de pantalla automática cuando falla un test de UI y registra cada paso de los tests en un log unificado.
- **BDD (Behave):** los flujos de login y carrito están escritos también como historias en Gherkin (`.feature`), legibles por personas no técnicas, y se ejecutan con Behave reutilizando los mismos Page Objects. La suite BDD puede correrse sola o desde Pytest.
- **Integración continua (CI/CD):** cada push y cada pull request ejecutan la suite completa en GitHub Actions, con Chrome en modo headless, y guardan los reportes y el log como artefactos descargables.

## Tecnologías utilizadas

- Python
- Selenium WebDriver
- Pytest
- Requests
- Faker (datos de prueba aleatorios)
- Page Object Model (patrón de diseño)
- pytest-html (generación de reportes)
- pytest-rerunfailures (reintentos de tests inestables)
- logging (módulo estándar de Python para el registro de ejecución)
- Behave + Gherkin (BDD: escenarios en lenguaje natural)
- behave-html-formatter (reporte HTML de Behave)
- GitHub Actions (integración continua)
- Git / GitHub

## Instalación de dependencias

1. Clonar el repositorio.
2. Instalar las dependencias desde `requirements.txt`:
   ```
   pip install -r requirements.txt
   ```
3. Tener Google Chrome instalado. Selenium descarga automáticamente el ChromeDriver compatible con tu versión de Chrome, así que no hace falta bajarlo a mano (la primera ejecución necesita conexión a internet).
4. **Solo para los tests de reqres.in (login, usuarios, creación):** reqres.in exige una API key en cada pedido.
   - Crear una cuenta gratuita en [app.reqres.in](https://app.reqres.in/) y copiar una clave.
   - El test de ciclo de vida (JSONPlaceholder) no necesita clave.
   - Guardarla en la variable de entorno `REQRES_API_KEY` (nunca dentro del código):

     Windows (PowerShell), de forma permanente. Después, abrir una terminal nueva:
     ```
     setx REQRES_API_KEY "tu_clave"
     ```
     macOS / Linux:
     ```
     export REQRES_API_KEY="tu_clave"
     ```

## Cómo ejecutar las pruebas

Parado en la raíz del proyecto:

```
pytest
```

No hace falta agregar opciones: `pytest.ini` ya incluye el modo verbose (`-v`), la generación del reporte HTML y los metadatos del proyecto.

Otras formas de ejecución:

| Qué correr | Comando |
|---|---|
| Solo tests de UI | `pytest tests/` |
| Solo tests de API | `pytest -m api` |
| Solo el flujo de ciclo de vida (e2e) | `pytest -m e2e` |
| Solo tests de humo (smoke) | `pytest -m smoke` |
| Solo la suite BDD (Behave desde Pytest) | `pytest tests_behave/` o `pytest -m bdd` |
| Reintentar los tests que fallen (2 veces, 3 s de pausa) | `pytest --reruns 2 --reruns-delay 3` |

## Ejecutar la suite BDD con Behave

Los escenarios están en `features/` (palabras clave de Gherkin en inglés, texto en español):

- `login.feature` (`@ui`): login exitoso (`@smoke`) y un *Scenario Outline* con tres casos de error (credenciales inválidas, usuario bloqueado y campos vacíos).
- `cart.feature` (`@ui @regression`): login automático en el *Background* y agregar "Sauce Labs Backpack" verificando que el contador del carrito muestre 1.

| Qué correr | Comando |
|---|---|
| Toda la suite BDD | `behave` |
| Solo smoke | `behave -t "@smoke"` |
| Solo regresión | `behave -t "@regression"` |
| Verificar que los pasos estén definidos, sin ejecutar | `behave --dry-run` |
| Suite completa con reportes JSON y HTML | `behave -f json -o reports/behave.json -f html -o reports/behave.html -f pretty` |

En PowerShell los tags van **entre comillas** (`"@smoke"`): sin comillas, PowerShell interpreta el `@` como un operador propio y Behave no recibe el tag.

`behave.ini` define el idioma de Gherkin (`lang = en`), excluye por defecto los escenarios `@wip`, indica la carpeta `features` y registra el formato `html`.

## Integración continua (GitHub Actions)

El pipeline está definido en `.github/workflows/ci.yml` y se ejecuta automáticamente en cada `push` (a cualquier rama) y en cada `pull_request`:

1. Descarga el código y prepara Python 3.14 (con caché de `pip` para acelerar las siguientes corridas).
2. Instala las dependencias de `requirements.txt`.
3. Ejecuta `pytest --reruns 1 --reruns-delay 2`: la suite completa de UI, API y BDD (21 tests, alrededor de 45 segundos). Si un test falla, se reintenta una vez a los 2 segundos, para que una demora momentánea del sitio no ponga el pipeline en rojo. Los reintentos quedan contados en el reporte (**Reruns**).
4. Sube como artefactos la carpeta `reports/` (`reportes`) y la carpeta `logs/` (`suite-log`), **aunque algún test haya fallado** (`if: always()`), y los conserva durante 90 días.

Si un test falla también en el reintento, el pipeline queda en rojo y el badge del principio de este README lo refleja.

Detalles de configuración:

- **Chrome headless:** el runner de GitHub no tiene pantalla. GitHub define la variable de entorno `CI`, y cuando existe, el fixture `driver` (`tests/conftest.py`) y el hook `before_all` (`features/environment.py`) abren Chrome sin ventana (`--headless=new`), con un tamaño fijo de 1920×1080. En la computadora local, sin esa variable, Chrome se abre normalmente.
- **API key:** la clave de reqres.in no está en el código. Se guarda como *Secret* del repositorio (Settings → Secrets and variables → Actions → `REQRES_API_KEY`) y el workflow la pasa como variable de entorno.
- **Probar en local como si fuera CI** (PowerShell):
  ```
  $env:CI="true"; pytest
  Remove-Item Env:CI
  ```

## Cómo interpretar los reportes

Cada ejecución genera automáticamente:

| Archivo | Qué contiene |
|---|---|
| `reports/report.html` | Reporte principal de Pytest (se reemplaza en cada ejecución). |
| `reports/screens/` | Capturas de pantalla de los tests y pasos que fallaron. |
| `logs/suite.log` | Registro cronológico de lo que hizo cada test (crece con cada ejecución). |
| `reports/behave_smoke.json` y `reports/behave_regression.json` | Resultado de los escenarios BDD cuando se ejecutan desde Pytest. |
| `reports/behave.html` y `reports/behave.json` | Reportes de Behave cuando se ejecuta directamente con el comando de la tabla anterior. |

### `reports/report.html`

Es un único archivo autocontenido (CSS, JS e imágenes adentro): se abre con doble clic en cualquier navegador.

1. **Encabezado:** título del proyecto y la tabla **Environment**, con la versión de Python, la plataforma, los plugins, el autor y el nombre del proyecto.
2. **Summary:** cuántos tests se ejecutaron y cuánto tardó la corrida. Debajo hay casillas con el total de cada estado (**Passed**, **Failed**, **Skipped**, **Errors**, **Reruns**, etc.); al marcarlas o desmarcarlas se filtra la tabla. Para revisar solo los problemas, dejar marcadas **Failed** y **Errors**.
3. **Tabla de resultados:** una fila por test, con su estado, su nombre y su duración. Los tests parametrizados muestran entre corchetes los datos que usaron (por ejemplo, `test_login_desde_csv[locked_out_user-secret_sauce-False-Usuario bloqueado]`).
4. **Detalle de un test:** al hacer clic en una fila se despliega su salida. Si el test falló, ahí se ve el error con la línea exacta del `assert` que no se cumplió y, en los tests de UI, **la captura de la pantalla en el momento del fallo**.

Cómo leer un fallo: la línea marcada con `>` es la que falló y las líneas con `E` explican por qué (por ejemplo, el valor esperado y el obtenido). Con eso y la captura suele alcanzar para saber si es un bug de la aplicación, un cambio en la página o un problema del entorno.

### Capturas de pantalla

Se guardan solo cuando algo falla, ya sea en el test o en su preparación (por ejemplo, el login dentro de un fixture), en `reports/screens/`, con el nombre del test (o del paso de Behave), la fecha y la hora, así una nueva falla no pisa la captura anterior:

```
test_falla_a_proposito_20261124_193820.png
agrego_el_producto__Sauce_Labs_Backpack__al_carrito_20261124_201530.png
```

Los caracteres que no sirven para un nombre de archivo (espacios, corchetes, comillas) se reemplazan por `_`.

### `logs/suite.log`

Cada línea tiene la hora, el nivel (`INFO`, `ERROR`) y el mensaje. Sirve para reconstruir paso a paso qué hizo un test antes de fallar, por ejemplo, los tiempos de cada pedido de la API:

```
20:19:31 INFO talentolab – Iniciando test de ciclo de vida de un post
20:19:32 INFO talentolab – POST creado con id: 101
20:19:33 INFO talentolab – POST 1.42s | PATCH 0.28s | DELETE 0.28s
```

Las líneas `ERROR` indican un paso de Behave que falló y en qué archivo quedó su captura.

### Reportes en GitHub Actions

En la pestaña **Actions** del repositorio, entrar a una ejecución y bajar hasta **Artifacts**: `reportes` contiene la carpeta `reports/` completa (con `report.html` y las capturas) y `suite-log` contiene el log. Se descargan como `.zip` y se leen igual que en local.

Los archivos generados no se versionan (están en `.gitignore`): Git solo guarda las carpetas `reports/` y `logs/` vacías, con un `.gitkeep`. Los reportes anteriores que quedaron en `reports/` se conservan como historial de la evolución del proyecto.

## Notas técnicas

- **Aviso de contraseñas de Chrome:** la contraseña pública de SauceDemo (`secret_sauce`) figura en filtraciones de datos, y Chrome muestra un cartel "Cambia tu contraseña" que bloquea la página y hace fallar o demorar los tests. Tanto el fixture de Pytest como la suite BDD abren Chrome con el gestor de contraseñas desactivado (`ChromeOptions` en `tests/conftest.py` y `features/environment.py`).
- **Esperas explícitas:** las acciones que hacen clic después de cambiar de página (`agregar_producto`, `ir_al_carrito`) esperan a que el botón esté listo (`element_to_be_clickable`). En CI la página cambia de URL antes de que los botones estén disponibles, y sin esa espera los tests fallaban de forma intermitente.
- **Reporte HTML de Behave vacío en Windows:** `behave-html-formatter` escribe el reporte pero no cierra el archivo, y en Windows quedaba en 0 bytes. `features/environment.py` aplica una corrección que cierra el archivo al terminar.
- **Escenarios independientes:** como Behave usa un solo navegador para toda la suite, el hook `before_scenario` borra cookies y `localStorage` antes de cada escenario, para que ninguno herede la sesión o el carrito del anterior.

## Estructura del proyecto

```
├── .github/
│   └── workflows/
│       └── ci.yml           # pipeline de GitHub Actions
├── pages/                   # Page Objects: locators y acciones de cada pantalla
│   ├── __init__.py
│   ├── login_page.py
│   ├── inventory_page.py
│   └── cart_page.py
├── tests/                   # Tests de UI (Selenium)
│   ├── conftest.py          # fixture del driver (headless en CI) y hook de capturas en fallos
│   ├── test_1_login.py
│   ├── test_2_catalogo.py
│   ├── test_3_carrito.py
│   ├── test_login_csv.py    # login parametrizado con datos/login.csv
│   └── test_carrito_json.py # carrito parametrizado con datos/productos.json
├── tests_api/               # Tests de API (requests)
│   ├── __init__.py
│   ├── test_login_api.py
│   ├── test_users_api.py
│   ├── test_create_user_api.py
│   └── test_post_lifecycle.py  # POST → PATCH → DELETE con Faker
├── datos/                   # Datos de prueba externos
│   ├── login.csv
│   └── productos.json
├── utils/
│   ├── helpers.py           # función de login reutilizable
│   ├── datos.py             # lectura de CSV y JSON
│   ├── api_utils.py         # URL base y headers (API key) para los tests de API
│   └── logger.py            # logger centralizado que escribe en logs/suite.log
├── features/                # Suite BDD (Behave)
│   ├── login.feature        # escenarios de login (@ui, @smoke)
│   ├── cart.feature         # escenarios de carrito (@ui, @regression)
│   ├── environment.py       # hooks: navegador (headless en CI), sesión limpia, capturas, cierre
│   └── steps/
│       ├── login_steps.py   # pasos de login (usan LoginPage e InventoryPage)
│       └── cart_steps.py    # pasos de carrito (usan LoginPage e InventoryPage)
├── tests_behave/
│   └── test_behave_suite.py # ejecuta Behave desde Pytest (@smoke y @regression)
├── reports/                 # reportes HTML/JSON y capturas (screens/)
├── logs/                    # log de ejecución (suite.log)
├── conftest.py              # hook que define el título del reporte
├── pytest.ini               # opciones por defecto, reporte HTML, metadatos y markers (smoke, api, e2e, bdd, regression)
├── behave.ini               # configuración de Behave (idioma, tags por defecto, ruta, formato html)
├── requirements.txt         # dependencias del proyecto
└── .gitignore
```
