# Guion de Exposición: Implementación en C++ del Fontanero Diligente

> **Asignatura:** Análisis y Diseño de Algoritmos (ISCO 201-003) — BUAP  
> **Docente:** Mtra. Irene Olaya Ayaquica Martínez  
> **Exponen:** Dante Castelán Carpinteyro (Mat. 202320271) y Yoshua Rameli Adán Pérez (Mat. 202321119)  
> **Duración estimada:** 15 minutos + 3 minutos de preguntas  
> **Material de apoyo:** [`documentacion_tecnica_cpp.md`](documentacion_tecnica_cpp.md) · [`plantilla_diapositivas_cpp.md`](plantilla_diapositivas_cpp.md)  
> **Fecha:** 7 de diciembre de 2026

**Propósito de esta exposición:** no repetir la teoría (ya cubierta en `presentacion/guion_y_diapositivas.md`), sino mostrar **cómo esa teoría se materializó en código C++**, revisarlo críticamente y contrastarlo con la implementación Python de `src/`.

---

## Índice de diapositivas

| # | Tema | Tiempo |
|---:|---|---:|
| 1 | Portada | 0:45 |
| 2 | Objetivo y alcance | 0:45 |
| 3 | Arquitectura del programa | 1:00 |
| 4 | La función objetivo en el código | 1:20 |
| 5 | Técnica 1: Voraz SPT | 1:20 |
| 6 | Técnica 2: Vuelta Atrás | 1:30 |
| 7 | Técnica 3: Ramificación y Poda | 1:30 |
| 8 | La cota inferior: corazón de la poda | 1:30 |
| 9 | Mapa Python ↔ C++ | 1:00 |
| 10 | Hallazgos de la revisión | 1:00 |
| 11 | Evidencia empírica | 1:20 |
| 12 | Demostración en vivo | 1:30 |
| 13 | Conclusiones | 0:45 |
| 14 | Referencias | 0:30 |

---

## Diapositiva 1: Portada

* **Elementos visuales:** logotipo BUAP / FCC; título *«Implementación en C++ del Fontanero Diligente: revisión, correspondencia con Python y evidencia empírica»*; nombres de los dos integrantes; materia, docente y fecha.
* **Qué decir:**
  > *"Buenos días, doctora y compañeros. En esta exposición cambiamos el foco: ya presentamos la teoría del Fontanero Diligente, hoy vamos a abrir el código. Mostraremos la implementación en C++ que realizó Yoshua, la revisaremos línea por línea en sus partes críticas y la compararemos con los solvers en Python que teníamos en `src/`."*

---

## Diapositiva 2: Objetivo y alcance

* **Elementos visuales:** diagrama de cobertura.

```mermaid
pie showData
    title Cobertura de técnicas en C++
    "Implementadas en C++ (3)" : 3
    "Solo en Python (3)" : 3
```

* **Contenido:**
  * Se revisan **4 archivos .cpp** + 1 ejecutable + 1 reporte individual.
  * Implementadas: **Voraz**, **Vuelta Atrás**, **Ramificación y Poda**.
  * Quedan solo en Python: **Fuerza Bruta**, **Regla de Smith (pesos)** y **múltiples fontaneros**.
* **Qué decir:**
  > *"Queremos ser precisos desde el inicio: el código C++ no es una réplica completa del módulo Python. Cubre el núcleo exacto —una solución directa y dos búsquedas con poda— y deja las tres generalizaciones avanzadas en Python. Esa diferenciación es importante para entender qué estamos validando."*

---

## Diapositiva 3: Arquitectura del programa

* **Elementos visuales:**

```mermaid
flowchart LR
    IN["Entrada<br/>n + duraciones"] --> MAIN["main.cpp<br/>ejecutar()"]
    MAIN --> V["voraz.cpp<br/>voraz()"]
    MAIN --> B["backtracking.cpp<br/>backtracking()"]
    MAIN --> P["ramificacion_poda.cpp<br/>ramificacionPoda()"]
    V --> W["W(π) = Σ acumulados"]
    B --> W
    P --> W
    W --> OUT["Salida<br/>secuencia · costo · ms"]
    classDef core fill:#fff4e6,stroke:#c47f00,color:#000;
    class MAIN,V,B,P,W core;
```

