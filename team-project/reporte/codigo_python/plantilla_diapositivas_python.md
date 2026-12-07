---
marp: true
theme: default
paginate: true
math: katex
header: 'Análisis y Diseño de Algoritmos — BUAP'
footer: 'Código Python del Fontanero Diligente'
style: |
  section {
    font-family: 'Helvetica Neue', Arial, sans-serif;
    font-size: 24px;
  }
  h1 { color: #0b3c5d; }
  h2 { color: #1d2731; }
  table { font-size: 18px; }
  pre { font-size: 15px; }
  code { font-size: 18px; }
  pre.mermaid { background: none; border: 0; }
  blockquote { font-size: 18px; color: #444; }
  section img { max-height: 300px; }
---

<!--
Plantilla Marp — Codigo Python del Fontanero Diligente.
Exportar: npx @marp-team/marp-cli plantilla_diapositivas_python.md --pdf -o Presentacion_Codigo_Python.pdf
Los diagramas se incluyen como PNG generados previamente por compilar_reporte.py.
Las fuentes Mermaid estan en diagramas/*.mmd y en REPORT.md.
-->

<!-- _class: lead -->
<!-- _paginate: false -->

# Código Python del Fontanero Diligente

### Cinco soluciones, ejecución por separado y evidencia real

**Integrantes:**
* Dante Castelán Carpinteyro (Mat. 202320271)
* Yoshua Rameli Adán Pérez (Mat. 202321119)

**Docente:** Mtra. Irene Olaya Ayaquica Martínez  
**Materia:** Análisis y Diseño de Algoritmos (ISCO 201-003) — BUAP  
*Diciembre 2026*

---

## 1. El problema

* $n$ reparaciones, un solo fontanero, sin interrupciones ni traslados.
* Objetivo: minimizar la suma de los tiempos de finalización.

$$W(\pi)=\sum_{k=1}^{n}E_k(\pi)=\sum_{i=1}^{n}(n-i+1)\,t_{\pi_i}$$

| Orden | Finalizaciones | Suma |
|---|---|---:|
| 60, 20, 5 | 60, 80, 85 | **225 min** |
| 5, 20, 60 | 5, 25, 85 | **115 min** |

> Mismo trabajo, casi la mitad de espera: solo cambió el orden.

---

## 2. Mapa de los cinco solvers

| Función | Líneas | Complejidad | Objetivo |
|---|---:|---|---|
| `fuerza_bruta_fontanero` | 37-57 | $\Theta(n\cdot n!)$ | $W(\pi)$ |
| `voraz_fontanero` | 60-76 | $\Theta(n\log n)$ | $W(\pi)$ |
| `backtracking_fontanero` | 79-133 | $O(n!\,n\log n)$ | $W(\pi)$ |
| `voraz_fontanero_con_pesos` | 136-153 | $\Theta(n\log n)$ | $\sum w_iC_i$ |
| `voraz_multiples_fontaneros` | 156-176 | $\Theta(n\log n)$ | $\sum C_j$ |

![](diagramas/diagrama_1.png)

*Flujo del programa: de la entrada a las cuatro tablas.*

---

## 3. Cómo ejecutarlos, uno por uno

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
Orden opto (indices) : [4, 1, 3, 0, 2]
Duraciones en orden  : [5.0, 8.0, 10.0, 15.0, 30.0]
Costo W(pi)   : 147.0 minutos
Tiempo        : 0.0179 ms
```

---

## 4. Voraz SPT (líneas 60-76)

```python
ordenado = sorted(enumerate(tiempos), key=lambda x: x[1])
mejor_orden = [idx for idx, _ in ordenado]
mejor_espera = calcular_tiempo_espera_total(mejor_orden, tiempos)
return mejor_espera, mejor_orden
```

* Devuelve **índices**, no duraciones: conserva la identidad de cada tarea.
* $\Theta(n\log n)$ por el ordenamiento.

**Por qué es óptimo:** si $a>b$ son adjuntas en las posiciones $k,k+1$:

$$W(\pi)-W(\pi')=(n-k+1)a+(n-k)b-(n-k+1)b-(n-k)a=a-b>0$$

---

## 5. Fuerza bruta (líneas 37-57)

```python
for perm in itertools.permutations(indices):
    espera = calcular_tiempo_espera_total(list(perm), tiempos)
    if espera < mejor_espera:
        mejor_espera = espera
        mejor_orden = list(perm)
```

* $n!$ permutaciones × $\Theta(n)$ por evaluar $= \Theta(n\cdot n!)$.
* Es el **oráculo**: confirma que los otros dos solvers del problema base dan el óptimo.
* En $n=10$: **2.002 s** frente a **0.0016 ms** del voraz.

> Crece demasiado rápido: pasar de 10 a 11 tareas multiplica el espacio por 11.

---

## 6. Vuelta atrás (líneas 79-133)

```python
mejor_espera, mejor_orden = voraz_fontanero(tiempos)   # semilla
...
lb = cota_inferior_parcial(ruta_actual, visitados)
if lb >= mejor_espera_global[0]:
    return                                             # poda
```

* La cota completa los pendientes en orden SPT: es **ajustada**.
* Con la semilla voraz, la cota de la raíz ya alcanza al óptimo → se poda enseguida.
* Peor caso: $O(n!\,n\log n)$; en estas instancias se comporta como un ordenamiento.

![](diagramas/diagrama_2.png)

*La cota poda la rama antes de seguir construyendo la secuencia.*

---

## 7. Generalizaciones

**Regla de Smith (líneas 136-153)**

```python
ordenado = sorted(range(n), key=lambda i: tiempos[i] / pesos[i])
costo += pesos[idx] * tiempo_acumulado       # suma w_i * C_i
```

**Dos fontaneros (líneas 156-176)**

```python
ordenados = sorted(enumerate(tiempos), key=lambda x: x[1])
fontanero_id = i % m                         # round-robin
```

> Objetivos distintos: no se comparan sus costos con $W(\pi)$, solo sus tiempos.

---

## 8. Evidencia real (benchmark, 5 repeticiones, mediana)

| $n$ | Fuerza bruta | Vuelta Atrás | Voraz SPT |
|---:|---:|---:|---:|
| 4 | 0.0290 ms | 0.0097 ms | 0.0030 ms |
| 8 | 68.863 ms | 0.0301 ms | 0.0045 ms |
| 10 | 2.002 s | 0.0072 ms | 0.0016 ms |
| 100 000 | inviable | inviable | 95.009 ms |

| Verificación | Resultado |
|---|:---:|
| Fuerza bruta = voraz = vuelta atrás ($n\le10$) | Sí |
| Smith = óptimo ($n!$ permutaciones, $n\le7$) | Sí |
| 2 fontaneros = óptimo ($2^n$ asignaciones, $n\le7$) | Sí |

---

## 9. Cómo se midió

![](diagramas/diagrama_3.png)

*Cinco muestras por celda, mediana y verificacion contra el oraculo.*

* La generación y la impresión quedan **fuera** del cronómetro.
* Error detectado y corregido: el oráculo paralelo debe ordenar SPT dentro de cada cuadrilla.

---

## 10. Conclusiones para la defensa

1. **SPT es óptimo**, no una heurística: el argumento de intercambio demuestra que toda inversión reduce el costo.
2. **La poda depende de la cota**: la vuelta atrás es rápida aquí porque su cota es ajustada y se sembró con SPT; su peor caso sigue siendo factorial.
3. **Objetivos distintos**: Smith y dos fontaneros son $\Theta(n\log n)$ pero minimizan otras funciones.
4. **Evidencia verificable**: 5 repeticiones, mediana, semilla fija y oráculos exhaustivos.
5. **Comandos listos**: un `solver_*.py` por algoritmo, ejecutables uno por uno.

---

## 11. Referencias

1. Guerequeta, R., & Vallecillo, A. (2000). *Técnicas de Diseño de Algoritmos*. Univ. de Málaga.
2. Brassard, G., & Bratley, P. (1997). *Fundamentos de Algoritmia*. Prentice Hall.
3. Cormen, T. H. et al. (2022). *Introduction to Algorithms* (4.ª ed.). MIT Press.
4. Smith, W. E. (1956). *Various optimizers for single-stage production*. *Naval Research Logistics Quarterly*, 3(1–2), 59–66.
5. Pinedo, M. L. (2016). *Scheduling: Theory, Algorithms, and Systems* (5.ª ed.). Springer.
6. Garey, M. R., & Johnson, D. S. (1979). *Computers and Intractability*. W. H. Freeman.

> Respaldo: `REPORT.md`, `CODE.md`, `GUIA_ESTUDIO.md` y `GUIA_DE_USO.md`.
