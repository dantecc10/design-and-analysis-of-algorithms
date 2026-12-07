# Guía de uso — Código Python del Fontanero Diligente

Guía práctica para ejecutar, entender y presentar los solvers de `team-project/src/`. **No necesitas leer el reporte para usarlo.**

---

## 0. Qué es, en 30 segundos

Son **cinco funciones de Python**, cada una con su propio script ejecutable, que deciden en qué orden atender reparaciones para que los clientes esperen lo menos posible:

- **Fuerza bruta** prueba todos los órdenes posibles. Sirve como referencia, pero explota a partir de 10 tareas.
- **Voraz SPT** ordena de menor a mayor duración. Es el óptimo exacto y tarda casi nada.
- **Vuelta atrás** construye el orden por etapas y descarta ramas malas con una cota.
- **Regla de Smith** es el voraz cuando los clientes tienen prioridad.
- **Dos fontaneros** reparte el trabajo entre dos cuadrillas.

Todo se mide con `perf_counter`, cinco repeticiones y mediana, con semilla 42 para que las cifras sean reproducibles.

---

## 1. Opción A — Ejecutar los solvers uno por uno

Hay **un script por algoritmo**. Cada uno recibe las duraciones como argumentos y llama a la función correspondiente de `fontanero_solvers.py`:

```bash
cd team-project/src
python3 solver_fuerza_bruta.py 15 8 30 10 5
python3 solver_voraz.py 15 8 30 10 5
python3 solver_backtracking.py 15 8 30 10 5
python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
python3 solver_multiples.py 15 8 30 10 5 -m 2
```

Deberías ver, en los tres primeros, el mismo orden y el mismo costo:

```text
Tecnica       : Voraz SPT (Theta(n log n))
Entrada       : [15.0, 8.0, 30.0, 10.0, 5.0]
Orden opto (indices) : [4, 1, 3, 0, 2]
Duraciones en orden  : [5.0, 8.0, 10.0, 15.0, 30.0]
Costo W(pi)   : 147.0 minutos
Tiempo        : 0.0179 ms
```

Smith imprime `Costo suma w_i*C_i : 261.0` y dos fontaneros `Costo suma C_j : 96.0`; no son el mismo objetivo que `W(pi)`.

Para probar los cinco a la vez:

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

Los tres primeros deben dar el mismo costo, **255.0**, con el orden `[1, 3, 2, 4, 0]`.

---

## 2. Opción B — Benchmark completo (la que se presenta)

```bash
cd team-project/src
python3 benchmark_reporte.py
```

Imprime cuatro tablas: problema base en instancias pequeñas, escalabilidad, generalizaciones y verificación de optimalidad. Para dejar evidencia:

```bash
cd team-project/src
python3 benchmark_reporte.py | tee ../reporte/evidencia_benchmark.txt
```

Para regenerar el código numerado y el PDF de la documentación:

```bash
cd ../reporte/codigo_python
python3 generate_code.py
python3 compilar_reporte.py
npx @marp-team/marp-cli plantilla_diapositivas_python.md --pdf --allow-local-files -o Presentacion_Codigo_Python.pdf
```

---

## 3. Guion de la presentación (6 minutos)

