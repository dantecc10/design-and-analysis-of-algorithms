# Documentación Técnica y Revisión del Código C++ del Fontanero Diligente

> **Asignatura:** Análisis y Diseño de Algoritmos (ISCO 201-003) — BUAP  
> **Docente:** Mtra. Irene Olaya Ayaquica Martínez  
> **Autores del código revisado:** Yoshua Rameli Adán Pérez (202321119)  
> **Revisión y documentación:** Dante Castelán Carpinteyro  
> **Fecha:** 7 de diciembre de 2026  
> **Fuente revisada:** `team-project/code/Adán_Pérez_Yoshua_Rameli 1.zip`  
> **Contraparte analizada:** `team-project/src/fontanero_solvers.py`, `team-project/src/benchmark.py`, `team-project/src/tsp_solvers.py`

---

## 1. Resumen ejecutivo

Se revisaron los cuatro archivos fuente en C++17 aportados por Yoshua Rameli Adán Pérez. Implementan **tres** de las técnicas de diseño del proyecto para el problema del Fontanero Diligente: **Voraz SPT**, **Vuelta Atrás (*Backtracking*)** y **Ramificación y Poda (*Branch and Bound*)**. El código:

1. Compila sin advertencias con `g++ -std=c++17 -Wall -Wextra -O2`.
2. Calcula exactamente la misma función objetivo que la implementación Python: la suma de los tiempos acumulados de finalización $W(\pi) = \sum_{k=1}^{n}\sum_{j=1}^{k} t_{\pi_j}$.
3. Devuelve el óptimo en las cinco instancias del reporte individual del autor y en **40 instancias aleatorias adicionales** contrastadas contra la fuerza bruta de Python.

**Conclusión de la revisión:** la implementación es **correcta y didácticamente valiosa**. Presenta tres diferencias respecto a Python que deben explicarse en la exposición (sección 6) y seis recomendaciones menores de robustez/claridad (sección 7), ninguna de las cuales invalida los resultados.

| Técnica | Archivo | Complejidad temporal (precisa) | Rol en la exposición |
|---|---|---|---|
| Voraz SPT | `voraz.cpp` | $\Theta(n\log n)$ | Solución directa y óptima |
| Vuelta Atrás | `backtracking.cpp` | $O(n!\,n\log n)$ peor caso | Búsqueda exacta con poda |
| Ramificación y Poda | `ramificacion_poda.cpp` | $O(n!\,n^{2})$ peor caso | Búsqueda exacta por mejor primero |

---

## 2. Inventario de artefactos

El comprimido contiene seis archivos:

| Archivo | Tamaño | Naturaleza | Función |
|---|---:|---|---|
| `main.cpp` | 1 575 B | Código fuente | Entrada, despacho de técnicas, medición y salida |
| `voraz.cpp` | 201 B | Código fuente | Regla SPT por ordenamiento |
| `backtracking.cpp` | 1 589 B | Código fuente | Búsqueda recursiva DFS con cota inferior |
| `ramificacion_poda.cpp` | 1 788 B | Código fuente | Búsqueda LC con cola de prioridad |
| `FontaneroDiligente.exe` | 62 564 B | Binario (Windows) | Ejecutable compilado previamente |
| `Reporte_Adán_Pérez_Yoshua_Rameli.pdf` | 1 021 252 B | Reporte individual | Instancias, mediciones y evidencias del autor |

> **Observación de trazabilidad:** el nombre de la carpeta interna del ZIP usa caracteres cirílicos visualmente idénticos a los latinos (`Adаn_PВrez...`). No afecta la compilación, pero conviene renombrarla a `Adan_Perez_YoshuaRameli` si se va a distribuir el material.

---

## 3. Modelo computacional y función objetivo

### 3.1 Planteamiento formal

Se dispone de $n$ reparaciones disponibles desde el instante $0$, con duraciones positivas $t_i > 0$, sin interrupciones ni traslados. Una secuencia de atención es una permutación $\pi = (\pi_1,\pi_2,\dots,\pi_n)$. El tiempo de finalización de la reparación en la posición $k$ es:

$$
E_k(\pi) = \sum_{j=1}^{k} t_{\pi_j}.
$$

La función objetivo es la **suma de tiempos de finalización** (equivalente al tiempo medio de espera, pues $n$ es constante):

$$
\begin{aligned}
W(\pi)
&= \sum_{k=1}^{n} E_k(\pi) \\[2pt]
&= \sum_{k=1}^{n}\left( \sum_{j=1}^{k} t_{\pi_j} \right) \\[2pt]
&= \sum_{i=1}^{n} (n - i + 1)\, t_{\pi_i} \\[2pt]
&= n\,t_{\pi_1} + (n-1)\,t_{\pi_2} + \dots + 1\,t_{\pi_n}.
\end{aligned}
$$

**Justificación del último paso:** una duración $t_{\pi_i}$ aparece en todos los tiempos de finalización $E_k$ con $k \ge i$, es decir en exactamente $n-i+1$ de ellos. Por tanto su coeficiente es $n-i+1$. $\blacksquare$

### 3.2 Cómo se calcula $W(\pi)$ en C++

En `main.cpp`, la función `ejecutar` no aplica la fórmula ponderada directamente, sino su forma acumulada:

```cpp
long long acumulado = 0, costo = 0;
for (int t : orden) {
    acumulado += t;        // E_k
    costo += acumulado;    // W = suma de E_k
}
```

**Equivalencia demostrada:** tras la iteración $k$ se tiene `acumulado $= E_k$ y `costo $= \sum_{j=1}^{k} E_j$. Por inducción, al terminar el ciclo:

$$
\text{costo} = \sum_{k=1}^{n} E_k = W(\pi).
$$

Este mismo ciclo aparece en Python dentro de `calcular_tiempo_espera_total`, aunque allí se usa la forma ponderada `peso = n - i; w_total += peso * tiempos[idx]`. Ambas son algebraicamente idénticas; la versión C++ es $\Theta(n)$ y evita una multiplicación por iteración.

### 3.3 Verificación numérica

Para la instancia de 5 reparaciones del reporte de Yoshua: entradas `60 5 20 10 35`, orden óptimo SPT `(5, 10, 20, 35, 60)`.

$$
\begin{aligned}
E_1 &= 5, & E_2 &= 15, & E_3 &= 35, & E_4 &= 70, & E_5 &= 130,\\
W &= 5 + 15 + 35 + 70 + 130 = 255 \text{ min},\\
W_{\text{ponderada}} &= 5(5) + 4(10) + 3(20) + 2(35) + 1(60) = 25+40+60+70+60 = 255 \text{ min}.\ \checkmark
\end{aligned}
$$

Ambas formas coinciden con el valor `255 min` reportado en la Tabla 2 del PDF del autor. $\blacksquare$

```mermaid
flowchart LR
    A["E1 = 5"] --> B["E2 = 5+10 = 15"] --> C["E3 = 15+20 = 35"]
    C --> D["E4 = 35+35 = 70"] --> E["E5 = 70+60 = 130"]
    E --> W["W = 5+15+35+70+130 = 255"]
    classDef final fill:#e6ffe6,stroke:#27ae60,color:#000;
    class W final;
```

*Diagrama 2. Acumulación de los tiempos de finalización para el orden SPT $(5,10,20,35,60)$.*

---

## 4. Arquitectura de la implementación

### 4.1 Unidades de compilación

```mermaid
flowchart LR
    IN["Entrada<br/>n + duraciones"] --> MAIN["main.cpp<br/>ejecutar()"]
    MAIN --> V["voraz.cpp<br/>voraz()"]
    MAIN --> B["backtracking.cpp<br/>backtracking()"]
    MAIN --> P["ramificacion_poda.cpp<br/>ramificacionPoda()"]
    V --> W["W(π) = Σ de acumulados"]
    B --> W
    P --> W
    W --> OUT["Salida<br/>secuencia · costo · ms"]
    classDef entry fill:#e8f4fd,stroke:#0b3c5d,color:#000;
    classDef core fill:#fff4e6,stroke:#c47f00,color:#000;
    class IN,OUT entry;
    class MAIN,V,B,P,W core;
```