* **Contenido:** firma común `vector<int>(const vector<int>&)` + puntero a función; `std::chrono::steady_clock` mide solo la llamada al solver.
* **Comando de compilación:** `g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp -o fd`
* **Qué decir:**
  > *"El diseño es muy limpio: los tres algoritmos tienen exactamente la misma firma, por lo que `main.cpp` los despacha mediante un puntero a función y los mide con el mismo cronómetro. La lectura de datos y la impresión quedan fuera de la medición, igual que hace `benchmark.py` con `perf_counter`. Compilan juntos sin una sola advertencia con `-Wall -Wextra`."*

---

## Diapositiva 4: La función objetivo en el código

* **Lectura matemática:**
  * $W(\pi) = \sum_{k=1}^{n}\left(\sum_{j=1}^{k} t_{\pi_j}\right) = \sum_{i=1}^{n}(n-i+1)\,t_{\pi_i}$.
  * *Se lee:* «W de pi es la suma, para cada posición k, de la suma acumulada hasta k; equivale a n por t sub pi uno más n menos uno por t sub pi dos…».
* **Elementos visuales:**

```mermaid
flowchart LR
    A["E1 = 5"] --> B["E2 = 5+10 = 15"] --> C["E3 = 15+20 = 35"]
    C --> D["E4 = 35+35 = 70"] --> E["E5 = 70+60 = 130"]
    E --> W["W = 5+15+35+70+130 = 255"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class W goal;
```

* **Qué decir:**
  > *"En Python calculábamos la espera con pesos $(n-i)$; en C++ Yoshua usó la forma acumulada: en cada iteración suma la duración al acumulado y ese acumulado al costo. Son la misma función: una tarea en la posición i aparece en $n-i+1$ finalizaciones. La comprobamos con el ejemplo de cinco reparaciones: 5, 15, 35, 70 y 130 suman 255 minutos, idéntico al reporte del autor."*

---

## Diapositiva 5: Técnica 1 — Voraz SPT

* **Elementos visuales:** snippets de `voraz.cpp` a la izquierda; a la derecha:

```mermaid
flowchart LR
    A["vector orden = tiempos<br/>Θ(n)"] --> B["sort(orden)<br/>Θ(n log n)"]
    B --> C["return orden<br/>SPT ascendente"]
    C --> D["Óptimo por intercambio"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class D goal;
```

* **Contenido:** $\Theta(n\log n)$ tiempo, $\Theta(n)$ espacio; `std::sort` es introsort (peor caso logarítmico).
* **Qué decir:**
  > *"El solver voraz cabe en cuatro líneas: copia el vector, ordena y devuelve. La copia cuesta $\Theta(n)$, el ordenamiento $\Theta(n \log n)$ y con eso ya tenemos la secuencia óptima garantizada por el argumento de intercambio que vimos en la teoría. Es la técnica más rápida en todas las mediciones."*

---

## Diapositiva 6: Técnica 2 — Vuelta Atrás

* **Elementos visuales:**

```mermaid
flowchart TD
    R(["Raíz · mejor=∞"])
    R --> A["prefijo [8]<br/>cota 35"]
    R --> B["prefijo [3]<br/>cota 27"]
    R --> C["prefijo [5]<br/>cota 34"]
    A --> A1["[8,3,5] → 35"]
    A --> A2["[8,5,3] → 37"]
    B --> B1["[3,8,5] → 30"]
    B --> B2["[3,5,8] → 27 ★"]
    C -.->|"poda: 34 ≥ 27"| PX["Descartada"]
    classDef best fill:#e6ffe6,stroke:#27ae60,color:#000;
    classDef cut fill:#ffe6e6,stroke:#c0392b,color:#000;
    class B,B2 best;
    class C,PX cut;
```

* **Contenido:** estado = (`usados`, `actual`, `mejor`, `acumulado`, `costo`, `mejorCosto`); $\Theta(n!)$ nodos; $O(n!\,n\log n)$ contando la cota en cada nodo; espacio $\Theta(n)$.
* **Qué decir:**
  > *"Aquí construimos la secuencia por etapas y deshacemos cada elección al volver. La poda compara la cota del prefijo contra el mejor costo conocido. En el ejemplo con duraciones 8, 3 y 5, cuando aparece el óptimo 27, la rama que empieza con 5 tiene cota 34 y se descarta. Ojo con la complejidad: hay $\sum n!/(n-k)!$ nodos, menor que $e\,n!$, y como en cada nodo se ordenan los pendientes el conteo riguroso es $O(n!\,n\log n)$, aunque comúnmente se diga $O(n!)$."*

