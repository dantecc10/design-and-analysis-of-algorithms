# Reporte del Código Python — Cinco algoritmos para el Fontanero Diligente

## 1. Portada

- Materia: Análisis y Diseño de Algoritmos (ISCO 201-003)
- Actividad: Exposición de las implementaciones en Python del proyecto en equipo
- Tema: El Fontanero Diligente — fuerza bruta, voraz SPT, vuelta atrás, regla de Smith y dos fontaneros en paralelo
- Alumnos: Dante Castelán Carpinteyro (Matrícula 202320271) y Yoshua Rameli Adán Pérez (Matrícula 202321119)
- Docente: Mtra. Irene Olaya Ayaquica Martínez
- Fecha: 7 de diciembre de 2026
- Lenguaje: Python 3.12.3 sobre Linux x86_64 (núcleo 7.1.5, glibc 2.39)
- Código: `team-project/src/fontanero_solvers.py` (176 líneas), `team-project/src/benchmark_reporte.py` (191 líneas)
- Evidencia: `team-project/reporte/evidencia_benchmark.txt`
- Documentación complementaria: `CODE.md`, `GUIA_ESTUDIO.md`, `GUIA_DE_USO.md`
- Estado del reporte: actualizado al código actual y a la ejecución real del equipo.

## 2. Objetivo

Exponer el código Python del proyecto explicando con palabras propias cómo funciona cada algoritmo y cómo se ejecuta. Metas concretas:

1. Recorrer los cinco solvers de `fontanero_solvers.py` en el mismo orden en que aparecen en el archivo y explicar cada función propia.
2. Explicar el script `benchmark_reporte.py`: generación de instancias, medición, tablas y oráculos de verificación.
3. Dar los comandos exactos de ejecución, tanto para llamar a un solver suelto como para reproducir el benchmark completo.
4. Mostrar la salida real obtenida en el equipo y leerla línea por línea.
5. Explicar por qué el voraz es óptimo, por qué la cota de la vuelta atrás poda la raíz y por qué Smith y dos fontaneros tienen objetivos distintos.
6. Señalar los errores de medición y de verificación que se detectaron y cómo se corrigieron.

`tsp_solvers.py` queda fuera de esta exposición: resuelve el Agente Viajero, un problema distinto. Se menciona solo porque su técnica de ramificación y poda inspiró la revisión del código C++ de Yoshua.

## 3. Instrucciones de la actividad

El `task.md` del proyecto pide identificar, analizar y formalizar las técnicas de diseño aplicables al problema elegido, y el `PLAN_DE_TRABAJO.md` asigna a Dante la implementación de algoritmos de referencia en Python y a Yoshua la ejecución de pruebas empíricas. La consigna que se atiende aquí es:

> Explicar con nuestras palabras el código o algoritmo que hicimos, mostrando cómo funciona el programa y acompañando la evidencia de ejecución real.

La estrategia seguida fue conservar los cinco solvers ya escritos en `src/fontanero_solvers.py` y construir un script de medición separado, `src/benchmark_reporte.py`, que no modifica los algoritmos. Así la exposición puede centrarse en el código existente y la medición es reproducible con una sola orden.

## 4. Requisitos y entorno

- Sistema operativo: Linux, núcleo `7.1.5-76070105-generic`, glibc 2.39.
- Python: 3.12.3, sin dependencias externas; solo módulos de la biblioteca estándar.
- Módulos usados en los solvers: `itertools` (permutaciones), `time` (medición en el benchmark original) y `typing` (anotaciones `List`, `Tuple`, `Dict`).
- Módulos usados en el benchmark: `itertools`, `os`, `platform`, `random`, `statistics`, `time` y `typing.Callable`.
- Reloj: `time.perf_counter()`, monotónico y de alta resolución, adecuado para duraciones cortas.
- Instancias: semilla `42`, cinco repeticiones por celda, mediana de las cinco muestras.
- Entradas deterministas: duraciones en `[5.0, 120.0]` minutos y prioridades en `[1.0, 5.0]`.
- Tamaños: `n = 4, 5, 6, 8, 10` para los cinco algoritmos; `n = 20, 30, 100, 1000, 10000, 100000` solo para los polinomiales.
- Ejecución de un solver suelto. Hay **un script por algoritmo** en `src/`, cada uno con su propio `main` y `argparse`:

```bash
cd team-project/src
python3 solver_voraz.py 15 8 30 10 5
python3 solver_fuerza_bruta.py 15 8 30 10 5
python3 solver_backtracking.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
```

- Los runners solo importan `fontanero_solvers.py`; no modifican los algoritmos. Smith exige `--pesos` y el caso paralelo acepta `-m` con valor por defecto 2.

- Ejecución del benchmark completo:

```bash
cd team-project/src
python3 benchmark_reporte.py
```

- Guardado de la evidencia:

```bash
cd team-project/src
python3 benchmark_reporte.py | tee ../reporte/evidencia_benchmark.txt
```

## 5. Implementación realizada

### 5.1 `fontanero_solvers.py`, líneas 1-21: cabecera e importaciones

```python
"""
Módulo de Solución del Problema del Fontanero Diligente
...
Técnicas implementadas:
1. Fuerza Bruta: O(n * n!)
2. Algoritmo Voraz (SPT): Theta(n log n)
3. Vuelta Atrás (Backtracking con poda por cota inferior): O(n!) peor caso
4. Generalización con Prioridades/Pesos (Regla de Smith): Theta(n log n)
5. Generalización con Múltiples Fontaneros: Theta(n log n)
"""

import itertools
import time
from typing import List, Tuple, Dict
```

- **`itertools`** — generates las permutaciones en la fuerza bruta.
- **`time`** — se usa en el módulo original para medir; en el benchmark nuevo se prefiere `perf_counter` directamente.
- **`typing`** — `List`, `Tuple` y `Dict` hacen explícitos los tipos de entrada y salida; no cambian el comportamiento en tiempo de ejecución.

### 5.2 `calcular_tiempo_espera_total`, líneas 24-34

```python
def calcular_tiempo_espera_total(orden: List[int], tiempos: List[float]) -> float:
    n = len(orden)
    w_total = 0.0
    for i, idx in enumerate(orden):
        peso = n - i
        w_total += peso * tiempos[idx]
    return w_total
```

- **Línea de inicio:** 24.
- **Propósito:** calcular $W(\pi)=\sum_{i=1}^{n}(n-i+1)t_{\pi_i}$ para un orden dado de índices de tarea.
- **Parámetros:** `orden`, lista de índices en el orden de atención; `tiempos`, lista de duraciones.
- **Valor de retorno:** `float`, la suma acumulada de espera.
- **Papel concreto:** es la función de costo compartida por los tres solvers del problema base.
- **Cómo funciona:** `enumerate` recorre el orden desde cero; en la posición `i` el peso es `n - i` (equivalente a $n-(i+1)+1$). Cada producto `peso * tiempos[idx]` se acumula en `w_total`.

### 5.3 `fuerza_bruta_fontanero`, líneas 37-57

```python
indices = list(range(n))
mejor_espera = float('inf')
mejor_orden = []
for perm in itertools.permutations(indices):
    espera = calcular_tiempo_espera_total(list(perm), tiempos)
    if espera < mejor_espera:
        mejor_espera = espera
        mejor_orden = list(perm)
return mejor_espera, mejor_orden
```

- **Línea de inicio:** 37.
- **Propósito:** enumerar las $n!$ permutaciones y quedarse con la de menor $W$.
- **Parámetros:** `tiempos`, duraciones; devuelve `(costo, orden de índices)`.
- **Cómo funciona:** `itertools.permutations` entrega cada reordenación de `range(n)`; para cada una se calcula el costo con la función anterior y se conserva la mejor. El caso `n == 0` se devuelve de inmediato como `(0.0, [])`.
- **Papel en la exposición:** es el oráculo. Gracias a ella se puede afirmar que los otros dos solvers del problema base alcanzan el óptimo exacto en instancias pequeñas.