*Diagrama 1. Unidades de compilación y flujo de datos.* `ejecutar()` mide solo la llamada a cada solver; el cálculo de $W$ y la impresión ocurren después del cronómetro.

No hay archivos de cabecera: `main.cpp` declara prototipos manualmente (líneas 8–10) y se compilan las cuatro unidades juntas. El despacho se hace con un **puntero a función**:

```cpp
void ejecutar(const char* nombre,
              vector<int> (*algoritmo)(const vector<int>&),
              const vector<int>& tiempos);
```

Las tres técnicas comparten la misma firma `vector<int>(const vector<int>&)`, lo que permite medirlas con el mismo cronómetro `std::chrono::steady_clock`. La lectura de datos y la impresión quedan **fuera** de la medición, criterio idéntico al `time.perf_counter()` de `benchmark.py`.

### 4.2 API pública

| Función | Parámetro | Retorno | Significado del retorno |
|---|---|---|---|
| `voraz` | `const vector<int>& tiempos` | `vector<int>` | Duraciones ordenadas de menor a mayor (SPT) |
| `backtracking` | `const vector<int>& tiempos` | `vector<int>` | Duraciones en el orden óptimo encontrado |
| `ramificacionPoda` | `const vector<int>& tiempos` | `vector<int>` | Duraciones en el orden óptimo encontrado |
| `ejecutar` | nombre, puntero a función, duraciones | `void` | Mide, calcula $W$ e imprime una técnica |

> **Diferencia semántica importante:** el retorno contiene **duraciones**, no índices de tarea. En Python, `voraz_fontanero` devuelve `[idx for idx, _ in ordenado]`, es decir la permutación de índices originales. En C++ se pierde la identidad de las tareas cuando hay duraciones repetidas; el valor óptimo no se afecta, pero la trazabilidad sí.

---

## 5. Análisis por archivo

### 5.1 `voraz.cpp` — Regla SPT

```cpp
vector<int> voraz(const vector<int>& tiempos) {
    vector<int> orden = tiempos;
    sort(orden.begin(), orden.end());
    return orden;
}
```

**Invariante:** al retornar, $\text{orden}[i] \le \text{orden}[i+1]$ para todo $0 \le i < n-1$. Por el argumento de intercambio (sección 9.1), esa secuencia es óptima.

**Conteo de operaciones elementales (OE):**

$$
\begin{aligned}
T_{\text{voraz}}(n)
&= \underbrace{n}_{\text{copia } orden \leftarrow tiempos}
 + \underbrace{\Theta(n\log n)}_{\texttt{std::sort} \ (\text{introsort})}
 + \underbrace{n}_{\text{copia/movimiento al retornar}}
 + \underbrace{1}_{\text{retorno}} \\[2pt]
&= \Theta(n\log n).
\end{aligned}
$$

**Espacial:** $\Theta(n)$ por la copia del arreglo; la pila recursiva de `std::sort` aporta $\Theta(\log n)$, que es absorbida por $\Theta(n)$. $\blacksquare$

**Verificación:** con entrada `15 8 30 10 5`, el programa imprime `5 8 10 15 30` y `Tiempo acumulado: 147 minutos`; comprobamos $5(5)+4(8)+3(10)+2(15)+1(30)=25+32+30+30+30=147$. $\checkmark$

### 5.2 `backtracking.cpp` — Vuelta Atrás con poda

**Estructura de estado:** `usados` (marca por posición original), `actual` (prefijo construido), `mejor` (mejor secuencia global), `acumulado` (tiempo transcurrido del prefijo), `costo` ($W$ del prefijo) y `mejorCosto` (cota superior).

**Pseudocódigo equivalente:**

```text
buscar(acumulado, costo):
    si |actual| = n:
        si costo < mejorCosto: mejorCosto ← costo; mejor ← actual
        retornar
    pendientes ← duraciones no usadas
    si cota(costo, acumulado, pendientes) ≥ mejorCosto: retornar   // PODA
    para cada i no usado:
        marcar i; actual ← actual + t_i
        buscar(acumulado + t_i, costo + acumulado + t_i)
        desmarcar i; actual ← deshacer
```