1. **Abrir con el problema.** «Un fontanero tiene $n$ averías, atiende una a la vez y queremos que la espera total sea mínima». Mostrar que la primera tarea cuenta para todos los clientes.
2. **Mostrar el código suelto.** Ejecutar el comando de la opción A y leer la salida: costo 147.0, orden `[4, 1, 3, 0, 2]`, que son las duraciones 5, 8, 10, 15, 30.
3. **Explicar el voraz.** Señalar las líneas 60-76: `sorted(enumerate(tiempos), key=lambda x: x[1])`. Decir que ordenar por duración es óptimo por el argumento de intercambio: corregir una inversión baja el costo en $a-b>0$.
4. **Explicar la fuerza bruta y su límite.** Líneas 37-57: `itertools.permutations` genera $n!$ órdenes. Pasar al benchmark y mostrar que con $n=10$ tarda 2.002 s frente a 0.0016 ms del voraz.
5. **Explicar la vuelta atrás y la cota.** Líneas 79-133: semilla voraz, `lb >= mejor` para podar. Recalcar que la cota es ajustada y que por eso la raíz se poda enseguida, aunque el peor caso siga siendo factorial.
6. **Cerrar con las generalizaciones y la evidencia.** Mostrar la tabla 4: Smith y dos fontaneros coinciden con el óptimo enumerado en $n=4,5,6,7$. Recordar que sus costos no se comparan con $W(\pi)$ porque son otros objetivos. Concluir con el voraz resolviendo $100\,000$ reparaciones en 95.009 ms.

---

## 4. Cómo leer la salida

| Texto | Significado |
|---|---|
| `Semilla 42   Repeticiones por celda: 5` | Instancias fijas y cinco muestras por celda. |
| `Medida: mediana ... sobre la llamada al solver` | Se cronometró solo el algoritmo, sin generar ni imprimir. |
| `Optimo verificado: Si` | Coincidencia exacta con la fuerza bruta. |
| `—` en una celda | Esa combinación no se midió por inviabilidad o por no ser pertinente. |
| `2 fontaneros (ms)` | Tiempo del reparto en dos cuadrillas. |
| `Costo Smith` | $\sum w_i C_i$; no es comparable con $W(\pi)$. |
| `Costo 2 fontaneros` | $\sum C_j$ en máquinas paralelas; tampoco es $W(\pi)$. |
| `Smith = optimo: Si` | Coincide con la mejor de las $n!$ permutaciones ponderadas. |
| `2 fontaneros = optimo: Si` | Coincide con la mejor de las $2^n$ asignaciones. |

---

## 5. Problemas frecuentes

**`ModuleNotFoundError: No module named 'fontanero_solvers'`**
El intérprete no encuentra el módulo porque se ejecutó desde otra carpeta. Solución: `cd team-project/src` antes de importar, o exportar `PYTHONPATH=/ruta/team-project/src`.

**Los tiempos cambian entre corridas**
Normal en escalas de microsegundos. El benchmark ya usa mediana de cinco muestras; no intentes comparar cifras absolutas contra otra máquina, compara el orden de magnitud y la tendencia.

**La fuerza bruta parece colgarse**
Es esperado: en $n=10$ tarda alrededor de 2 segundos y en $n=11$ varios minutos. El benchmark solo la ejecuta hasta $n=10$.

**`verificar_multiples` dice «NO»**
El oráculo está mal construido: debe ordenar por SPT las tareas dentro de cada cuadrilla antes de acumular. El código actual ya lo hace; si se edita, conserva el `sorted`.

**Confusión entre los costos de la tabla 1 y la tabla 3**
No son la misma función objetivo. Smith pondera por prioridad y dos fontaneros reparte entre máquinas. Compara tiempos entre tablas, nunca costos.

**Se quiere medir todo el script**
El cronómetro rodea únicamente `func(*args)`. La generación de instancias y la impresión están fuera, igual que en la implementación C++ de Yoshua.

---

## 6. Archivos de apoyo

| Archivo | Para qué sirve |
|---|---|
| `REPORT.md` | Explicación completa, con comandos, ejecución real y diagramas. |
| `CODE.md` | Código de los siete archivos numerado línea por línea e índice de funciones. |
| `plantilla_diapositivas_python.md` | 12 diapositivas Marp: problema, solvers, comandos, evidencia y conclusión. |
| `Presentacion_Codigo_Python.pdf` | Diapositivas ya exportadas para proyectar. |
| `GUIA_ESTUDIO.md` | Preguntas y respuestas para la defensa. |
| `evidencia_benchmark.txt` | Salida cruda del benchmark. |
| `src/solver_*.py` | Cinco runners independientes, uno por algoritmo. |
