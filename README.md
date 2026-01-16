# Dashboard de Predicción de Fuga (Churn)

Este proyecto es un tablero interactivo construido con **Streamlit** para monitorear el riesgo de fuga (Churn) de clientes. Permite visualizar predicciones y analizar datos para la toma de decisiones.

## Características

- Visualización de clientes con alto riesgo de fuga.
- Interfaz interactiva para filtrar y explorar datos.
- Configuración dual: base de datos SQLite local para desarrollo y soporte para conexión a bases de datos en producción.

## Requisitos Previos

- Python 3.8 o superior.
- Git (opcional, para clonar el repositorio).

## Configuración del Entorno

Sigue estos pasos para configurar el proyecto en tu máquina local utilizando un entorno virtual.

### 1. Clonar el repositorio (Opcional)

Si aún no tienes el código, clónalo en tu máquina:

```bash
git clone <url-del-repositorio>
cd frontend
```

### 2. Crear un Entorno Virtual

Es recomendable usar un entorno virtual para aislar las dependencias del proyecto.

**En Windows:**

```bash
python -m venv venv
```

**En macOS / Linux:**

```bash
python3 -m venv venv
```

### 3. Activar el Entorno Virtual

Antes de instalar las librerías, debes activar el entorno.

**En Windows:**

```bash
.\venv\Scripts\Activate
```

**En macOS / Linux:**

```bash
source venv/bin/activate
```

Una vez activado, verás `(venv)` al inicio de tu línea de comando.

### 4. Instalar Dependencias

Instala las librerías necesarias listadas en `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Configuración

El proyecto utiliza variables de entorno. Asegúrate de crear un archivo `.env` en la raíz del proyecto si es necesario para tu configuración (por ejemplo, credenciales de base de datos para producción).

```bash
# Ejemplo de contenido .env
# DB_CONNECTION_STRING=...
```

## Ejecución

Para iniciar el dashboard de Streamlit, ejecuta el siguiente comando:

```bash
streamlit run streamlit_dashboard.py
```

El navegador debería abrirse automáticamente en `http://localhost:8501`.

## Pruebas y Validación

El proyecto incluye un conjunto de pruebas automatizadas utilizando `pytest` para garantizar la integridad de la lógica de procesamiento de datos.

### Ejecución de Pruebas

Para ejecutar la suite completa de pruebas, utiliza el siguiente comando en tu terminal:

```bash
pytest test_dashboard.py
```

### Descripción de los Casos de Prueba

El archivo `test_dashboard.py` valida la función core `process_churn_data`. A continuación se detallan los escenarios probados:

1.  **`test_process_churn_data_basic`**
    *   **Objetivo:** Verificar el flujo estándar de procesamiento.
    *   **Acciones:**
        *   Filtra clientes con `prediction = 1` (Churn).
        *   Convierte la probabilidad de 0-1 a porcentaje 0-100.
        *   Ordena los resultados por probabilidad de manera descendente.
    *   **Validaciones:**
        *   El conteo de clientes en riesgo es correcto.
        *   El DataFrame resultante tiene el tamaño esperado.
        *   El orden de los registros respeta la prioridad de riesgo.
        *   El cálculo del promedio de probabilidad es exacto.

2.  **`test_process_churn_data_empty`**
    *   **Objetivo:** Validar la robustez ante datasets vacíos.
    *   **Escenario:** Se pasa un DataFrame sin filas pero con la estructura de columnas correcta.
    *   **Validaciones:** Retorno de DataFrame vacío, conteo en 0 y promedio en 0.0.

3.  **`test_process_churn_data_no_churn`**
    *   **Objetivo:** Verificar el comportamiento cuando no hay riesgos detectados.
    *   **Escenario:** Todos los clientes tienen `prediction = 0`.
    *   **Validaciones:** Retorno de DataFrame vacío, conteo en 0 y promedio en 0.0, asegurando que no se reporten falsos positivos.

### Posibles Errores y Solución de Problemas

Si las pruebas fallan, `pytest` indicará `FAILED` junto con el motivo. Aquí los errores más comunes relacionados con la lógica:

*   **`AssertionError`**: Indica que el resultado obtenido no coincide con el esperado.
    *   _Causa probable:_ Cambios en la lógica de cálculo (ej. cambio en la fórmula de porcentaje o criterio de filtro) que rompen las expectativas definidas en los tests.
*   **`KeyError`**: Si la función intenta acceder a una columna que no existe en el DataFrame de prueba.
    *   _Causa probable:_ Se modificaron los nombres de columnas en el código principal (`streamlit_dashboard.py`) pero no se actualizó el diccionario de datos simulados en los tests.
*   **`ModuleNotFoundError`**: Si no se encuentra el módulo a probar.
    *   _Causa probable:_ El entorno virtual no está activado, `pytest` no está instalado, o el archivo `streamlit_dashboard.py` no está en el directorio correcto.