### 5.4 `voraz_fontanero`, líneas 60-76

```python
ordenado = sorted(enumerate(tiempos), key=lambda x: x[1])
mejor_orden = [idx for idx, _ in ordenado]
mejor_espera = calcular_tiempo_espera_total(mejor_orden, tiempos)
return mejor_espera, mejor_orden
```

- **Línea de inicio:** 60.
- **Propósito:** aplicar la regla SPT (*Shortest Processing Time First*).
- **Cómo funciona:** `enumerate(tiempos)` produce pares `(índice, duración)`; `sorted(..., key=lambda x: x[1])` los ordena por la duración sin tocar el índice original; la comprensión de lista recupera solo los índices. Después se calcula el costo con la función compartida.
- **Detalle importante:** devuelve **índices**, no duraciones, de modo que se conserva la identidad de cada reparación aunque dos tareas tengan la misma duración.
- **Complejidad:** `sorted` hace $\Theta(n\log n)$ comparaciones; el cálculo del costo añade $\Theta(n)$.

### 5.5 `backtracking_fontanero`, líneas 79-133

Tiene dos funciones anidadas. La primera es la cota inferior:

```python
def cota_inferior_parcial(ruta_parcial: List[int], visitados: set) -> float:
    k = len(ruta_parcial)
    costo_fijado = 0.0
    for i, idx in enumerate(ruta_parcial):
        costo_fijado += (n - i) * tiempos[idx]
    no_visitados = [tiempos[i] for i in range(n) if i not in visitados]
    no_visitados.sort()
    for j, t in enumerate(no_visitados):
        costo_fijado += (n - (k + j)) * t
    return costo_fijado
```

- **Propósito:** estimar por debajo el costo final alcanzable desde un prefijo.
- **Cómo funciona:** suma el costo exacto ya comprometido por el prefijo y, para las tareas pendientes, simula el mejor escenario posible: ordenarlas por SPT y asignarles los coeficientes restantes $n-k, n-k-1,\dots,1$. Esa cota es **ajustada**, porque se alcanza realmente completando con SPT.

La segunda es la búsqueda recursiva:

```python
mejor_espera, mejor_orden = voraz_fontanero(tiempos)

def backtrack(etapa: int, ruta_actual: List[int], visitados: set):
    if etapa == n:
        costo = calcular_tiempo_espera_total(ruta_actual, tiempos)
        if costo < mejor_espera_global[0]:
            mejor_espera_global[0] = costo
            mejor_orden_global[0] = list(ruta_actual)
        return
    lb = cota_inferior_parcial(ruta_actual, visitados)
    if lb >= mejor_espera_global[0]:
        return
    for cand in range(n):
        if cand not in visitados:
            visitados.add(cand)
            backtrack(etapa + 1, ruta_actual + [cand], visitados)
            visitados.remove(cand)
```

- **Línea de inicio:** 79; `backtrack` en la 112.
- **Propósito:** construir la secuencia por etapas, podando ramas que no pueden mejorar la mejor solución conocida.
- **Cómo funciona, paso a paso:**
  1. Se siembra `mejor_espera` con la solución voraz (línea 89).
  2. Si la etapa llegó a `n`, se calcula el costo de la hoja y se actualiza el mejor global si es menor.
  3. Antes de expandir, se calcula `lb`. Si `lb >= mejor_espera_global[0]`, se descarta la rama.
  4. Se prueba cada candidato no visitado; se marca, se llama recursivamente con la ruta ampliada y se desmarca al volver.
- **Por qué es rápido en la práctica:** la cota de la raíz reconstruye exactamente el orden SPT, que ya es la semilla. Por eso `lb >= mejor` se cumple en la primera comparación y la búsqueda se poda en la raíz. El peor caso sigue siendo factorial si la semilla no fuera óptima.

### 5.6 `voraz_fontanero_con_pesos`, líneas 136-153