```mermaid
flowchart TD
    R(["Raíz · costo=0 · mejor=∞"])
    R --> A["prefijo [8]<br/>cota = 8+11+16 = 35"]
    R --> B["prefijo [3]<br/>cota = 3+8+16 = 27"]
    R --> C["prefijo [5]<br/>cota = 5+13+16 = 34"]
    A --> A1["[8,3,5] → W=35"]
    A --> A2["[8,5,3] → W=37"]
    B --> B1["[3,8,5] → W=30"]
    B --> B2["[3,5,8] → W=27 ★"]
    C -.->|"poda: 34 ≥ 27"| PX["Rama descartada"]
    classDef best fill:#e6ffe6,stroke:#27ae60,color:#000;
    classDef cut fill:#ffe6e6,stroke:#c0392b,color:#000;
    class B,B2 best;
    class C,PX cut;
```

*Diagrama 3. Árbol de expansión para las duraciones $(8,3,5)$. La cota del prefijo $[5]$ es $34$; una vez hallado el óptimo $27$, la rama se poda. Con la recomendación R1 (sembrar con SPT) también se podaría $[8]$ desde el inicio.*

**Conteo de nodos:** el número de prefijos posibles (nodos del árbol de expansión) es:

$$
\begin{aligned}
N(n)
&= \sum_{k=0}^{n} \frac{n!}{(n-k)!}
 = n!\left( \frac{1}{0!} + \frac{1}{1!} + \dots + \frac{1}{n!} \right) \\[2pt]
&< e\,n! \quad \Longrightarrow \quad N(n) = \Theta(n!).
\end{aligned}
$$

**Trabajo por nodo:** construir `pendientes` cuesta $\Theta(n)$; ordenarlo en `cota` cuesta $\Theta(r\log r)$ con $r \le n$; el ciclo de ramificación cuesta $\Theta(n)$. Por tanto el trabajo por nodo es $\Theta(n\log n)$ en el peor caso.

$$
T_{\text{BT}}(n) = N(n)\cdot \Theta(n\log n) = O(n!\,n\log n).
$$

> Notación: suele reportarse simplemente como $O(n!)$ al ignorar el factor polinomial $\Theta(n\log n)$; aquí se conserva para ser rigurosa. Con la poda, el número de nodos explora dos órdenes de magnitud menor en la práctica, pero el peor caso sigue siendo factorial.

**Espacial:** $\Theta(n)$ (recursión, `usados`, `actual`, `mejor` y la copia temporal dentro de `cota`).

**Verificación:** las 40 instancias aleatorias de la sección 9.2 produjeron el mismo costo que `fuerza_bruta_fontanero`, incluyendo casos con duraciones repetidas. $\checkmark$

### 5.3 `ramificacion_poda.cpp` — Ramificación y Poda

**Estructura `Nodo`:** `orden` (duraciones ya fijadas), `pendientes` (restantes), `acumulado`, `costo`, `limite` (cota inferior).

**Estrategia LC (*Least Cost*):** `priority_queue` con comparador personalizado:

```cpp
bool operator()(const Nodo& a, const Nodo& b) const {
    if (a.limite != b.limite) return a.limite > b.limite;   // mínimo arriba
    return a.orden.size() < b.orden.size();                 // desempate: más profundo
}
```

Como `priority_queue` es un **max-heap**, invertir la comparación convierte la estructura en un **min-heap** por cota inferior; en empate se prefiere el nodo con más etapas completadas.

**Solución factible inicial:** `mejor = tiempos` (el orden de entrada) y `mejorCosto` calculado sobre él. Esto garantiza una cota superior válida desde el inicio.

**Condición de parada:**

```cpp
if (actual.limite >= mejorCosto) break;
if (actual.pendientes.empty()) { mejor = actual.orden; mejorCosto = actual.costo; break; }
```

El `break` es correcto: en una búsqueda por mejor primero las cotas de la cola son no decrecientes, así que si la mínima ya alcanza a la mejor solución conocida, ningún nodo pendiente puede mejorarla.

