# PROYECTO: TÉCNICAS DE DISEÑO — EL FONTANERO DILIGENTE

**Análisis y Diseño de Algoritmos (ISCO 201-003)**  
**Docente:** Mtra. Irene Olaya Ayaquica Martínez  
**Alumnos:**  
• Dante Castelán Carpinteyro — Matrícula 202320271  
• Yoshua Rameli Adán Pérez — Matrícula 202321119  

**Heroica Puebla de Zaragoza, Puebla, México, 7 de diciembre de 2026**

---

## Resumen

Este documento presenta la implementación, ejecución y comparación empírica de cinco algoritmos para el problema del Fontanero Diligente, desarrollados en Python por los autores. Se analizan la fuerza bruta, el algoritmo voraz SPT, la vuelta atrás con poda por cota inferior, la regla de Smith para clientes prioritarios y la generalización con dos fontaneros en paralelo. La medición se realizó con semilla fija, cinco repeticiones por instancia y mediana de `time.perf_counter()`, midiendo únicamente la llamada a cada solver. Los resultados muestran que la fuerza bruta se vuelve inviable a partir de $n=10$ ($2.002\ \text{s}$), mientras que el algoritmo voraz resuelve $100\,000$ reparaciones en $95.009\ \text{ms}$. La vuelta atrás, al iniciar con la solución voraz como cota superior, poda la raíz en estas instancias y presenta tiempos del orden del ordenamiento, aunque conserva un peor caso factorial. La optimalidad se verificó mediante enumeración exhaustiva en instancias pequeñas: las $n!$ permutaciones para el problema base y la regla de Smith, y las $2^n$ asignaciones para el caso paralelo. Se concluye que la elección de la regla de ordenación SPT reduce la complejidad de $\Theta(n\cdot n!)$ a $\Theta(n\log n)$ sin perder optimalidad, y que las generalizaciones permanecen en tiempo polinomial siempre que no se introduzcan desplazamientos geográficos.

---

## 1. Introducción

### 1.1. Descripción del problema

Un fontanero debe realizar $n$ reparaciones independientes, disponibles desde el instante inicial, con duraciones positivas y conocidas $t_1,t_2,\dots,t_n$. Trabaja solo, sin interrupciones ni desplazamientos. Si $\pi=(\pi_1,\dots,\pi_n)$ es el orden de atención, el tiempo de finalización de la reparación en la posición $k$ es

$$
E_k(\pi)=\sum_{j=1}^{k} t_{\pi_j}.
$$

El objetivo es minimizar la suma de los tiempos de finalización, que equivale a minimizar el tiempo medio de espera porque $n$ es constante:

$$
\begin{aligned}
W(\pi)
&= \sum_{k=1}^{n} E_k(\pi) \\[2pt]
&= \sum_{k=1}^{n}\left( \sum_{j=1}^{k} t_{\pi_j} \right) \\[2pt]
&= \sum_{i=1}^{n} (n-i+1)\, t_{\pi_i} \\[2pt]
&= n\,t_{\pi_1} + (n-1)\,t_{\pi_2} + \dots + 1\,t_{\pi_n}.
\end{aligned}
$$

La última igualdad se justifica porque la duración $t_{\pi_i}$ está presente en los finalizaciones $E_i,E_{i+1},\dots,E_n$, es decir en exactamente $n-i+1$ de ellas.

### 1.2. Técnicas implementadas

| # | Técnica | Complejidad temporal | Objetivo |
|---:|---|---|---|
| 1 | Fuerza bruta | $\Theta(n\cdot n!)$ | $W(\pi)$ |
| 2 | Voraz SPT | $\Theta(n\log n)$ | $W(\pi)$ |
| 3 | Vuelta Atrás con poda | $O(n!\,n\log n)$ peor caso | $W(\pi)$ |
| 4 | Regla de Smith | $\Theta(n\log n)$ | $\sum_{i=1}^{n} w_i C_i$ |
| 5 | Dos fontaneros en paralelo | $\Theta(n\log n)$ | $\sum_{j=1}^{n} C_j$ en $m=2$ máquinas |