```python
ordenado = sorted(range(n), key=lambda i: tiempos[i] / pesos[i])
tiempo_acumulado = 0.0
costo_ponderado_total = 0.0
for idx in ordenado:
    tiempo_acumulado += tiempos[idx]
    costo_ponderado_total += pesos[idx] * tiempo_acumulado
return costo_ponderado_total, ordenado
```

- **Línea de inicio:** 136.
- **Propósito:** aplicar la regla de Smith cuando cada cliente tiene una prioridad $w_i$.
- **Cómo funciona:** la clave de ordenación es el cociente $t_i/w_i$, de menor a mayor. Después se acumula el tiempo transcurrido y se suma $w_i \cdot C_i$ para cada tarea.
- **Objetivo distinto:** aquí se minimiza $\sum w_i C_i$, no $W(\pi)$. Por eso el costo de esta tabla no se compara con el del problema base.

### 5.7 `voraz_multiples_fontaneros`, líneas 156-176

```python
ordenados = sorted(enumerate(tiempos), key=lambda x: x[1])
asignaciones = {k: [] for k in range(m)}
for i, (idx, t) in enumerate(ordenados):
    fontanero_id = i % m
    asignaciones[fontanero_id].append(idx)

espera_total = 0.0
for f_id, tareas in asignaciones.items():
    k = len(tareas)
    for j, t_idx in enumerate(tareas):
        espera_total += (k - j) * tiempos[t_idx]
return espera_total, asignaciones
```

- **Línea de inicio:** 156.
- **Propósito:** distribuir las reparaciones entre $m$ cuadrillas idénticas.
- **Cómo funciona:** se ordena por SPT y se reparten en *round-robin* con `i % m`. Como la lista entrante ya está ordenada, cada cuadrilla recibe sus tareas en orden SPT, que es el orden óptimo dentro de esa cuadrilla.
- **Objetivo distinto:** se minimiza $\sum_j C_j$ sobre máquinas paralelas, no $W(\pi)$ de una sola máquina.
- **Retorno:** `(espera_total, {fontanero: [índices]})`.

### 5.8 `benchmark_reporte.py`, líneas 1-38: cabecera, importaciones y constantes

```python
SEED = 42
REPETICIONES = 5
N_CHICOS = [4, 5, 6, 8, 10]
N_GRANDES = [20, 30, 100, 1000, 10000, 100000]
```

- **`SEED`** fija la generación de instancias; con la misma semilla, los tiempos son idénticos en cada corrida.
- **`REPETICIONES`** evita que una sola muestra atípica decida el resultado.
- **`N_CHICOS`** incluye los tamaños donde la fuerza bruta es medible; **`N_GRANDES`** los tamaños donde solo tienen sentido los algoritmos polinomiales.

### 5.9 `generar_tiempos` y `generar_pesos`, líneas 41-50

```python
def generar_tiempos(n: int) -> List[float]:
    rng = random.Random(SEED + n)
    return [round(rng.uniform(5.0, 120.0), 1) for _ in range(n)]

def generar_pesos(n: int) -> List[float]:
    rng = random.Random(SEED + 1000 + n)
    return [round(rng.uniform(1.0, 5.0), 1) for _ in range(n)]
```

- Cada tamaño `n` tiene su propio generador, así que las instancias no se repiten entre tamaños.
- Se usa `Random(SEED + n)` en vez de `random.seed()` global para no afectar otras partes del programa.
- Los pesos usan `SEED + 1000 + n` para no colisionar con las duraciones.

### 5.10 `medir` y `fmt`, líneas 53-72

```python
def medir(func: Callable, *args, repeticiones: int = REPETICIONES) -> float:
    muestras = []
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        func(*args)
        muestras.append((time.perf_counter() - inicio) * 1000.0)
    return statistics.median(muestras)
```