---

## Diapositiva 7: Técnica 3 — Ramificación y Poda

* **Elementos visuales:**

```mermaid
flowchart TD
    Q0["Cola: {raíz LB=27} · mejor=35"]
    Q0 -->|"pop raíz · descarta [8] (LB=35)"| Q1["Cola: {[3] 27, [5] 34}"]
    Q1 -->|"pop [3] · genera [3,5] 27 y [3,8] 30"| Q2["Cola: {[3,5] 27, [3,8] 30, [5] 34}"]
    Q2 -->|"pop [3,5] · hoja"| Q3["mejor=[3,5,8]<br/>W=27 → break"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class Q3 goal;
```

* **Contenido:** `priority_queue` invertida = min-heap por `limite`; desempate por mayor profundidad; `break` justificado porque las cotas son no decrecientes; peor caso $O(n!\,n^{2})$.
* **Qué decir:**
  > *"Ramificación y poda cambia la estrategia: en vez de hundirse en la primera rama, mantiene una cola de prioridad y expande siempre el nodo con menor cota. Fíjense en la traza: en tres expansiones llega a la hoja óptima. El comparador invierte el orden para convertir el `priority_queue` —que es max-heap— en min-heap, y en empate prefiere el nodo más profundo."*

---

## Diapositiva 8: La cota inferior — corazón de la poda

* **Lectura matemática:**
  * $C_{\text{resto}}(\sigma) = rA + \sum_{j=1}^{r}(r-j+1)\,d_{\sigma_j}$, con $A$ el tiempo ya acumulado.
  * $\texttt{cota} = \text{costo}_{\text{prefijo}} + \min_{\sigma} C_{\text{resto}}(\sigma) \le$ costo de cualquier completación.

```mermaid
flowchart LR
    P["Prefijo fijo<br/>A + costo parcial"] --> S["Ordenar pendientes por SPT"]
    S --> L["Cota inferior ajustada"]
    L --> D{"cota ≥ mejorCosto?"}
    D -->|"sí"| PR["PODAR rama"]
    D -->|"no"| EX["Expandir hijos"]
    classDef cut fill:#ffe6e6,stroke:#c0392b,color:#000;
    classDef go fill:#e6ffe6,stroke:#27ae60,color:#000;
    class PR cut;
    class EX go;
```

* **Qué decir:**
  > *"La cota es el corazón de ambas búsquedas. Para un prefijo fijo, la mejor forma de completar es ordenar los restantes por SPT, así que la suma obtenida es una cota inferior ajustada: es alcanzable. Por eso podar cuando la cota ya alcanza o supera el mejor costo conocido nunca elimina una solución mejor. Es la misma idea que justifica el algoritmo voraz, reutilizada dentro de la búsqueda."*

---

## Diapositiva 9: Mapa Python ↔ C++

* **Elementos visuales:**

```mermaid
flowchart LR
    subgraph PY["Python — src/"]
        VG["voraz_fontanero"]
        BT["backtracking_fontanero"]
        FB["fuerza_bruta_fontanero"]
        TSP["branch_and_bound_tsp"]
        SM["con pesos / Smith"]
        MP["múltiples fontaneros"]
    end
    subgraph CPP["C++ — code/"]
        VG2["voraz()"]
        BT2["backtracking()"]
        BB2["ramificacionPoda()"]
    end
    VG --> VG2
    BT --> BT2
    TSP -.-> BB2
    FB -.-> BB2
    SM --- X1["Solo Python"]
    MP --- X2["Solo Python"]
```

* **Contenido clave:** Python devuelve **índices**; C++ devuelve **duraciones ordenadas** (se pierde la identidad con tiempos repetidos, pero no el valor óptimo). Python inicializa la cota del backtracking con SPT; C++ usa `LLONG_MAX`.
* **Qué decir:**
  > *"Dos matices que hay que decir en voz alta. Primero: en C++ la 'secuencia óptima' son duraciones, no índices de tarea como en Python; con tiempos repetidos perdemos la identidad, aunque el costo siga siendo óptimo. Segundo: Python arranca el backtracking con la cota del voraz, mientras C++ arranca en infinito; es una diferencia de eficiencia, no de corrección."*