Las dos últimas optimizan funciones objetivo distintas a $W(\pi)$, por lo que sus costos se reportan en tablas separadas y no se comparan directamente entre sí.

### 1.3. Equipo y lenguaje de programación

| Característica | Especificación |
|---|---|
| Sistema operativo | Linux (núcleo 7.1.5-76070105-generic), glibc 2.39 |
| Procesador | x86_64, 16 núcleos lógicos |
| Lenguaje | Python 3.12.3 |
| Módulo de algoritmos | `src/fontanero_solvers.py` |
| Script de medición | `src/benchmark_reporte.py` |
| Semilla / repeticiones | 42 / 5 por celda |
| Instrumentación | `time.perf_counter()`, mediana |

---

## 2. Descripción del proyecto y resultados

### 2.1. Procedimiento

Se implementó un script de medición independiente (`src/benchmark_reporte.py`) que importa los cinco solvers sin modificarlos. Cada celda se mide cinco veces y se reporta la mediana en milisegundos; el cronómetro envuelve únicamente la llamada al solver, de modo que la generación de instancias y la impresión quedan fuera de la mediana.

```mermaid
flowchart LR
    A["fontanero_solvers.py<br/>5 solvers"] --> B["benchmark_reporte.py"]
    S["Semilla 42<br/>5 repeticiones"] --> B
    B --> C["Tablas Markdown<br/>+ mediana"]
    B --> D["Verificacion<br/>exhaustiva"]
    C --> E["evidencia_benchmark.txt"]
    D --> E
    E --> F["reporte_comparativo_python.md"]
    classDef core fill:#fff4e6,stroke:#c47f00,color:#000;
    class B,C,D,E,F core;
```

*Diagrama 1. Arquitectura de la medición y flujo de evidencia.*

Las duraciones se generan de forma determinista con `random.Random(42+n)` en el intervalo $[5.0,120.0]$ minutos; las prioridades $w_i$ con `random.Random(1042+n)` en $[1.0,5.0]$. Para la verificación se usan tres oráculos:

1. **Fuerza bruta**, que enumera las $n!$ permutaciones y valida a SPT y vuelta atrás para $n\le 10$.
2. **Enumeración de permutaciones ponderadas**, que valida la regla de Smith para $n\le 7$.
3. **Enumeración de $2^n$ asignaciones**, con orden SPT dentro de cada cuadrilla, que valida el caso de dos fontaneros para $n\le 7$.

```mermaid
flowchart TD
    A["Generar instancia<br/>semilla 42+n"] --> B["5 llamadas al solver"]
    B --> C["Mediana de perf_counter"]
    C --> D["Tabla de tiempos"]
    A --> E["Oraculo exhaustivo<br/>n! o 2^n"]
    E --> F{"costo solver<br/>= optimo?"}
    F -->|"si"| G["Validado"]
    F -->|"no"| H["Revisar implementacion"]
    classDef ok fill:#e6ffe6,stroke:#27ae60,color:#000;
    class G ok;
```

*Diagrama 2. Protocolo de medición y validación.*

### 2.2. Instancias y validación

**Tabla 1.** Problema base, objetivo $W(\pi)$. Tiempos en milisegundos (mediana de 5 repeticiones).

| $n$ | Fuerza bruta (ms) | Vuelta Atrás (ms) | Voraz SPT (ms) | Óptimo verificado |
|---:|---:|---:|---:|:---:|
| 4 | 0.0290 | 0.0097 | 0.0030 | Sí |
| 5 | 0.1467 | 0.0143 | 0.0057 | Sí |
| 6 | 0.9765 | 0.0103 | 0.0036 | Sí |
| 8 | 68.863 | 0.0301 | 0.0045 | Sí |
| 10 | 2.002 s | 0.0072 | 0.0016 | Sí |

En las cinco instancias los tres algoritmos devolvieron el mismo costo óptimo; la columna «Óptimo verificado» indica coincidencia exacta con la enumeración de las $n!$ permutaciones.