```mermaid
flowchart TD
    Q0["Cola: {raíz LB=27}<br/>mejor inicial = orden de entrada, W=35"]
    Q0 -->|"pop raíz · 27 < 35 · descarta [8] (LB=35)"| Q1["Cola: {[3] 27, [5] 34}"]
    Q1 -->|"pop [3] · genera [3,5] LB=27 y [3,8] LB=30"| Q2["Cola: {[3,5] 27, [3,8] 30, [5] 34}"]
    Q2 -->|"pop [3,5] · sin pendientes"| Q3["mejor = [3,5,8]<br/>W = 27 → break"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class Q3 goal;
```

*Diagrama 4. Trazas de la cola de prioridad para $(8,3,5)$. La cota guía la búsqueda directo a la hoja óptima en tres expansiones.*

**Conteo de operaciones:** para un nodo con $r$ pendientes se generan $r$ hijos; cada hijo copia `orden` y `pendientes` ($\Theta(n)$ cada uno) e inserta en el heap ($\Theta(\log N)$, con $N = O(n!)$ y $\log N = \Theta(n\log n)$):

$$
\begin{aligned}
T_{\text{RyP}}(n)
&= \underbrace{N(n)}_{\text{nodos}}
   \cdot \underbrace{\vphantom{N(n)}O(n^{2})}_{r\ \text{hijos} \times O(n)\ \text{copias}}
   + \underbrace{O(N(n))}_{\text{inserciones}} \cdot \underbrace{O(n\log n)}_{\log N} \\[2pt]
&= O(n!\,n^{2}) \quad \text{(peor caso; en la práctica muy inferior)}.
\end{aligned}
$$

**Espacial:** peor caso $O(n\,n!)$ por el contenido de la cola; en instancias moderadas el heap queda órdenes de magnitud por debajo.

**Verificación:** para $n=30$, el autor registró $0.1968$ ms frente a $7.2997$ ms de vuelta atrás; la relación $\dfrac{7.2997}{0.1968} \approx 37.1$ confirma la ventaja de la estrategia LC. $\checkmark$

### 5.4 `main.cpp` — Control, medición y salida

1. Lee $n$ y valida $1 \le n \le 1000$.
2. Lee $n$ duraciones enteras positivas.
3. Ejecuta `ejecutar("Voraz (SPT)", voraz, ...)`, luego `backtracking`, luego `ramificacionPoda`.
4. Para cada una imprime: secuencia, $W$ en minutos y elapsed time en milisegundos con `fixed << setprecision(6)`.

**Costo del wrapper:** el ciclo de cálculo de $W$ es $2n$ OE $\Rightarrow \Theta(n)$, despreciable frente a los algoritmos de búsqueda.

> **Advertencia de uso:** aunque el lector acepta hasta $n=1000$, **solo el voraz es práctico** a ese tamaño. Vuelta atrás y ramificación y poda son viables aproximadamente hasta $n \approx 20$–$30$ en esta máquina. Este punto debe mencionarse en la exposición.

### 5.5 La cota inferior: núcleo común de la poda

Ambas búsquedas usan la misma función `cota`:

```cpp
static long long cota(long long costo, long long acumulado,
                      vector<int> pendientes) {
    sort(pendientes.begin(), pendientes.end());   // SPT de los restantes
    for (int t : pendientes) {
        acumulado += t;
        costo += acumulado;
    }
    return costo;
}
```

**Demostración de que es una cota admisible (e incluso exacta):**

Sea $A$ el tiempo ya acumulado por el prefijo y $r$ el número de tareas pendientes. Para cualquier orden $\sigma$ de esas $r$ tareas, su contribución al costo total es:

$$
\begin{aligned}
C_{\text{resto}}(\sigma)
&= \sum_{j=1}^{r}\Big( A + \sum_{\ell=1}^{j} d_{\sigma_\ell} \Big)
 = rA + \sum_{j=1}^{r} (r-j+1)\, d_{\sigma_j}.
\end{aligned}
$$