---

## Diapositiva 10: Hallazgos de la revisión

* **Elementos visuales:** tabla resumida (ver detalles en `documentacion_tecnica_cpp.md`, sección 7).

| ID | Severidad | Hallazgo |
|---|---|---|
| R1–R2 | Media | Cotas iniciales débiles (backtracking sin semilla; B&B con orden de entrada) |
| R3 | Media | `main.cpp` admite $n\le1000$, pero las búsquedas factoriales mueren antes |
| R4–R6 | Baja | Etiqueta de salida, prototipos manuales, ramas duplicadas con tiempos iguales |

* **Qué decir:**
  > *"La revisión encontró aciertos: correctitud, medición limpia, diseño modular y compilación sin advertencias. Las recomendaciones son de eficiencia y claridad, no errores. La más interesante es sembrar el backtracking con la solución voraz: en el ejemplo de tres tareas, eso podaría dos ramas completas desde el inicio."*

---

## Diapositiva 11: Evidencia empírica

* **Elementos visuales:** tabla del reporte de Yoshua (Windows 11 Pro, G++ 16.2.0, `-O2`).

```mermaid
xychart-beta
    title "Tiempo de ejecución por técnica (ms)"
    x-axis ["n=5", "n=8", "n=10", "n=20", "n=30"]
    y-axis "ms (escala lineal)" 0 --> 8
    bar [0.001, 0.0004, 0.0005, 0.0007, 0.0011]
    bar [0.0127, 0.0498, 0.1157, 1.6168, 7.2997]
    bar [0.0081, 0.0249, 0.0282, 0.0873, 0.1968]
```

| $n$ | Voraz (ms) | Vuelta Atrás (ms) | Ram. y Poda (ms) |
|---:|---:|---:|---:|
| 5 | 0.001000 | 0.012700 | 0.008100 |
| 10 | 0.000500 | 0.115700 | 0.028200 |
| 20 | 0.000700 | 1.616800 | 0.087300 |
| 30 | 0.001100 | 7.299700 | 0.196800 |

* **Qué decir:**
  > *"A 30 reparaciones, el voraz tarda 0.0011 milisegundos, ramificación y poda 0.1968 y vuelta atrás 7.2997: aproximadamente 37 veces más que la primera y 6 636 veces más que el voraz. Además de estas cinco instancias, cruzamos el ejecutable contra la fuerza bruta de Python en 40 instancias aleatorias de 1 a 8 tareas: los tres solvers C++ coincidieron siempre."*

---

## Diapositiva 12: Demostración en vivo

* **Elementos visuales:** terminal con el comando y la salida real (sección 8.2 de la documentación).
* **Comandos:**

```bash
cd team-project/code
unzip -o "Adán_Pérez_Yoshua_Rameli 1.zip" -d /tmp/yoshua
cd "/tmp/yoshua/Adаn_PВrez_Yoshua_Rameli"
g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp \
    backtracking.cpp ramificacion_poda.cpp -o fd
printf '5\n15 8 30 10 5\n' | ./fd
```

* **Salida esperada:** las tres técnicas devuelven `5 8 10 15 30` y `Tiempo acumulado: 147 minutos`.
* **Qué decir:**
  > *"Si nos queda tiempo, compilamos en vivo —tarda menos de un segundo— y entramos `5, 15, 8, 30, 10, 5`. Las tres técnicas devuelven la misma secuencia ordenada y el mismo costo: 147 minutos. Es la comprobación más directa de que la teoría y el código coinciden."*

---

## Diapositiva 13: Conclusiones

* **Elementos visuales:**

```mermaid
mindmap
  root((Fontanero en C++))
    Correctitud
      Óptimo = fuerza bruta Python
      40 instancias verificadas
    Eficiencia
      Voraz Θ(n log n)
      RyP ≪ Backtracking
    Docencia
      Cota ajustada = SPT
      Firma común + puntero a función
```

* **Qué decir:**
  > *"Tres ideas para llevar: primero, la implementación C++ es correcta y coincide con el oráculo Python; segundo, la búsqueda con mejor primero explota la misma propiedad SPT que hace óptimo al voraz; tercero, la revisión nos dejó mejoras concretas y aplicables. Gracias."*

---