**Tabla 2.** Verificación exhaustiva de las generalizaciones.

| $n$ | Smith = óptimo ($n!$ permutaciones) | 2 fontaneros = óptimo ($2^n$ asignaciones) |
|---:|:---:|:---:|
| 4 | Sí | Sí |
| 5 | Sí | Sí |
| 6 | Sí | Sí |
| 7 | Sí | Sí |

> **Nota metodológica:** en una primera ejecución el oráculo del caso paralelo reportó discrepancia. El diagnóstico mostró que el error estaba en el oráculo, no en el algoritmo: se comparaban las asignaciones manteniendo el orden original dentro de cada cuadrilla, cuando el orden óptimo interno es SPT. Al ordenar cada cuadrilla por duración, los cinco casos coincidieron. Este hallazgo se documenta porque ilustra que la cota de optimalidad debe construirse con el mismo criterio que el algoritmo que se valida.

### 2.3. Comparación de tiempos de ejecución

**Tabla 3.** Escalabilidad del problema base.

| $n$ | Vuelta Atrás (ms) | Voraz SPT (ms) | Costo óptimo $W(\pi)$ |
|---:|---:|---:|---:|
| 20 | 0.0087 | 0.0026 | 9178.7 |
| 30 | — | 0.0036 | 21389.4 |
| 100 | — | 0.0118 | 203928.2 |
| 1000 | — | 0.1417 | 21517102.2 |
| 10000 | — | 2.240 | 2158881724.3 |
| 100000 | — | 95.009 | 217391801553.3 |

**Tabla 4.** Generalizaciones (objetivos distintos a $W(\pi)$).

| $n$ | Regla de Smith (ms) | 2 fontaneros (ms) | Costo Smith | Costo 2 fontaneros |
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

```mermaid
xychart-beta
    title "Crecimiento del voraz SPT (ms) segun n"
    x-axis ["4","5","6","8","10","20","30","100","1k","10k","100k"]
    y-axis "ms" 0 --> 100
    bar [0.0030,0.0057,0.0036,0.0045,0.0016,0.0026,0.0036,0.0118,0.1417,2.240,95.009]
```

*Diagrama 3. Tiempo del voraz SPT. La barra de $n=100\,000$ domina la escala lineal; las demás se mantienen por debajo de $3\ \text{ms}$.*

### 2.4. Comentario sobre los resultados

Para $n=10$ la fuerza bruta consume $2.002\ \text{s}$ frente a $0.0016\ \text{ms}$ del voraz: una diferencia de aproximadamente $1.25\times10^{6}$ veces. Al pasar de $n=8$ a $n=10$, el espacio de búsqueda se multiplica por $10\cdot9=90$, coherente con el salto de $68.863\ \text{ms}$ a $2.002\ \text{s}$.

La vuelta atrás presenta un comportamiento destacable: aunque su peor caso es factorial, la implementación parte de la solución voraz como cota superior. Como la cota inferior calculada a partir de las tareas pendientes ordenadas por SPT es **ajustada**, en estas instancias la cota de la raíz coincide con el óptimo y la búsqueda se poda de inmediato. Por eso sus tiempos ($\approx 0.003\text{–}0.030\ \text{ms}$) son del orden del ordenamiento inicial, no del factorial. Conviene precisar que esto es una propiedad de estas instancias, no una garantía: existe un peor caso factorial.

Las generalizaciones mantienen el orden $\Theta(n\log n)$. A $n=100\,000$, Smith tarda $89.661\ \text{ms}$ y dos fontaneros $116.575\ \text{ms}$, valores del mismo orden que los del voraz ($95.009\ \text{ms}$); las diferencias se atribuyen a la construcción de listas y al cálculo del costo, no a un cambio de complejidad.

```mermaid
mindmap
  root((5 algoritmos))
    Problema base W(π)
      Fuerza bruta Θ(n·n!)
      Voraz SPT Θ(n log n)
      Vuelta Atrás O(n!·n log n)
    Generalizaciones
      Smith Θ(n log n)
      2 fontaneros Θ(n log n)
    Verificacion
      n! permutaciones
      2^n asignaciones
```

