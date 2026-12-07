# Guía de estudio — Código Python del Fontanero Diligente

Preguntas y respuestas breves basadas en el código real de `team-project/src/`.

---

### ¿Qué problema resuelve el código y qué minimiza?

Un fontanero atiende $n$ reparaciones disponibles desde el instante cero, sin interrupciones ni desplazamientos. Se busca el orden que minimice la suma de los tiempos de finalización:

$$W(\pi)=\sum_{k=1}^{n}E_k(\pi)=\sum_{i=1}^{n}(n-i+1)\,t_{\pi_i}.$$

La duración de la primera tarea cuenta para los $n$ clientes, la de la segunda para $n-1$, y así sucesivamente. Por eso conviene atender primero las reparaciones cortas.

---

### ¿Cuáles son los cinco algoritmos y dónde están?

| Función | Líneas en `fontanero_solvers.py` | Complejidad | Objetivo |
|---|---:|---|---|
| `fuerza_bruta_fontanero` | 37-57 | $\Theta(n\cdot n!)$ | $W(\pi)$ |
| `voraz_fontanero` | 60-76 | $\Theta(n\log n)$ | $W(\pi)$ |
| `backtracking_fontanero` | 79-133 | $O(n!\,n\log n)$ peor caso | $W(\pi)$ |
| `voraz_fontanero_con_pesos` | 136-153 | $\Theta(n\log n)$ | $\sum w_i C_i$ |
| `voraz_multiples_fontaneros` | 156-176 | $\Theta(n\log n)$ | $\sum C_j$ en $m$ máquinas |

`tsp_solvers.py` no aparece porque resuelve el Agente Viajero, otro problema.

---

### ¿Cómo llamo a un solver desde la terminal?

Hay un script por algoritmo, que recibe las duraciones como argumentos:

```bash
cd team-project/src
python3 solver_voraz.py 15 8 30 10 5
python3 solver_fuerza_bruta.py 15 8 30 10 5
python3 solver_backtracking.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
```

Salida real del voraz: `Costo W(pi) : 147.0 minutos` y `Orden opto (indices) : [4, 1, 3, 0, 2]`. El costo es el primero y el orden son los **índices** de las tareas en atención.

---

### ¿Qué significa el orden `[4, 1, 3, 0, 2]`?

Que se atienden las duraciones de la posición 4, luego la 1, la 3, la 0 y la 2 del arreglo original. Para `[15, 8, 30, 10, 5]` eso es `5, 8, 10, 15, 30`. El código devuelve índices y no duraciones para no perder la identidad de las tareas cuando hay tiempos repetidos.

---

### ¿Cómo ejecuto el benchmark completo y dónde queda la evidencia?

```bash
cd team-project/src
python3 benchmark_reporte.py
python3 benchmark_reporte.py | tee ../reporte/evidencia_benchmark.txt
```

El primero imprime cuatro tablas en pantalla; el segundo guarda la misma salida en `reporte/evidencia_benchmark.txt`.

---

### ¿Por qué hay cinco repeticiones por celda?

Porque un solo disparo puede caer en una pausa del sistema. `medir()` toma cinco muestras con `time.perf_counter()`, las pasa a milisegundos y devuelve la **mediana**, que ignora valores atípicos sin descartar datos manualmente.

---

### ¿Qué hace `generar_tiempos` y por qué la semilla es `SEED + n`?

Crea `n` duraciones entre 5 y 120 minutos con `random.Random(SEED + n)`. Al usar un generador distinto por tamaño, cada `n` tiene su propia instancia, pero la misma en cada corrida. `generar_pesos` usa `SEED + 1000 + n` para no colisionar con las duraciones.

---

### ¿Por qué el voraz es óptimo si solo ordena?

Por el argumento de intercambio. Si dos tareas adyacentes tienen $a>b$, al intercambiarlas el costo baja exactamente $a-b>0$. Toda inversión se puede corregir, así que el orden sin inversiones (SPT) es el óptimo. No es una heurística: es una solución exacta demostrada.

---

### ¿Por qué la vuelta atrás termina tan rápido en el benchmark?