El término $rA$ es constante; para minimizar la suma ponderada restante, el argumento de intercambio obliga a asignar los mayores coeficientes $(r, r-1, \dots, 1)$ a las duraciones menores, es decir $\sigma$ en orden SPT. Por tanto:

$$
\texttt{cota} = \text{costo}_{\text{prefijo}} + \min_{\sigma} C_{\text{resto}}(\sigma)
\le \text{costo de cualquier completación}.
$$

Como la cota es **alcanzable** completando con SPT, es una cota ajustada (*tight*): podar cuando `cota ≥ mejorCosto` nunca descarta una solución estrictamente mejor. $\blacksquare$

---

## 6. Correspondencia Python ↔ C++

| Python (`src/`) | C++ (`code/`) | Estado | Diferencia esencial |
|---|---|---|---|
| `calcular_tiempo_espera_total` | `main.cpp::ejecutar` | Equivalente | Python usa pesos $(n-i)$; C++ usa acumulados |
| `voraz_fontanero` | `voraz.cpp::voraz` | Equivalente | Python devuelve **índices**; C++ devuelve **duraciones** |
| `backtracking_fontanero` | `backtracking.cpp::backtracking` | Equivalente con matiz | Python inicializa `mejor_espera` con la solución voraz; C++ con `LLONG_MAX` |
| — (no existe en `fontanero_solvers.py`) | `ramificacion_poda.cpp::ramificacionPoda` | Aportación nueva del C++ | Análogo conceptual a `branch_and_bound_tsp` (`tsp_solvers.py`), adaptado al fontanero |
| `fuerza_bruta_fontanero` | — | Solo Python | En C++ se sustituye por la validación contra Python |
| `voraz_fontanero_con_pesos` (Regla de Smith) | — | Solo Python | No implementada en C++ |
| `voraz_multiples_fontaneros` ($m$ cuadrillas) | — | Solo Python | No implementada en C++ |

```mermaid
flowchart LR
    subgraph PY["Python — team-project/src/"]
        FB["fuerza_bruta_fontanero"]
        VG["voraz_fontanero"]
        BT["backtracking_fontanero"]
        SM["voraz_fontanero_con_pesos"]
        MP["voraz_multiples_fontaneros"]
        TSP["branch_and_bound_tsp<br/>(tsp_solvers.py)"]
    end
    subgraph CPP["C++ — team-project/code/ (ZIP)"]
        VG2["voraz()<br/>voraz.cpp"]
        BT2["backtracking()<br/>backtracking.cpp"]
        BB2["ramificacionPoda()<br/>ramificacion_poda.cpp"]
    end
    VG -->|"equivalente"| VG2
    BT -->|"equivalente"| BT2
    TSP -.->|"misma técnica LC"| BB2
    FB -.->|"oráculo de validación"| BB2
    SM --- SOLO1["Solo Python"]
    MP --- SOLO2["Solo Python"]
    classDef onlypy fill:#f2f2f2,stroke:#888,color:#333;
    class SM,MP,SOLO1,SOLO2 onlypy;
```

*Diagrama 5. Correspondencia entre las implementaciones. Las líneas discontinuas indican validación e inspiración, no traducción literal.*

**Lectura para la exposición:** los tres algoritmos C++ cubren el **núcleo exacto** del tema (solución directa + dos búsquedas con poda). Las tres generalizaciones avanzadas siguen viviendo en Python; conviene decirlo explícitamente para no dar la impresión de que el C++ es una réplica completa.

---

## 7. Revisión crítica: aciertos y recomendaciones

### 7.1 Aciertos verificados

1. **Correctitud algebraica:** la cota inferior es ajustada y admisible; las tres técnicas devuelven el mismo óptimo que la fuerza bruta.
2. **Disciplina de medición:** `steady_clock` mide únicamente la llamada al algoritmo, sin E/S, comparable con `perf_counter` de Python.
3. **Diseño modular:** firma común de los tres solvers + puntero a función en `main.cpp`; fácil de ampliar.
4. **Estrategia LC bien implementada:** min-heap por cota y desempate por profundidad; `break` justificado por la monotonía de las cotas.
5. **Compilación limpia:** `-Wall -Wextra` sin advertencias con GCC 13.3.0.