## Diapositiva 14: Referencias

1. Guerequeta, R., & Vallecillo, A. (2000). *Técnicas de Diseño de Algoritmos*. Univ. de Málaga.
2. Brassard, G., & Bratley, P. (1997). *Fundamentos de Algoritmia*. Prentice Hall.
3. Cormen, T. H. et al. (2022). *Introduction to Algorithms* (4.ª ed.). MIT Press.
4. Smith, W. E. (1956). *Various optimizers for single-stage production*. *Naval Research Logistics Quarterly*, 3(1–2), 59–66.
5. Pinedo, M. L. (2016). *Scheduling: Theory, Algorithms, and Systems* (5.ª ed.). Springer.
6. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability*. W. H. Freeman.

* **Qué decir:** *"Estas son las fuentes que sustentan tanto el marco teórico como la revisión del código. Quedamos atentos a sus preguntas."*

---

## Anexo A: guion de la demostración en vivo

| Paso | Acción | Frase sugerida |
|---:|---|---|
| 1 | Mostrar `main.cpp` | *"Aquí está el despacho con puntero a función y el cronómetro."* |
| 2 | Compilar con `-Wall -Wextra` | *"Cero advertencias: buena señal de disciplina de código."* |
| 3 | Ejecutar con `5 / 15 8 30 10 5` | *"Las tres técnicas coinciden en 147 minutos."* |
| 4 | Cambiar a `30` tareas | *"Con 30 el voraz sigue instantáneo; las búsquedas ya se notan."* |
| 5 | (Opcional) `n=1000` solo voraz | *"A este tamaño las búsquedas factoriales son inviables: por eso R3 pide una advertencia."* |

> **Recomendación:** ensayar el paso 3 antes de clase; el prompt del programa lee `n` y luego las duraciones separadas por espacios en una sola línea.

---

## Anexo B: preguntas frecuentes

| Pregunta | Respuesta breve |
|---|---|
| ¿Por qué el voraz es óptimo si es una heurística? | No es heurística aquí: el argumento de intercambio prueba que toda inversión reduce el costo al corregirla. |
| ¿Por qué el backtracking es más lento si también poda? | Explora en profundidad y su cota inicial es infinito; la poda actúa tarde. Con R1 se acerca al B&B. |
| ¿Qué pasa con duraciones repetidas? | El valor óptimo es idéntico; C++ devuelve duraciones, así que no distingue tareas, pero el costo no cambia. |
| ¿Por qué no hay fuerza bruta en C++? | Porque ya existe en Python y se usa como oráculo para validar los 40 casos aleatorios. |
| ¿Es correcto decir que el backtracking es $O(n!)$? | Es la simplificación habitual; rigurosamente $O(n!\,n\log n)$ por calcular la cota en cada nodo. |
| ¿Por qué `main.cpp` acepta hasta 1000? | Es un límite de entrada, no de viabilidad; las búsquedas exactas solo son prácticas hasta ~20–30. |
| ¿Cómo se compara con los tiempos de Python? | Las mediciones son de máquinas y compiladores distintos; compárese la tendencia asintótica, no los milisegundos absolutos. |

---

## Anexo C: checklist previo a la exposición

- [ ] Diapositivas exportadas y revisadas en el mismo proyector / resolución.
- [ ] Mermaid renderizado (o diagramas pre-exportados a SVG/PNG como respaldo).
- [ ] Binario compilado y probado con la instancia de 5 tareas.
- [ ] `documentacion_tecnica_cpp.md` abierta como respaldo para preguntas.
- [ ] Fórmulas $W(\pi)$, $O(n!\,n\log n)$ y $O(n!\,n^{2})$ ensayadas en voz alta.
- [ ] Trato a la docente unificado como «Mtra.» en todo el material.
- [ ] Nombres de ambos integrantes en la portada.

---

> **Nota de compatibilidad Mermaid:** los diagramas de este guion se renderizan de forma nativa en GitHub, GitLab y VS Code. Para la plantilla Marp, Marp Core v5 los procesa con el plugin `mermaid` (incluido en `@marp-team/marp-core/full`). Si tu exportador los muestra como código, pre-renderiza cada diagrama a SVG con `mmdc` y sustituye el bloque por `![diagrama](ruta.svg)`; no pierdas los bloques fuente, que quedan aquí como respaldo.