Porque en la línea 89 se siembra `mejor_espera` con la solución voraz. La cota de la raíz ordena los pendientes por SPT y reproduce ese mismo valor, así que `lb >= mejor` se cumple de inmediato y se poda la raíz. El peor caso sigue siendo factorial; lo que ocurre es que esta semilla hace que no se explore.

---

### ¿Qué es una cota inferior ajustada y por qué es segura para podar?

Es una estimación por debajo del costo final que se puede alcanzar realmente. Para un prefijo fijo, la mejor completación posible es atender los pendientes en orden SPT; la cota calcula justo ese escenario. Como es alcanzable, podar cuando `lb >= mejor` nunca elimina una solución estrictamente mejor.

---

### ¿Qué diferencia hay entre el problema base, Smith y dos fontaneros?

| Caso | Objetivo | Clave de ordenación |
|---|---|---|
| Problema base | $W(\pi)=\sum (n-i)t_i$ | $t_i$ |
| Smith | $\sum w_i C_i$ | $t_i/w_i$ |
| Dos fontaneros | $\sum C_j$ en paralelo | $t_i$, reparto `i % m` |

Por eso las columnas de costo de Smith y de dos fontaneros no se comparan con $W(\pi)$; solo se comparan sus tiempos de ejecución.

---

### ¿Cómo verifica el benchmark que Smith es óptimo?

`verificar_smith` enumera las $n!$ permutaciones con `itertools.permutations`, calcula $\sum w_i C_i$ para cada una y compara con el resultado del solver. Se aplica hasta $n=7$ porque $7! = 5040$ permutaciones es barato.

---

### ¿Cómo verifica el caso de dos fontaneros? ¿Por qué se ordena dentro de cada cuadrilla?

`verificar_multiples` enumera las $2^n$ asignaciones con `itertools.product`. Para una asignación fija, el mejor orden dentro de cada cuadrilla es SPT, así que se aplica `sorted` a las tareas de cada máquina antes de acumular. Sin ese `sorted`, el oráculo sobreestima el costo y reporta falsamente que el algoritmo falla: fue un error detectado y corregido durante la revisión.

---

### ¿Qué significan los guiones `—` en la tabla 2 y la tabla 3?

Que esa combinación no se midió. En la tabla 2, la vuelta atrás solo se ejecuta hasta $n=20$; en la tabla 3, los costos de Smith y dos fontaneros se omiten para $n>1000$ para no duplicar trabajo de cálculo. Los tiempos sí se miden en todos los tamaños.

---

### ¿Cuál es el resultado más llamativo de la ejecución real?

Con $n=10$, la fuerza bruta tarda 2.002 s y el voraz 0.0016 ms, una diferencia del orden de $1.25\times10^6$ veces. Con $n=100\,000$, el voraz resuelve el problema en 95.009 ms. Además, los tres solvers del problema base coinciden con la fuerza bruta en todas las instancias pequeñas y los dos oráculos de las generalizaciones dan «Sí» en $n=4,5,6,7$.

---

### ¿Qué comandos debo saber para la exposición?

```bash
cd team-project/src
python3 solver_voraz.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
python3 benchmark_reporte.py

cd ../reporte/codigo_python
python3 generate_code.py
python3 compilar_reporte.py
```

---

### Fallos típicos y cómo evitarlos

- **`ModuleNotFoundError: No module named 'fontanero_solvers'`** — se ejecutó el script desde otra carpeta. Haz `cd team-project/src` primero, o añade esa ruta a `PYTHONPATH`.
- **Tiempos que cambian entre corridas** — es normal en milisegundos pequeños; por eso se usa la mediana de cinco muestras. No compares cifras absolutas contra otro equipo.
- **`voraz_multiples_fontaneros` parece no óptimo** — revisa el oráculo: debe ordenar por SPT las tareas de cada cuadrilla antes de acumular.
- **Confundir los costos de las tablas 1 y 3** — Smith y dos fontaneros optimizan objetivos distintos; compara tiempos, no costos.
- **Creer que la vuelta atrás siempre es $\Theta(n\log n)$** — solo se comporta así en estas instancias por la semilla voraz; su peor caso es factorial.
- **Querer registrar el tiempo de todo el script** — el cronómetro envuelve únicamente la llamada al solver, igual que en el C++ de Yoshua.