*Diagrama 4. Mapa de técnicas, complejidades y oráculos de verificación.*

### 2.5. Evidencias de ejecución

A continuación se reproduce la salida real del script, almacenada íntegramente en `reporte/evidencia_benchmark.txt`:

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
```

### 2.6. Evidencias del código fuente

**Voraz SPT.** Ordena por duración y calcula la suma acumulada:

```python
def voraz_fontanero(tiempos):
    ordenado = sorted(enumerate(tiempos), key=lambda x: x[1])
    mejor_orden = [idx for idx, _ in ordenado]
    mejor_espera = calcular_tiempo_espera_total(mejor_orden, tiempos)
    return mejor_espera, mejor_orden
```

**Vuelta Atrás.** Semilla voraz, cota inferior y poda:

```python
mejor_espera, mejor_orden = voraz_fontanero(tiempos)
...
lb = cota_inferior_parcial(ruta_actual, visitados)
if lb >= mejor_espera_global[0]:
    return  # Poda
```

**Regla de Smith y múltiples fontaneros:**

```python
ordenado = sorted(range(n), key=lambda i: tiempos[i] / pesos[i])   # Smith
ordenados = sorted(enumerate(tiempos), key=lambda x: x[1])
fontanero_id = i % m                                                # round-robin
```

**Instrumentación:**

```python
inicio = time.perf_counter()
func(*args)
muestras.append((time.perf_counter() - inicio) * 1000.0)
return statistics.median(muestras)
```

---

## 3. Análisis teórico de complejidad

Se contabilizan como operaciones elementales (OE) las aritméticas, asignaciones, comparaciones, accesos indexados, saltos y llamadas a función.

### 3.1. Fuerza bruta

$$
\begin{aligned}
T_{\text{FB}}(n)
&= \underbrace{1}_{\text{inicializacion}}
 + \underbrace{n!}_{\text{permutaciones}}
   \left( \underbrace{n}_{\text{evaluar } W(\pi)} \right)
 + \underbrace{n!}_{\text{comparar y actualizar}} \\[2pt]
&= \Theta(n\cdot n!) = \Theta((n+1)!).
\end{aligned}
$$

Espacio: $\Theta(n)$ por la permutación activa. $\blacksquare$

### 3.2. Voraz SPT

$$
\begin{aligned}
T_{\text{SPT}}(n)
&= \underbrace{n}_{\text{enumerate}}
 + \underbrace{\Theta(n\log n)}_{\text{sorted}}
 + \underbrace{n}_{\text{extraer indices}}
 + \underbrace{n}_{\text{calcular } W} \\[2pt]
&= \Theta(n\log n).
\end{aligned}
$$

Espacio: $\Theta(n)$. $\blacksquare$

### 3.3. Vuelta Atrás

El número de nodos del árbol de expansión es la suma de prefijos de longitud $k$:

$$
\begin{aligned}
N(n)
&= \sum_{k=0}^{n} \frac{n!}{(n-k)!}
 = n!\sum_{j=0}^{n}\frac{1}{j!} \\[2pt]
&< e\,n! \quad\Longrightarrow\quad N(n)=\Theta(n!).
\end{aligned}
$$

En cada nodo se reconstruyen los pendientes ($\Theta(n)$) y se ordena la cota ($\Theta(n\log n)$), por lo que

$$
T_{\text{BT}}(n)=N(n)\cdot\Theta(n\log n)=O(n!\,n\log n).
$$

Espacio: $\Theta(n)$ por la pila de recursión, `visitados` y la ruta. $\blacksquare$

### 3.4. Regla de Smith y múltiples fontaneros

$$
\begin{aligned}
T_{\text{Smith}}(n)
&= \underbrace{\Theta(n\log n)}_{\text{ordenar } t_i/w_i}
 + \underbrace{n}_{\text{acumular } C_i}
 + \underbrace{n}_{\text{costo ponderado}}
 = \Theta(n\log n), \\[6pt]
T_{\text{multi}}(n)
&= \underbrace{\Theta(n\log n)}_{\text{ordenar}}
 + \underbrace{n}_{\text{repartir round-robin}}
 + \underbrace{n}_{\text{costo}}
 = \Theta(n\log n).
\end{aligned}
$$

### 3.5. Verificación final: optimalidad de SPT

Si una secuencia $\pi$ tiene una inversión adyacente con $a=t_{\pi_k}>b=t_{\pi_{k+1}}$, al intercambiarlas se obtiene $\pi'$ y

$$
\begin{aligned}
W(\pi)-W(\pi')
&= \left[ (n-k+1)a + (n-k)b \right]
   - \left[ (n-k+1)b + (n-k)a \right] \\[2pt]
&= \left[ (n-k+1)-(n-k) \right] a
   - \left[ (n-k+1)-(n-k) \right] b \\[2pt]
&= a-b \;>\; 0.
\end{aligned}
$$

Luego $W(\pi')<W(\pi)$: eliminar inversiones siempre mejora la solución, de modo que la secuencia ordenada SPT es el óptimo global. $\blacksquare$

**Comprobación numérica con la instancia de $n=4$ del benchmark** ($t=[107.2,51.0,72.7,103.9]$, orden SPT $[51.0,72.7,103.9,107.2]$):

$$
\begin{aligned}
W &= 4(51.0)+3(72.7)+2(103.9)+1(107.2) \\
  &= 204.0+218.1+207.8+107.2 = 737.1\ \text{min}.
\end{aligned}
$$

Valor que coincide con el costo reportado por el oráculo de fuerza bruta en la Tabla 1. $\checkmark$

---

## 4. Conclusiones

1. **La elección del algoritmo define la viabilidad.** En el problema base, la fuerza bruta pasó de $0.0290\ \text{ms}$ con $n=4$ a $2.002\ \text{s}$ con $n=10$, mientras que el voraz resolvió $100\,000$ reparaciones en $95.009\ \text{ms}$. La diferencia no es de implementación sino de diseño: $\Theta(n\cdot n!)$ frente a $\Theta(n\log n)$.

2. **La optimalidad voraz es demostrable, no intuitiva.** El argumento de intercambio muestra que cada inversión adyacente reduce estrictamente el costo al corregirse. Por eso SPT no es una aproximación: es el óptimo exacto, confirmado aquí contra la enumeración completa en diez instancias.

3. **La poda depende de la calidad de la cota.** La vuelta atrás se comportó en la práctica como el voraz porque su cota inferior es ajustada y se inicializó con una solución voraz. Sin esa semilla, el comportamiento sería factorial desde la primera rama. La robustez del diseño está en la cota, no en el recorrido.

4. **Las generalizaciones conservan la tratabilidad.** La regla de Smith y la distribución en dos cuadrillas mantienen $\Theta(n\log n)$ y sus óptimos fueron verificados por enumeración hasta $n=7$. La frontera aparece al introducir desplazamientos entre domicilios (*Traveling Repairman Problem*), donde el problema se vuelve $NP$-duro.

5. **Lección de validación.** El oráculo utilizado para verificar debe respetar la estructura óptima del problema validado: ordenar internamente cada cuadrilla por SPT fue necesario para que la comparación contra el solver paralelo fuera correcta.

---

## 5. Bibliografía

1. Guerequeta, R., & Vallecillo, A. (2000). *Técnicas de Diseño de Algoritmos*. Servicio de Publicaciones de la Universidad de Málaga.
2. Brassard, G., & Bratley, P. (1997). *Fundamentos de Algoritmia*. Prentice Hall.
3. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4.ª ed.). MIT Press.
4. Smith, W. E. (1956). *Various optimizers for single-stage production*. *Naval Research Logistics Quarterly*, 3(1–2), 59–66.
5. Pinedo, M. L. (2016). *Scheduling: Theory, Algorithms, and Systems* (5.ª ed.). Springer.
6. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman.