- **Propósito:** medir solo la llamada al solver. La generación de la instancia ocurre fuera, en `main`.
- **Cómo funciona:** cinco muestras, conversión a milisegundos y mediana. Usar la mediana en lugar de la media evita que una pausa del sistema inflame el promedio.
- **`fmt`** decide cuántos decimales mostrar según la magnitud y convierte a segundos cuando el valor supera 1000 ms; así la tabla no mezcla unidades confusas.

### 5.11 `verificar_smith`, líneas 75-87

```python
for perm in itertools.permutations(range(n)):
    acumulado = 0.0
    costo = 0.0
    for idx in perm:
        acumulado += tiempos[idx]
        costo += pesos[idx] * acumulado
    mejor = min(mejor, costo)
obtenido, _ = voraz_fontanero_con_pesos(tiempos, pesos)
return abs(obtenido - mejor) < 1e-6
```

Enumera las $n!$ permutaciones, calcula el objetivo ponderado de cada una y compara con el resultado del solver. Se usa hasta `n = 7`.

### 5.12 `verificar_multiples`, líneas 90-112

```python
for asignacion in itertools.product(range(m), repeat=n):
    costo = 0.0
    for maquina in range(m):
        trabajos = sorted(
            tiempos[idx] for idx, destino in enumerate(asignacion)
            if destino == maquina
        )
        acumulado = 0.0
        for tarea in trabajos:
            acumulado += tarea
            costo += acumulado
    mejor = min(mejor, costo)
```

- Enumera las $m^n$ asignaciones de tareas a cuadrillas.
- **El detalle crítico:** dentro de cada cuadrilla se ordenan las tareas con `sorted`, porque el orden óptimo interno es SPT. Sin ese `sorted`, el oráculo sobreestima el costo y reporta falsamente que el algoritmo falla. Este error se detectó y corrigió durante la revisión.
- La comparación final usa una tolerancia de `1e-6` por arithmetic de punto flotante.

### 5.13 `main`, líneas 115-191

Imprime primero la identificación del entorno y después cuatro tablas:

1. **Tabla 1**, problema base en `n` pequeño: fuerza bruta, vuelta atrás, voraz y columna de optimalidad.
2. **Tabla 2**, escalabilidad: vuelta atrás y voraz en `n` grande, más el costo óptimo.
3. **Tabla 3**, generalizaciones: Smith y dos fontaneros, con sus costos propios.
4. **Tabla 4**, verificación exhaustiva de Smith y del caso paralelo.

El bloque final `if __name__ == "__main__": main()` permite importar el módulo sin ejecutar el benchmark.

## 6. Diagramas de flujo

### 6.1 Flujo completo del programa

```mermaid
flowchart TD
    A[Inicio] --> B[Imprimir entorno y semilla]
    B --> C[Tabla 1: n pequeño con los cinco solvers]
    C --> D[Tabla 2: escalabilidad del problema base]
    D --> E[Tabla 3: generalizaciones]
    E --> F[Tabla 4: verificacion exhaustiva]
    F --> G[Fin]
```

### 6.2 Flujo de la vuelta atrás

```mermaid
flowchart TD
    A[Sembrar mejor con voraz] --> B[Calcular cota del prefijo]
    B --> C{La cota alcanza al mejor costo}
    C -->|Si| D[Poda de la rama]
    C -->|No| E{La etapa llego a n}
    E -->|Si| F[Calcular costo de la hoja]
    F --> G{El costo es menor al mejor}
    G -->|Si| H[Actualizar mejor]
    G -->|No| I[Volver]
    E -->|No| J[Probar cada candidato no visitado]
    J --> B
    H --> I
    D --> I
```

### 6.3 Flujo de la medición

```mermaid
flowchart TD
    A[Generar instancia con semilla fija] --> B[Llamar al solver cinco veces]
    B --> C[Convertir cada muestra a milisegundos]
    C --> D[Tomar la mediana]
    D --> E[Formatear segun magnitud]
    E --> F[Imprimir fila de la tabla]
```

### 6.4 Flujo de la verificacion del caso paralelo

