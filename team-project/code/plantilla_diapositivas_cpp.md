<!--
Plantilla Marp — Implementación en C++ del Fontanero Diligente.
Exportar: npx @marp-team/marp-cli plantilla_diapositivas_cpp.md --pdf -o Presentacion_Codigo_CPP.pdf
Mermaid: requiere Marp Core v5 con @marp-team/marp-core/full (plugin `mermaid`).
Si tu exportador muestra los bloques como código, pre-renderiza cada diagrama a SVG con
`mmdc -i diagrama.mmd -o diagrama.svg` y sustituye el bloque por `![](diagrama.svg)`.
-->
---
marp: true
theme: default
paginate: true
math: katex
header: 'Análisis y Diseño de Algoritmos — BUAP'
footer: 'Implementación C++ del Fontanero Diligente'
style: |
  section {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 24px;
  }
  h1 { color: #0b3c5d; }
  h2 { color: #1d2731; }
  table { font-size: 19px; }
  code { font-size: 19px; }
  pre { font-size: 17px; }
  pre.mermaid { background: none; border: 0; }
  blockquote { font-size: 19px; color: #444; }
---

<!-- _class: lead -->
<!-- _paginate: false -->

# Implementación en C++ del Fontanero Diligente

### Revisión del código, correspondencia con Python y evidencia empírica

**Integrantes:**
* Dante Castelán Carpinteyro (Mat. 202320271)
* Yoshua Rameli Adán Pérez (Mat. 202321119)

**Docente:** Mtra. Irene Olaya Ayaquica Martínez  
**Materia:** Análisis y Diseño de Algoritmos (ISCO 201-003) — BUAP  
*Diciembre 2026*

---

## 1. Objetivo y alcance

* Mostrar **cómo la teoría se materializó en C++17**.
* Revisar críticamente 4 archivos fuente + ejecutable + reporte individual.
* Contrastar con los solvers de `src/` (Python).

```mermaid
pie showData
    title Cobertura de técnicas en C++
    "Implementadas en C++ (3)" : 3
    "Solo en Python (3)" : 3
```

* Implementadas: **Voraz SPT**, **Vuelta Atrás**, **Ramificación y Poda**.
* Solo en Python: Fuerza Bruta, Regla de Smith, múltiples fontaneros.

---

## 2. Arquitectura del programa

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

* Firma común: `vector<int>(const vector<int>&)` → despacho por **puntero a función**.
* `std::chrono::steady_clock` mide **solo** la llamada al solver (como `perf_counter` en Python).
* Compilación: `g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp -o fd`

---

## 3. La función objetivo en el código

$$W(\pi)=\sum_{k=1}^{n}\left(\sum_{j=1}^{k}t_{\pi_j}\right)=\sum_{i=1}^{n}(n-i+1)\,t_{\pi_i}$$

```mermaid
flowchart LR
    A["E1 = 5"] --> B["E2 = 5+10 = 15"] --> C["E3 = 15+20 = 35"]
    C --> D["E4 = 35+35 = 70"] --> E["E5 = 70+60 = 130"]
    E --> W["W = 5+15+35+70+130 = 255"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class W goal;
```

* En C++: `acumulado += t; costo += acumulado;` → $\Theta(n)$.
* En Python: `peso = n - i; w_total += peso * tiempos[idx]` → forma equivalente.

---

## 4. Técnica 1: Voraz SPT

```cpp
vector<int> voraz(const vector<int>& tiempos) {
    vector<int> orden = tiempos;        // Θ(n)
    sort(orden.begin(), orden.end());   // Θ(n log n)
    return orden;                       // SPT ascendente
}
```

```mermaid
flowchart LR
    A["Copia Θ(n)"] --> B["std::sort Θ(n log n)"] --> C["Secuencia SPT"] --> D["Óptimo por intercambio"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class D goal;
```

* Tiempo $\Theta(n\log n)$ · Espacio $\Theta(n)$ · `std::sort` es introsort.

---

## 5. Técnica 2: Vuelta Atrás

* Estado: `usados`, `actual`, `mejor`, `acumulado`, `costo`, `mejorCosto`.
* Nodos: $\displaystyle\sum_{k=0}^{n}\frac{n!}{(n-k)!}<e\,n!$; trabajo por nodo $\Theta(n\log n)$.
* Tiempo $O(n!\,n\log n)$ (se suele simplificar a $O(n!)$) · Espacio $\Theta(n)$.

```mermaid
flowchart TD
    R(["Raíz · mejor=∞"])
    R --> A["prefijo [8]<br/>cota 35"]
    R --> B["prefijo [3]<br/>cota 27"]
    R --> C["prefijo [5]<br/>cota 34"]
    A --> A1["[8,3,5] → 35"]
    B --> B2["[3,5,8] → 27 ★"]
    C -.->|"poda: 34 ≥ 27"| PX["Descartada"]
    classDef best fill:#e6ffe6,stroke:#27ae60,color:#000;
    classDef cut fill:#ffe6e6,stroke:#c0392b,color:#000;
    class B,B2 best;
    class C,PX cut;
```

---

## 6. Técnica 3: Ramificación y Poda

* `priority_queue` invertida → **min-heap** por cota inferior; desempate por profundidad.
* Peor caso $O(n!\,n^{2})$; en la práctica explora órdenes de magnitud menos.

```mermaid
flowchart TD
    Q0["Cola: {raíz LB=27} · mejor=35"]
    Q0 -->|"pop raíz · descarta [8] LB=35"| Q1["Cola: {[3] 27, [5] 34}"]
    Q1 -->|"pop [3] → [3,5] 27 y [3,8] 30"| Q2["Cola: {[3,5] 27, [3,8] 30, [5] 34}"]
    Q2 -->|"pop [3,5] · hoja"| Q3["mejor=[3,5,8] · W=27 → break"]
    classDef goal fill:#e6ffe6,stroke:#27ae60,color:#000;
    class Q3 goal;
```

* El `break` es válido: las cotas de la cola son no decrecientes.

---

## 7. La cota inferior: núcleo de la poda

$$C_{\text{resto}}(\sigma)=rA+\sum_{j=1}^{r}(r-j+1)\,d_{\sigma_j}$$

$$\texttt{cota}=\text{costo}_{\text{prefijo}}+\min_{\sigma}C_{\text{resto}}(\sigma)\le W(\text{cualquier completación})$$

```mermaid
flowchart LR
    P["Prefijo fijo<br/>A + costo parcial"] --> S["Ordenar pendientes por SPT"]
    S --> L["Cota inferior ajustada"]
    L --> D{"cota ≥ mejorCosto?"}
    D -->|"sí"| PR["PODAR"]
    D -->|"no"| EX["Expandir hijos"]
    classDef cut fill:#ffe6e6,stroke:#c0392b,color:#000;
    classDef go fill:#e6ffe6,stroke:#27ae60,color:#000;
    class PR cut;
    class EX go;
```

---

## 8. Mapa Python ↔ C++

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

* Python devuelve **índices**; C++ devuelve **duraciones**.
* Python siembra la cota del backtracking con SPT; C++ usa `LLONG_MAX`.

---

## 9. Hallazgos de la revisión

| ID | Severidad | Hallazgo |
|---|---|---|
| R1–R2 | Media | Cotas iniciales débiles (sin semilla voraz) |
| R3 | Media | `n ≤ 1000` permitido, pero búsquedas inviables antes |
| R4–R6 | Baja | Etiqueta de salida, prototipos manuales, ramas duplicadas |

**Aciertos:** correctitud verificada · medición sin E/S · diseño modular · compilación sin advertencias.

> Las recomendaciones son de eficiencia y claridad: **ninguna corrige un error de resultado**.

---

## 10. Evidencia empírica

| $n$ | Voraz (ms) | Vuelta Atrás (ms) | Ram. y Poda (ms) |
|---:|---:|---:|---:|
| 5 | 0.001000 | 0.012700 | 0.008100 |
| 10 | 0.000500 | 0.115700 | 0.028200 |
| 20 | 0.000700 | 1.616800 | 0.087300 |
| 30 | 0.001100 | 7.299700 | 0.196800 |

* A $n=30$: vuelta atrás es $\approx 37.1\times$ ramificación y poda, y $\approx 6\,636\times$ voraz.
* **Validación cruzada:** 40 instancias aleatorias ($n=1..8$): los 3 solvers C++ = fuerza bruta Python. ✔

---

## 11. Demostración en vivo

```bash
cd team-project/code
unzip -o "Adán_Pérez_Yoshua_Rameli 1.zip" -d /tmp/yoshua
cd "/tmp/yoshua/Adаn_PВrez_Yoshua_Rameli"
g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp \
    backtracking.cpp ramificacion_poda.cpp -o fd
printf '5\n15 8 30 10 5\n' | ./fd
```

> Las tres técnicas devuelven `5 8 10 15 30` y `Tiempo acumulado: 147 minutos`.

---

## 12. Conclusiones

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

1. El código C++ es **correcto** y coincide con el oráculo Python.
2. La búsqueda LC reutiliza la propiedad SPT que hace óptimo al voraz.
3. La revisión entrega mejoras concretas y aplicables. **Gracias.**

---

## 13. Referencias

1. Guerequeta, R., & Vallecillo, A. (2000). *Técnicas de Diseño de Algoritmos*. Univ. de Málaga.
2. Brassard, G., & Bratley, P. (1997). *Fundamentos de Algoritmia*. Prentice Hall.
3. Cormen, T. H. et al. (2022). *Introduction to Algorithms* (4.ª ed.). MIT Press.
4. Smith, W. E. (1956). *Various optimizers for single-stage production*. *Naval Research Logistics Quarterly*, 3(1–2), 59–66.
5. Pinedo, M. L. (2016). *Scheduling: Theory, Algorithms, and Systems* (5.ª ed.). Springer.
6. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability*. W. H. Freeman.

> Respaldo completo: `documentacion_tecnica_cpp.md` y `guia_exposicion_cpp.md`.