### 7.2 Hallazgos y recomendaciones

| ID | Severidad | Hallazgo | Recomendación |
|---|---|---|---|
| R1 | Media | `backtracking` inicia con `mejorCosto = LLONG_MAX`; la primera rama no se poda hasta completar una solución | Sembrar con `voraz(tiempos)` como hace Python |
| R2 | Media | `ramificacionPoda` usa el orden de entrada como cota superior, que puede ser muy débil | Sembrar con la secuencia SPT |
| R3 | Media | `main.cpp` acepta $n$ hasta 1000, pero las búsquedas factoriales colapsan mucho antes | Advertir en pantalla si $n > 25$ para técnicas exactas |
| R4 | Baja | Etiqueta `Secuencia optima` muestra duraciones, no índices | Rotular `Secuencia de duraciones (SPT)` o devolver índices |
| R5 | Baja | Prototipos manuales en `main.cpp` | Extraer `fontanero.h` con las tres firmas |
| R6 | Baja | Tiempos repetidos generan ramas duplicadas | Omitir hermanos con la misma duración en cada nivel |

**Parche ilustrativo para R1 y R2:**

```cpp
// En backtracking.cpp
long long mejorCosto = 0, acumulado = 0;
vector<int> semilla = voraz(tiempos);
for (int t : semilla) { acumulado += t; mejorCosto += acumulado; }
vector<int> mejor = semilla;

// En ramificacion_poda.cpp
vector<int> mejor = voraz(tiempos);
long long mejorCosto = 0, acumulado = 0;
for (int t : mejor) { acumulado += t; mejorCosto += acumulado; }
```

**Desbordamiento descartado (R7, informativo):** con $n=1000$ y $t_i \le 2^{31}-1$, el máximo teórico es $W \le \tfrac{n(n+1)}{2}(2^{31}-1) \approx 1.07\times10^{15} < 9.22\times10^{18}$ (límite de `long long`). No hay riesgo de overflow.

**Consistencia editorial (R8, informativa):** el PDF individual de Yoshua usa el trato «Dra.» para la docente, mientras el resto del equipo usa «Mtra.»; unificar antes de la exposición. También hay una errata «pues odas produjeron» → «pues todas produjeron».

---

## 8. Compilación, ejecución y reproducción

### 8.1 Compilación

Los cuatro `.cpp` ya están descomprimidos en `team-project/code/`, así que pueden compilarse directamente:

```bash
cd team-project/code
g++ -std=c++17 -Wall -Wextra -O2 \
    main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp \
    -o FontaneroDiligente
```

Si solo se dispone del ZIP original:

```bash
cd team-project/code
unzip -o "Adán_Pérez_Yoshua_Rameli 1.zip" -d /tmp/yoshua
cd "/tmp/yoshua/Adаn_PВrez_Yoshua_Rameli"
g++ -std=c++17 -Wall -Wextra -O2 \
    main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp \
    -o FontaneroDiligente
```

### 8.2 Ejecución y salida esperada

```bash
printf '5\n15 8 30 10 5\n' | ./FontaneroDiligente
```

```text
EL FONTANERO DILIGENTE
Numero de reparaciones: Duraciones en minutos (enteros positivos):
Tecnica: Voraz (SPT)
Secuencia optima: 5 8 10 15 30
Tiempo acumulado: 147 minutos
Tiempo de ejecucion: 0.000752 ms

Tecnica: Backtracking
Secuencia optima: 5 8 10 15 30
Tiempo acumulado: 147 minutos
Tiempo de ejecucion: 0.016501 ms

Tecnica: Ramificacion y poda
Secuencia optima: 5 8 10 15 30
Tiempo acumulado: 147 minutos
Tiempo de ejecucion: 0.011672 ms
```

### 8.3 Evidencia empírica del autor (Windows 11 Pro, G++ 16.2.0, `-O2`)