```mermaid
flowchart TD
    A[Enumerar las 2^n asignaciones] --> B[Agrupar tareas por cuadrilla]
    B --> C[Ordenar cada cuadrilla por SPT]
    C --> D[Acumular finalizaciones]
    D --> E[Tomar el minimo]
    E --> F{El solver alcanza el minimo}
    F -->|Si| G[Validado]
    F -->|No| H[Revisar oraculo y algoritmo]
```

## 7. Ejecución

Compilación de los programas C++ del compañero, que sirve de comparación conceptual pero no se incluye en las tablas de este reporte:

```bash
cd team-project/code
g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp -o fd
printf '5\n15 8 30 10 5\n' | ./fd
```

Ejecución de un solver suelto, uno por uno:

```bash
cd team-project/src
python3 solver_voraz.py 15 8 30 10 5
python3 solver_fuerza_bruta.py 15 8 30 10 5
python3 solver_backtracking.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
```

Salida real del voraz:

```text
Tecnica       : Voraz SPT (Theta(n log n))
Entrada       : [15.0, 8.0, 30.0, 10.0, 5.0]
Orden opto (indices) : [4, 1, 3, 0, 2]
Duraciones en orden  : [5.0, 8.0, 10.0, 15.0, 30.0]
Costo W(pi)   : 147.0 minutos
Tiempo        : 0.0179 ms
```

Se lee así: el costo mínimo es 147.0 minutos y el orden de atención son los índices 4, 1, 3, 0 y 2, que corresponden a las duraciones 5, 8, 10, 15 y 30. La fuerza bruta y la vuelta atrás imprimen la misma secuencia y el mismo costo; Smith imprime `Costo suma w_i*C_i : 261.0` y dos fontaneros `Costo suma C_j : 96.0`, que son objetivos distintos.

Ejecución del benchmark completo:

```bash
cd team-project/src
python3 benchmark_reporte.py
```

Salida real obtenida en el equipo, tomada de la corrida completa:

```text
================================================================================================
   BENCHMARK REPRODUCIBLE — PROBLEMA DEL FONTANERO DILIGENTE (PYTHON)
================================================================================================
Sistema operativo : Linux-7.1.5-76070105-generic-x86_64-with-glibc2.39
Procesador        : x86_64
Nucleos logicos   : 16
Python            : 3.12.3
Semilla           : 42   Repeticiones por celda: 5
Medida            : mediana de time.perf_counter() sobre la llamada al solver
================================================================================================

TABLA 1. Problema base — objetivo W(pi) = suma de tiempos acumulados
| n | Fuerza bruta (ms) | Vuelta Atras (ms) | Voraz SPT (ms) | Optimo verificado |
|---:|---:|---:|---:|:---:|
| 4 | 0.0290 | 0.0097 | 0.0030 | Si |
| 5 | 0.1467 | 0.0143 | 0.0057 | Si |
| 6 | 0.9765 | 0.0103 | 0.0036 | Si |
| 8 | 68.863 | 0.0301 | 0.0045 | Si |
| 10 | 2.002 s | 0.0072 | 0.0016 | Si |

TABLA 2. Escalabilidad del problema base (solo algoritmos polinomiales)
| n | Vuelta Atras (ms) | Voraz SPT (ms) | Costo optimo W(pi) |
|---:|---:|---:|---:|
| 20 | 0.0087 | 0.0026 | 9178.7 |
| 30 | — | 0.0036 | 21389.4 |
| 100 | — | 0.0118 | 203928.2 |
| 1000 | — | 0.1417 | 21517102.2 |
| 10000 | — | 2.240 | 2158881724.3 |
| 100000 | — | 95.009 | 217391801553.3 |

TABLA 3. Generalizaciones — objetivos distintos a W(pi)
| n | Regla de Smith (ms) | 2 fontaneros (ms) | Costo Smith | Costo 2 fontaneros |
|---:|---:|---:|---:|---:|
| 4 | 0.000731 | 0.0017 | 1781.1 | 458.5 |
| 5 | 0.000821 | 0.0014 | 1710.0 | 454.6 |
| 6 | 0.000862 | 0.0016 | 2593.0 | 557.5 |
| 8 | 0.0010 | 0.0018 | 5084.2 | 860.2 |
| 10 | 0.0012 | 0.0021 | 8546.0 | 1722.4 |
| 20 | 0.0022 | 0.0035 | 20571.8 | 4918.7 |
| 30 | 0.0029 | 0.0049 | 53678.9 | 11178.1 |
| 100 | 0.0098 | 0.0147 | 527718.2 | 103498.6 |
| 1000 | 0.1136 | 0.1786 | 59018516.2 | 10774094.1 |
| 10000 | 1.935 | 2.831 | — | — |
| 100000 | 89.661 | 116.575 | — | — |

TABLA 4. Verificacion de optimalidad por enumeracion exhaustiva
| n | Smith = optimo (n! permutaciones) | 2 fontaneros = optimo (2^n asignaciones) |
|---:|:---:|:---:|
| 4 | Si | Si |
| 5 | Si | Si |
| 6 | Si | Si |
| 7 | Si | Si |

================================================================================================
FIN DEL BENCHMARK
================================================================================================
```

