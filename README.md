# Generador Congruencial Lineal (GLC) - Simulación

Este proyecto consiste en una aplicación de escritorio interactiva desarrollada en Python con una interfaz gráfica basada en `tkinter`. Su propósito es simular un **Generador Congruencial Lineal (GLC)** para la obtención de números pseudoaleatorios y verificar la calidad del generador mediante pruebas matemáticas y estadísticas.

El generador está configurado y optimizado para cumplir con los requisitos académicos de generación de secuencias de números aleatorios (con la sugerencia de generar al menos $4096$ números con un periodo completo).

<img width="1359" height="695" alt="glc_gif" src="https://github.com/user-attachments/assets/e6c9a5fc-e612-4669-afe0-be1347a9ace6" />

## Características Principales

1. **Algoritmo de Generación (GLC):**
   Implementa la relación de recurrencia estándar:
   $$X_{i+1} = (a \cdot X_i + c) \pmod m$$
   Donde:
   - $X_0$ es la semilla inicial ($X_0 \ge 0$).
   - $a$ es el multiplicador ($a > 0$).
   - $c$ es el incremento ($c \ge 0$).
   - $m$ es el módulo ($m > 0$).

2. **Normalización de Resultados:**
   Calcula la secuencia normalizada $U_i$ en el intervalo $[0, 1)$ a partir de los valores enteros generados:
   $$U_i = \frac{X_i}{m}$$

3. **Validación del Teorema de Hull-Dobell:**
   Evalúa automáticamente si el generador tendrá **periodo completo** ($periodo = m$) antes de iniciar la generación:
   - **Condición 1:** $c$ y $m$ son primos relativos ($\text{MCD}(c, m) = 1$).
   - **Condición 2:** $a - 1$ es divisible por todos los factores primos de $m$.
   - **Condición 3:** Si $m$ es divisible por 4, entonces $a - 1$ también debe ser divisible por 4.

4. **Estadísticas en Tiempo Real:**
   - **Periodo Detectado:** Determina la longitud exacta de la secuencia antes de que se repita un número.
   - **Promedio de la muestra ($U_i$):** Permite verificar la cercanía al promedio teórico esperado ($0.5$).
   - **Varianza de la muestra ($U_i$):** Permite comprobar la dispersión con respecto al valor teórico esperado ($1/12 \approx 0.083333$).

5. **Herramientas de la Interfaz Gráfica:**
   - Carga rápida de parámetros sugeridos optimizados para un periodo completo de exactamente $4096$.
   - Visualización de la secuencia generada en una tabla dinámica (mostrando hasta los primeros 5000 elementos para optimizar rendimiento).
   - Botón para exportar el reporte completo de simulación (parámetros, resultados matemáticos, estadísticas y la lista completa de números) a un archivo `.txt`.

---

## Estructura del Proyecto

*   **[generator_gui.py](file:///c:/Users/artur/PythonProyectos/generator_gui.py):** Archivo principal de la aplicación. Contiene tanto la lógica de cálculo matemático (algoritmo de Euclides para MCD, factorización prima, teorema de Hull-Dobell) como el diseño de la interfaz gráfica usando Tkinter con una hoja de estilos de tonos oscuros y modernos.

---

## Requisitos de Ejecución

Para ejecutar la aplicación, solo necesitas contar con **Python 3.x** instalado en tu sistema, ya que utiliza únicamente librerías de la biblioteca estándar de Python (`math`, `tkinter`).

### Ejecución de la aplicación

Abre una terminal o consola de comandos en el directorio del proyecto y ejecuta:

```bash
python generator_gui.py
```

---

## Uso de la Aplicación

1. **Configuración de Parámetros:**
   Introduce los valores para $X_0$ (Semilla), $a$ (Multiplicador), $c$ (Incremento) y $m$ (Módulo).
   *   *Opcional:* Puedes hacer clic en **"Cargar Sugeridos (Periodo 4096)"** para rellenar de forma automática los campos con un caso de prueba ideal: $X_0 = 17$, $a = 201$, $c = 1537$, y $m = 4096$.
2. **Generación:**
   Presiona **"Generar Secuencia"**. La aplicación validará las condiciones de Hull-Dobell, calculará las estadísticas básicas del generador y cargará los resultados en la tabla.
3. **Exportación:**
   Si deseas guardar el reporte de la simulación en un archivo externo para su entrega o análisis posterior, haz clic en **"Guardar en Archivo..."**, elige una ruta y nombre para el reporte `.txt`.