| $n$ | Voraz (ms) | Vuelta Atrás (ms) | Ramificación y Poda (ms) |
|---:|---:|---:|---:|
| 5 | 0.001000 | 0.012700 | 0.008100 |
| 8 | 0.000400 | 0.049800 | 0.024900 |
| 10 | 0.000500 | 0.115700 | 0.028200 |
| 20 | 0.000700 | 1.616800 | 0.087300 |
| 30 | 0.001100 | 7.299700 | 0.196800 |

Para $n=30$: $\dfrac{7.2997}{0.0011}\approx 6\,636$ y $\dfrac{7.2997}{0.1968}\approx 37.1$.

---

## 9. Verificación final

### 9.1 Comprobación algebraica: optimalidad de SPT

Supongamos una secuencia $\pi$ con una inversión adyacente en las posiciones $k$ y $k+1$, es decir $a = t_{\pi_k} > b = t_{\pi_{k+1}}$. Sea $\pi'$ la secuencia resultante de intercambiarlas; el resto de posiciones no cambia.

$$
\begin{aligned}
W(\pi) - W(\pi')
&= \left[ (n-k+1)a + (n-k)b \right] - \left[ (n-k+1)b + (n-k)a \right] \\[2pt]
&= (n-k+1)a - (n-k)a + (n-k)b - (n-k+1)b \\[2pt]
&= \left[ (n-k+1) - (n-k) \right] a - \left[ (n-k+1) - (n-k) \right] b \\[2pt]
&= 1\cdot a - 1\cdot b \\[2pt]
&= a - b \;>\; 0.
\end{aligned}
$$

Luego $W(\pi') < W(\pi)$: toda inversión puede eliminarse reduciendo estrictamente el costo, de modo que la secuencia sin inversiones (SPT) es el óptimo global. $\blacksquare$

**Comprobación numérica:** con $n=5$, $k=2$, $a=35$, $b=5$:

$$
\begin{aligned}
W(10,35,5,20,15) &= 5(10)+4(35)+3(5)+2(20)+1(15) = 260,\\
W(10,5,35,20,15) &= 5(10)+4(5)+3(35)+2(20)+1(15) = 230,\\
W(\pi)-W(\pi') &= 260-230 = 30 = 35-5.\ \checkmark
\end{aligned}
$$

### 9.2 Comprobación empírica cruzada

Se ejecutó el siguiente protocolo sobre el binario compilado en esta revisión:

```text
para n = 1..8:
    para 5 instancias aleatorias con duraciones en [1,25]:
        ref  ← fuerza_bruta_fontanero(tiempos)      # Python
        c++  ← 3 tiempos acumulados de fd_test       # C++
        verificar que los 3 costos C++ == ref
```

**Resultado:** `OK: 40 instancias aleatorias (n=1..8), 3 algoritmos C++ == fuerza bruta Python`. $\checkmark$

### 9.3 Veredicto

La implementación C++ de Yoshua es **correcta, reproducible y coherente** con el marco teórico y con la contraparte Python. Las recomendaciones R1–R6 son optimizaciones de eficiencia y claridad, no correcciones de errores. El material es apto para exponerse tal cual, acompañado de las notas de `guia_exposicion_cpp.md`.

---

## 10. Referencias bibliográficas

1. Guerequeta, R., & Vallecillo, A. (2000). *Técnicas de Diseño de Algoritmos*. Universidad de Málaga.
2. Brassard, G., & Bratley, P. (1997). *Fundamentos de Algoritmia*. Prentice Hall.
3. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). *Introduction to Algorithms* (4.ª ed.). MIT Press.
4. Smith, W. E. (1956). *Various optimizers for single-stage production*. *Naval Research Logistics Quarterly*, 3(1–2), 59–66.
5. Pinedo, M. L. (2016). *Scheduling: Theory, Algorithms, and Systems* (5.ª ed.). Springer.
6. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability: A Guide to the Theory of NP-Completeness*. W. H. Freeman.

---

*Documentos relacionados:* [`guia_exposicion_cpp.md`](guia_exposicion_cpp.md) · [`plantilla_diapositivas_cpp.md`](plantilla_diapositivas_cpp.md) · [Reporte teórico](../reporte/reporte_investigacion.md) · [Código Python](../src/fontanero_solvers.py).