Las primeras seis líneas se leen así:

- `Nucleos logicos : 16` — lo que informa `os.cpu_count()`. En este equipo son 16 CPU lógicas sobre 8 núcleos físicos con SMT; este dato solo contextualiza la máquina, no interviene en los algoritmos.
- `Semilla 42` — garantiza que las instancias sean las mismas en todas las corridas.
- `5 repeticiones` — cada celda es la mediana de cinco llamadas al solver.
- `Medida ... sobre la llamada al solver` — la generación de datos y la impresión quedan fuera del cronómetro, igual que en el C++ de Yoshua.

Pruebas adicionales útiles:

```bash
cd team-project/src
python3 - << 'PY'
from fontanero_solvers import *
t = [60.0, 5.0, 20.0, 10.0, 35.0]
print("fuerza bruta :", fuerza_bruta_fontanero(t))
print("voraz SPT    :", voraz_fontanero(t))
print("vuelta atras :", backtracking_fontanero(t))
print("Smith        :", voraz_fontanero_con_pesos(t, [1.0, 3.0, 2.0, 1.0, 5.0]))
print("2 fontaneros :", voraz_multiples_fontaneros(t, 2))
PY
```

Los tres solvers del problema base deben devolver el mismo costo, 255.0 minutos, con el orden `[1, 3, 2, 4, 0]` (duraciones 5, 10, 20, 35 y 60).

## 8. Cumplimiento del enunciado

| Requisito | Cumplimiento |
|---|---|
| Explicar con palabras propias el código | Sección 5 recorre los cinco solvers y el benchmark función por función. |
| Incluir comandos de ejecución | Sección 4 y sección 7 muestran los comandos exactos para solvers y benchmark. |
| Mostrar ejecución real | Sección 7 contiene la salida completa, conservada de `evidencia_benchmark.txt`. |
| Explicar fragmentos de código | Cada función se presenta con su fragmento y una explicación de parámetros, retorno y pasos. |
| Diagramas Mermaid | Sección 6 tiene cuatro diagramas, sin signos de interrogación en los nodos de decisión. |
| Comparar técnicas de diseño | Tablas 1 a 3 comparan fuerza bruta, vuelta atrás, voraz y las dos generalizaciones. |
| Verificar la optimalidad | Tabla 4 y los oráculos de las líneas 75-112 de `benchmark_reporte.py`. |
| Documentar todas las funciones propias | `CODE.md` contiene el código numerado y el índice de funciones. |

## 9. Conceptos clave para la defensa

### 9.1 Por qué ordenar de menor a mayor es óptimo

Si una secuencia tiene dos tareas adjuntas con $a > b$, intercambiarlas cambia el costo solo en esas dos posiciones:

$$W(\pi)-W(\pi')=(n-k+1)a+(n-k)b-(n-k+1)b-(n-k)a=a-b>0.$$

Es decir, corregir cualquier inversión reduce estrictamente el costo. El orden sin inversiones es SPT y es el único óptimo.

### 9.2 Por qué la cota de la vuelta atrás es ajustada

Para un prefijo fijo, lo mejor que puede pasar con las tareas restantes es atenderlas en orden SPT. La cota calcula exactamente ese escenario, así que es alcanzable y nunca descarta una solución mejor. Por eso es segura para podar.

### 9.3 Por qué la vuelta atrás parece tan rápida

Porque se siembra con el resultado del voraz. Como la cota de la raíz reconstruye ese mismo orden, la condición de poda se cumple de inmediato. No es magia: es una consecuencia de que el voraz ya entregó el óptimo. Sin esa semilla, el recorrido exploraría ramas factoriales.

### 9.4 Por qué Smith y dos fontaneros no se comparan con $W(\pi)$

Smith minimiza $\sum w_i C_i$, donde un cliente urgente pesa más; dos fontaneros minimiza $\sum C_j$ sobre máquinas paralelas. Son problemas distintos con funciones objetivo distintas, así que sus costos viven en columnas separadas. Sí se comparan sus **tiempos**, porque ambos son $\Theta(n\log n)$.

### 9.5 Por qué mediana y cinco repeticiones

Un solo disparo puede caer en una pausa del sistema o en un cambio de frecuencia del procesador. La mediana de cinco muestras es robusta a valores atípicos y no necesita descartar datos a mano.

### 9.6 Por qué el oráculo paralelo debe ordenar dentro de cada cuadrilla

La primera versión de `verificar_multiples` mantenía el orden original de las tareas dentro de cada cuadrilla. Eso no representa el mejor horario posible: para un conjunto fijo de tareas asignadas a una máquina, el orden óptimo es SPT. Al añadir `sorted`, las cuatro instancias pasaron a coincidir. La lección es que el oráculo debe usar la misma estructura óptima que el algoritmo validado.

### 9.7 Por qué `tsp_solvers.py` no aparece en las tablas

Porque resuelve otro problema. Incluirlo sería mezclar dos funciones objetivo y dos conjuntos de instancias incomparables. Se conserva en `src/` como material de referencia para la técnica de ramificación y poda.

## 10. Conclusión

Los cinco solvers de `fontanero_solvers.py` funcionan y sus resultados son verificables. En el problema base, la fuerza bruta tardó 2.002 s con $n=10$ mientras el voraz tardó 0.0016 ms y resolvió $100\,000$ reparaciones en 95.009 ms. La vuelta atrás, gracias a la semilla voraz y a una cota ajustada, se comportó en la práctica como un ordenamiento, aunque su peor caso siga siendo factorial. Smith y dos fontaneros mantuvieron el orden $\Theta(n\log n)$ y sus óptimos se confirmaron por enumeración hasta $n=7$. Lo más importante para la exposición no son las cifras, sino poder explicar cada función del código y justificar por qué la regla SPT convierte una búsqueda de $n!$ permutaciones en un simple `sorted`.

## 11. Anexo A — Comandos usados

```bash
cd team-project/src
python3 solver_fuerza_bruta.py 15 8 30 10 5
python3 solver_voraz.py 15 8 30 10 5
python3 solver_backtracking.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
python3 benchmark_reporte.py
python3 benchmark_reporte.py | tee ../reporte/evidencia_benchmark.txt
python3 benchmark.py

cd ../code
g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp -o fd
printf '5\n15 8 30 10 5\n' | ./fd

cd ../reporte/codigo_python
python3 compilar_reporte.py
npx @marp-team/marp-cli plantilla_diapositivas_python.md --pdf --allow-local-files -o Presentacion_Codigo_Python.pdf
```

Las ejecuciones se hicieron desde `team-project/src` porque los runners importan los solvers por nombre de módulo. El PDF de este reporte se genera con `pandoc` y `xelatex` desde `team-project/reporte/codigo_python/`.
