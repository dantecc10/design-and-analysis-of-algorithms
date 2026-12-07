# Código Python numerado — Fontanero Diligente

Generado por `generate_code.py` a partir de las fuentes reales en `team-project/src/`. El contenido es el codigo actual, sin resúmenes ni recortes.

## src/fontanero_solvers.py

Modulo de los cinco solvers del Fontanero Diligente

```python
   1  """
   2  Módulo de Solución del Problema del Fontanero Diligente
   3  Asignatura: Análisis y Diseño de Algoritmos — BUAP
   4  Profesora: Mtra. Irene Olaya Ayaquica Martínez
   5  
   6  Problema:
   7  Un fontanero tiene n reparaciones pendientes con tiempos {t_1, t_2, ..., t_n}.
   8  Se busca el orden de atención pi que minimice el tiempo total (o medio) de espera:
   9      W(pi) = sum_{k=1}^n (sum_{j=1}^k t_{pi_j}) = sum_{i=1}^n (n - i + 1) * t_{pi_i}
  10  
  11  Técnicas implementadas:
  12  1. Fuerza Bruta: O(n * n!)
  13  2. Algoritmo Voraz (SPT - Shortest Processing Time): Theta(n log n)
  14  3. Vuelta Atrás (Backtracking con poda por cota inferior): O(n!) peor caso
  15  4. Generalización con Prioridades/Pesos (Regla de Smith): Theta(n log n)
  16  5. Generalización con Múltiples Fontaneros (m máquinas paralelas): Theta(n log n)
  17  """
  18  
  19  import itertools
  20  import time
  21  from typing import List, Tuple, Dict
  22  
  23  
  24  def calcular_tiempo_espera_total(orden: List[int], tiempos: List[float]) -> float:
  25      """
  26      Calcula el tiempo de espera acumulado total de todos los clientes.
  27      W(pi) = sum_{i=1}^n (n - i + 1) * tiempos[pi[i-1]]
  28      """
  29      n = len(orden)
  30      w_total = 0.0
  31      for i, idx in enumerate(orden):
  32          peso = n - i
  33          w_total += peso * tiempos[idx]
  34      return w_total
  35  
  36  
  37  def fuerza_bruta_fontanero(tiempos: List[float]) -> Tuple[float, List[int]]:
  38      """
  39      Explora todas las n! permutaciones posibles de las tareas.
  40      Complejidad Temporal: Theta(n * n!)
  41      Complejidad Espacial: Theta(n)
  42      """
  43      n = len(tiempos)
  44      if n == 0:
  45          return 0.0, []
  46      
  47      indices = list(range(n))
  48      mejor_espera = float('inf')
  49      mejor_orden = []
  50  
  51      for perm in itertools.permutations(indices):
  52          espera = calcular_tiempo_espera_total(list(perm), tiempos)
  53          if espera < mejor_espera:
  54              mejor_espera = espera
  55              mejor_orden = list(perm)
  56  
  57      return mejor_espera, mejor_orden
  58  
  59  
  60  def voraz_fontanero(tiempos: List[float]) -> Tuple[float, List[int]]:
  61      """
  62      Algoritmo Voraz: Regla SPT (Shortest Processing Time First).
  63      Ordena las tareas de menor a mayor tiempo de duración.
  64      Garantiza la solución óptima exacta.
  65      Complejidad Temporal: Theta(n log n)
  66      Complejidad Espacial: Theta(n)
  67      """
  68      n = len(tiempos)
  69      if n == 0:
  70          return 0.0, []
  71  
  72      # Crear lista de tuplas (tiempo, indice_original) y ordenar en orden no decreciente
  73      ordenado = sorted(enumerate(tiempos), key=lambda x: x[1])
  74      mejor_orden = [idx for idx, _ in ordenado]
  75      mejor_espera = calcular_tiempo_espera_total(mejor_orden, tiempos)
  76      return mejor_espera, mejor_orden
  77  
  78  
  79  def backtracking_fontanero(tiempos: List[float]) -> Tuple[float, List[int]]:
  80      """
  81      Vuelta Atrás (Backtracking) con Poda por Cota Inferior.
  82      Complejidad Temporal: O(n!) peor caso, pero poda ramas subóptimas.
  83      """
  84      n = len(tiempos)
  85      if n == 0:
  86          return 0.0, []
  87  
  88      # Solución inicial voraz para fijar la mejor cota superior inicial
  89      mejor_espera, mejor_orden = voraz_fontanero(tiempos)
  90  
  91      # Tiempos ordenados para calcular cotas inferiores rápidas
  92      tiempos_restantes_ordenados = sorted(tiempos)
  93  
  94      def cota_inferior_parcial(ruta_parcial: List[int], visitados: set) -> float:
  95          """Calcula una cota inferior del tiempo total alcanzable desde la ruta parcial."""
  96          k = len(ruta_parcial)
  97          # Costo exacto ya comprometido por los elementos elegidos
  98          costo_fijado = 0.0
  99          for i, idx in enumerate(ruta_parcial):
 100              costo_fijado += (n - i) * tiempos[idx]
 101          
 102          # Para los no visitados, el mejor escenario teórico es emparejarlos en orden SPT
 103          no_visitados = [tiempos[i] for i in range(n) if i not in visitados]
 104          no_visitados.sort()
 105          for j, t in enumerate(no_visitados):
 106              costo_fijado += (n - (k + j)) * t
 107          return costo_fijado
 108  
 109      mejor_espera_global = [mejor_espera]
 110      mejor_orden_global = [list(mejor_orden)]
 111  
 112      def backtrack(etapa: int, ruta_actual: List[int], visitados: set):
 113          if etapa == n:
 114              costo = calcular_tiempo_espera_total(ruta_actual, tiempos)
 115              if costo < mejor_espera_global[0]:
 116                  mejor_espera_global[0] = costo
 117                  mejor_orden_global[0] = list(ruta_actual)
 118              return
 119  
 120          # Cota inferior
 121          lb = cota_inferior_parcial(ruta_actual, visitados)
 122          if lb >= mejor_espera_global[0]:
 123              return  # Poda
 124  
 125          for cand in range(n):
 126              if cand not in visitados:
 127                  visitados.add(cand)
 128                  backtrack(etapa + 1, ruta_actual + [cand], visitados)
 129                  visitados.remove(cand)
 130  
 131      # Iniciar búsqueda con el mejor valor conocido
 132      backtrack(0, [], set())
 133      return mejor_espera_global[0], mejor_orden_global[0]
 134  
 135  
 136  def voraz_fontanero_con_pesos(tiempos: List[float], pesos: List[float]) -> Tuple[float, List[int]]:
 137      """
 138      Generalización con clientes de diferente importancia/prioridad (w_i).
 139      Regla de Smith: Ordenar por cociente (t_i / w_i) de menor a mayor.
 140      Minimiza sum_{i=1}^n w_i * E_i en tiempo Theta(n log n).
 141      """
 142      n = len(tiempos)
 143      # Ordenar por t_i / w_i ascendente
 144      ordenado = sorted(range(n), key=lambda i: tiempos[i] / pesos[i])
 145      
 146      # Calcular costo ponderado total
 147      tiempo_acumulado = 0.0
 148      costo_ponderado_total = 0.0
 149      for idx in ordenado:
 150          tiempo_acumulado += tiempos[idx]
 151          costo_ponderado_total += pesos[idx] * tiempo_acumulado
 152  
 153      return costo_ponderado_total, ordenado
 154  
 155  
 156  def voraz_multiples_fontaneros(tiempos: List[float], m: int) -> Tuple[float, Dict[int, List[int]]]:
 157      """
 158      Generalización con m fontaneros trabajando en paralelo (P || sum C_j).
 159      Regla voraz: Ordenar tiempos de menor a mayor y repartir en round-robin a las cuadrillas.
 160      Garantiza solución óptima en Theta(n log n).
 161      """
 162      ordenados = sorted(enumerate(tiempos), key=lambda x: x[1])
 163      asignaciones = {k: [] for k in range(m)}
 164      
 165      for i, (idx, t) in enumerate(ordenados):
 166          fontanero_id = i % m
 167          asignaciones[fontanero_id].append(idx)
 168  
 169      # Calcular tiempo acumulado total de espera
 170      espera_total = 0.0
 171      for f_id, tareas in asignaciones.items():
 172          k = len(tareas)
 173          for j, t_idx in enumerate(tareas):
 174              espera_total += (k - j) * tiempos[t_idx]
 175  
 176      return espera_total, asignaciones
```

## src/solver_fuerza_bruta.py

Runner independiente de la fuerza bruta

```python
   1  """Ejecutar la fuerza bruta del Fontanero Diligente.
   2  
   3  Uso: python3 solver_fuerza_bruta.py 15 8 30 10 5
   4  Enumera las n! permutaciones y devuelve la de menor W(pi).
   5  Aviso: crece como Theta(n * n!); a partir de n=11 puede tardar minutos.
   6  """
   7  
   8  import argparse
   9  import sys
  10  import time
  11  
  12  from fontanero_solvers import fuerza_bruta_fontanero
  13  
  14  
  15  def main() -> None:
  16      parser = argparse.ArgumentParser(
  17          description="Fuerza bruta: prueba todas las permutaciones de las duraciones."
  18      )
  19      parser.add_argument("tiempos", nargs="+", type=float,
  20                          help="duraciones de las reparaciones en minutos")
  21      args = parser.parse_args()
  22  
  23      if any(t <= 0 for t in args.tiempos):
  24          parser.error("las duraciones deben ser positivas")
  25      if len(args.tiempos) > 10:
  26          print("Aviso: con n > 10 la fuerza bruta puede tardar minutos.",
  27                file=sys.stderr)
  28  
  29      inicio = time.perf_counter()
  30      costo, orden = fuerza_bruta_fontanero(args.tiempos)
  31      elapsed = (time.perf_counter() - inicio) * 1000.0
  32  
  33      print("Tecnica       : Fuerza bruta (Theta(n * n!))")
  34      print(f"Entrada       : {list(args.tiempos)}")
  35      print(f"Orden opto (indices) : {orden}")
  36      print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
  37      print(f"Costo W(pi)   : {costo:.1f} minutos")
  38      print(f"Tiempo        : {elapsed:.4f} ms")
  39  
  40  
  41  if __name__ == "__main__":
  42      main()
```

## src/solver_voraz.py

Runner independiente del voraz SPT

```python
   1  """Ejecutar el algoritmo voraz SPT del Fontanero Diligente.
   2  
   3  Uso: python3 solver_voraz.py 15 8 30 10 5
   4  Ordena las reparaciones de menor a mayor duracion. Es el optimo exacto.
   5  """
   6  
   7  import argparse
   8  import time
   9  
  10  from fontanero_solvers import voraz_fontanero
  11  
  12  
  13  def main() -> None:
  14      parser = argparse.ArgumentParser(
  15          description="Voraz SPT: ordena por duracion ascendente (optimo exacto)."
  16      )
  17      parser.add_argument("tiempos", nargs="+", type=float,
  18                          help="duraciones de las reparaciones en minutos")
  19      args = parser.parse_args()
  20  
  21      if any(t <= 0 for t in args.tiempos):
  22          parser.error("las duraciones deben ser positivas")
  23  
  24      inicio = time.perf_counter()
  25      costo, orden = voraz_fontanero(args.tiempos)
  26      elapsed = (time.perf_counter() - inicio) * 1000.0
  27  
  28      print("Tecnica       : Voraz SPT (Theta(n log n))")
  29      print(f"Entrada       : {list(args.tiempos)}")
  30      print(f"Orden opto (indices) : {orden}")
  31      print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
  32      print(f"Costo W(pi)   : {costo:.1f} minutos")
  33      print(f"Tiempo        : {elapsed:.4f} ms")
  34  
  35  
  36  if __name__ == "__main__":
  37      main()
```

## src/solver_backtracking.py

Runner independiente de la vuelta atras

```python
   1  """Ejecutar la vuelta atras con poda del Fontanero Diligente.
   2  
   3  Uso: python3 solver_backtracking.py 15 8 30 10 5
   4  Parte de la solucion voraz y descarta ramas cuya cota no mejora el mejor costo.
   5  """
   6  
   7  import argparse
   8  import time
   9  
  10  from fontanero_solvers import backtracking_fontanero
  11  
  12  
  13  def main() -> None:
  14      parser = argparse.ArgumentParser(
  15          description="Vuelta atras: busqueda DFS con poda por cota inferior."
  16      )
  17      parser.add_argument("tiempos", nargs="+", type=float,
  18                          help="duraciones de las reparaciones en minutos")
  19      args = parser.parse_args()
  20  
  21      if any(t <= 0 for t in args.tiempos):
  22          parser.error("las duraciones deben ser positivas")
  23  
  24      inicio = time.perf_counter()
  25      costo, orden = backtracking_fontanero(args.tiempos)
  26      elapsed = (time.perf_counter() - inicio) * 1000.0
  27  
  28      print("Tecnica       : Vuelta atras con poda (O(n!) peor caso)")
  29      print(f"Entrada       : {list(args.tiempos)}")
  30      print(f"Orden opto (indices) : {orden}")
  31      print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
  32      print(f"Costo W(pi)   : {costo:.1f} minutos")
  33      print(f"Tiempo        : {elapsed:.4f} ms")
  34  
  35  
  36  if __name__ == "__main__":
  37      main()
```

## src/solver_smith.py

Runner independiente de la regla de Smith

```python
   1  """Ejecutar la regla de Smith con clientes prioritarios.
   2  
   3  Uso: python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
   4  Ordena por t_i / w_i de menor a mayor. Minimiza la suma w_i * C_i,
   5  que NO es el objetivo W(pi) del problema base.
   6  """
   7  
   8  import argparse
   9  import time
  10  
  11  from fontanero_solvers import voraz_fontanero_con_pesos
  12  
  13  
  14  def main() -> None:
  15      parser = argparse.ArgumentParser(
  16          description="Regla de Smith: ordena por t_i / w_i (objetivo suma w_i*C_i)."
  17      )
  18      parser.add_argument("tiempos", nargs="+", type=float,
  19                          help="duraciones de las reparaciones en minutos")
  20      parser.add_argument("--pesos", nargs="+", type=float, required=True,
  21                          help="prioridades de los clientes, una por duracion")
  22      args = parser.parse_args()
  23  
  24      if any(t <= 0 for t in args.tiempos):
  25          parser.error("las duraciones deben ser positivas")
  26      if any(w <= 0 for w in args.pesos):
  27          parser.error("los pesos deben ser positivos")
  28      if len(args.pesos) != len(args.tiempos):
  29          parser.error("debe haber un peso por cada duracion")
  30  
  31      inicio = time.perf_counter()
  32      costo, orden = voraz_fontanero_con_pesos(args.tiempos, args.pesos)
  33      elapsed = (time.perf_counter() - inicio) * 1000.0
  34  
  35      print("Tecnica       : Regla de Smith (Theta(n log n))")
  36      print(f"Entrada       : {list(args.tiempos)}")
  37      print(f"Pesos         : {args.pesos}")
  38      print(f"Orden opto (indices) : {orden}")
  39      print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
  40      print(f"Costo suma w_i*C_i : {costo:.1f}")
  41      print(f"Tiempo        : {elapsed:.4f} ms")
  42  
  43  
  44  if __name__ == "__main__":
  45      main()
```

## src/solver_multiples.py

Runner independiente de multiples fontaneros

```python
   1  """Ejecutar la generalizacion con multiples fontaneros.
   2  
   3  Uso: python3 solver_multiples.py 15 8 30 10 5 -m 2
   4  Ordena por SPT y reparte en round-robin entre m cuadrillas. Minimiza
   5  la suma de finalizaciones en maquinas paralelas, no W(pi).
   6  """
   7  
   8  import argparse
   9  import time
  10  
  11  from fontanero_solvers import voraz_multiples_fontaneros
  12  
  13  
  14  def main() -> None:
  15      parser = argparse.ArgumentParser(
  16          description="Multiples fontaneros: SPT y reparto round-robin entre m cuadrillas."
  17      )
  18      parser.add_argument("tiempos", nargs="+", type=float,
  19                          help="duraciones de las reparaciones en minutos")
  20      parser.add_argument("-m", "--fontaneros", type=int, default=2,
  21                          help="numero de cuadrillas (por defecto 2)")
  22      args = parser.parse_args()
  23  
  24      if any(t <= 0 for t in args.tiempos):
  25          parser.error("las duraciones deben ser positivas")
  26      if args.fontaneros < 1:
  27          parser.error("el numero de fontaneros debe ser al menos 1")
  28  
  29      inicio = time.perf_counter()
  30      costo, asignaciones = voraz_multiples_fontaneros(args.tiempos, args.fontaneros)
  31      elapsed = (time.perf_counter() - inicio) * 1000.0
  32  
  33      print("Tecnica       : Multiple fontanero (Theta(n log n))")
  34      print(f"Entrada       : {list(args.tiempos)}")
  35      print(f"Cuadrillas    : {args.fontaneros}")
  36      for fontanero, tareas in asignaciones.items():
  37          print(f"  Fontanero {fontanero}: indices {tareas} -> "
  38                f"duraciones {[args.tiempos[i] for i in tareas]}")
  39      print(f"Costo suma C_j : {costo:.1f} minutos")
  40      print(f"Tiempo        : {elapsed:.4f} ms")
  41  
  42  
  43  if __name__ == "__main__":
  44      main()
```

## src/benchmark_reporte.py

Script de medicion, tablas y oraculos de optimalidad

```python
   1  """
   2  Benchmark reproducible para el reporte comparativo de algoritmos del
   3  Problema del Fontanero Diligente (implementaciones en Python).
   4  
   5  Mide los cinco solvers de fontanero_solvers.py:
   6    1. Fuerza bruta          Theta(n * n!)
   7    2. Vuelta Atrás (poda)   O(n!) peor caso
   8    3. Voraz SPT             Theta(n log n)
   9    4. Regla de Smith        Theta(n log n)   [objetivo: suma w_i * C_i]
  10    5. m fontaneros (m=2)    Theta(n log n)   [objetivo: suma C_j en paralelo]
  11  
  12  Protocolo: semilla fija, 5 repeticiones por celda, mediana con
  13  time.perf_counter(). Solo se mide la llamada al solver.
  14  
  15  Salida: tablas en Markdown + verificacion de optimalidad por enumeracion
  16  exhaustiva en instancias pequenas. Redirigir a reporte/evidencia_benchmark.txt.
  17  """
  18  
  19  import itertools
  20  import os
  21  import platform
  22  import random
  23  import statistics
  24  import time
  25  from typing import Callable, List, Tuple
  26  
  27  from fontanero_solvers import (
  28      backtracking_fontanero,
  29      fuerza_bruta_fontanero,
  30      voraz_fontanero,
  31      voraz_fontanero_con_pesos,
  32      voraz_multiples_fontaneros,
  33  )
  34  
  35  SEED = 42
  36  REPETICIONES = 5
  37  N_CHICOS = [4, 5, 6, 8, 10]
  38  N_GRANDES = [20, 30, 100, 1000, 10000, 100000]
  39  
  40  
  41  def generar_tiempos(n: int) -> List[float]:
  42      """Duraciones deterministas en minutos, entre 5.0 y 120.0."""
  43      rng = random.Random(SEED + n)
  44      return [round(rng.uniform(5.0, 120.0), 1) for _ in range(n)]
  45  
  46  
  47  def generar_pesos(n: int) -> List[float]:
  48      """Prioridades deterministas en el intervalo [1.0, 5.0]."""
  49      rng = random.Random(SEED + 1000 + n)
  50      return [round(rng.uniform(1.0, 5.0), 1) for _ in range(n)]
  51  
  52  
  53  def medir(func: Callable, *args, repeticiones: int = REPETICIONES) -> float:
  54      """Devuelve la mediana de 'repeticiones' tiempos en milisegundos."""
  55      muestras = []
  56      for _ in range(repeticiones):
  57          inicio = time.perf_counter()
  58          func(*args)
  59          muestras.append((time.perf_counter() - inicio) * 1000.0)
  60      return statistics.median(muestras)
  61  
  62  
  63  def fmt(ms: float | None) -> str:
  64      if ms is None:
  65          return "—"
  66      if ms < 0.001:
  67          return f"{ms:.6f}"
  68      if ms < 1:
  69          return f"{ms:.4f}"
  70      if ms < 1000:
  71          return f"{ms:.3f}"
  72      return f"{ms / 1000.0:.3f} s"
  73  
  74  
  75  def verificar_smith(tiempos: List[float], pesos: List[float]) -> bool:
  76      """Enumera todas las permutaciones y compara el objetivo suma w_i*C_i."""
  77      n = len(tiempos)
  78      mejor = float("inf")
  79      for perm in itertools.permutations(range(n)):
  80          acumulado = 0.0
  81          costo = 0.0
  82          for idx in perm:
  83              acumulado += tiempos[idx]
  84              costo += pesos[idx] * acumulado
  85          mejor = min(mejor, costo)
  86      obtenido, _ = voraz_fontanero_con_pesos(tiempos, pesos)
  87      return abs(obtenido - mejor) < 1e-6
  88  
  89  
  90  def verificar_multiples(tiempos: List[float], m: int = 2) -> bool:
  91      """Enumera las m^n asignaciones; dentro de cada cuadrilla aplica SPT.
  92  
  93      Para un conjunto fijo de tareas asignadas a una maquina, el orden que
  94      minimiza la suma de finalizaciones es SPT, asi que el oraculo debe
  95      ordenar internamente cada cuadrilla antes de acumular.
  96      """
  97      n = len(tiempos)
  98      mejor = float("inf")
  99      for asignacion in itertools.product(range(m), repeat=n):
 100          costo = 0.0
 101          for maquina in range(m):
 102              trabajos = sorted(
 103                  tiempos[idx] for idx, destino in enumerate(asignacion)
 104                  if destino == maquina
 105              )
 106              acumulado = 0.0
 107              for tarea in trabajos:
 108                  acumulado += tarea
 109                  costo += acumulado
 110          mejor = min(mejor, costo)
 111      obtenido, _ = voraz_multiples_fontaneros(tiempos, m)
 112      return abs(obtenido - mejor) < 1e-6
 113  
 114  
 115  def main() -> None:
 116      print("=" * 96)
 117      print("   BENCHMARK REPRODUCIBLE — PROBLEMA DEL FONTANERO DILIGENTE (PYTHON)")
 118      print("=" * 96)
 119      print(f"Sistema operativo : {platform.platform()}")
 120      print(f"Procesador        : {platform.processor() or 'No disponible'}")
 121      print(f"Nucleos logicos   : {os.cpu_count()}")
 122      print(f"Python            : {platform.python_version()}")
 123      print(f"Semilla           : {SEED}   Repeticiones por celda: {REPETICIONES}")
 124      print("Medida            : mediana de time.perf_counter() sobre la llamada al solver")
 125      print("=" * 96)
 126  
 127      # ---------- Tabla 1: problema base (objetivo W(pi)) ----------
 128      print("\nTABLA 1. Problema base — objetivo W(pi) = suma de tiempos acumulados")
 129      print("| n | Fuerza bruta (ms) | Vuelta Atras (ms) | Voraz SPT (ms) | Optimo verificado |")
 130      print("|---:|---:|---:|---:|:---:|")
 131      for n in N_CHICOS:
 132          t = generar_tiempos(n)
 133          c_fb, _ = fuerza_bruta_fontanero(t)
 134          c_bt, _ = backtracking_fontanero(t)
 135          c_vz, _ = voraz_fontanero(t)
 136          t_fb = medir(fuerza_bruta_fontanero, t)
 137          t_bt = medir(backtracking_fontanero, t)
 138          t_vz = medir(voraz_fontanero, t)
 139          ok = abs(c_fb - c_bt) < 1e-6 and abs(c_fb - c_vz) < 1e-6
 140          print(f"| {n} | {fmt(t_fb)} | {fmt(t_bt)} | {fmt(t_vz)} | {'Si' if ok else 'NO'} |")
 141  
 142      # ---------- Tabla 2: escalabilidad del problema base ----------
 143      print("\nTABLA 2. Escalabilidad del problema base (solo algoritmos polinomiales)")
 144      print("| n | Vuelta Atras (ms) | Voraz SPT (ms) | Costo optimo W(pi) |")
 145      print("|---:|---:|---:|---:|")
 146      for n in N_GRANDES:
 147          t = generar_tiempos(n)
 148          c_vz, _ = voraz_fontanero(t)
 149          # Backtracking solo hasta donde sea razonable (n = 20).
 150          t_bt = medir(backtracking_fontanero, t) if n <= 20 else None
 151          print(f"| {n} | {fmt(t_bt)} | {fmt(medir(voraz_fontanero, t))} | {c_vz:.1f} |")
 152  
 153      # ---------- Tabla 3: generalizaciones ----------
 154      print("\nTABLA 3. Generalizaciones — objetivos distintos a W(pi)")
 155      print("| n | Regla de Smith (ms) | 2 fontaneros (ms) | Costo Smith | Costo 2 fontaneros |")
 156      print("|---:|---:|---:|---:|---:|")
 157      for n in N_CHICOS + N_GRANDES:
 158          if n > 1000:
 159              # Para n muy grande se omite el calculo del costo para no duplicar trabajo.
 160              t = generar_tiempos(n)
 161              w = generar_pesos(n)
 162              t_sm = medir(voraz_fontanero_con_pesos, t, w)
 163              t_m2 = medir(voraz_multiples_fontaneros, t, 2)
 164              print(f"| {n} | {fmt(t_sm)} | {fmt(t_m2)} | — | — |")
 165              continue
 166          t = generar_tiempos(n)
 167          w = generar_pesos(n)
 168          c_sm, _ = voraz_fontanero_con_pesos(t, w)
 169          c_m2, _ = voraz_multiples_fontaneros(t, 2)
 170          t_sm = medir(voraz_fontanero_con_pesos, t, w)
 171          t_m2 = medir(voraz_multiples_fontaneros, t, 2)
 172          print(f"| {n} | {fmt(t_sm)} | {fmt(t_m2)} | {c_sm:.1f} | {c_m2:.1f} |")
 173  
 174      # ---------- Verificacion exhaustiva ----------
 175      print("\nTABLA 4. Verificacion de optimalidad por enumeracion exhaustiva")
 176      print("| n | Smith = optimo (n! permutaciones) | 2 fontaneros = optimo (2^n asignaciones) |")
 177      print("|---:|:---:|:---:|")
 178      for n in [4, 5, 6, 7]:
 179          t = generar_tiempos(n)
 180          w = generar_pesos(n)
 181          ok_sm = verificar_smith(t, w)
 182          ok_m2 = verificar_multiples(t, 2)
 183          print(f"| {n} | {'Si' if ok_sm else 'NO'} | {'Si' if ok_m2 else 'NO'} |")
 184  
 185      print("\n" + "=" * 96)
 186      print("FIN DEL BENCHMARK")
 187      print("=" * 96)
 188  
 189  
 190  if __name__ == "__main__":
 191      main()
```

## Indice de funciones propias

| Funcion | Lineas | Proposito |
|---|---|---|
| `calcular_tiempo_espera_total` | 24-34 | Calcula W(pi) = suma (n-i) * t_i |
| `fuerza_bruta_fontanero` | 37-57 | Enumera las n! permutaciones y conserva la mejor |
| `voraz_fontanero` | 60-76 | Ordena por SPT y devuelve indices |
| `backtracking_fontanero` | 79-133 | Busqueda DFS con cota inferior ajustada |
| `cota_inferior_parcial` | 94-107 | Cota del prefijo completando con SPT |
| `backtrack` | 112-132 | Recursion con poda por cota |
| `voraz_fontanero_con_pesos` | 136-153 | Regla de Smith: ordena por t_i / w_i |
| `voraz_multiples_fontaneros` | 156-176 | Reparte en round-robin entre m cuadrillas |
| `generar_tiempos` | 41-44 | Duraciones deterministas en [5.0, 120.0] |
| `generar_pesos` | 47-50 | Prioridades deterministas en [1.0, 5.0] |
| `medir` | 53-60 | Mediana de cinco tiempos en milisegundos |
| `fmt` | 63-72 | Formatea la celda segun la magnitud |
| `verificar_smith` | 75-87 | Oraculo por las n! permutaciones ponderadas |
| `verificar_multiples` | 90-112 | Oraculo por las 2^n asignaciones con SPT interno |
| `main` | 115-191 | Imprime entorno, cuatro tablas y verificacion |
| `main (fuerza bruta)` | 15-42 | CLI de la fuerza bruta: lee tiempos y muestra el optimo |
| `main (voraz)` | 13-37 | CLI del voraz SPT |
| `main (vuelta atras)` | 13-37 | CLI de la vuelta atras con poda |
| `main (Smith)` | 14-45 | CLI de Smith con --pesos |
| `main (multiples)` | 14-44 | CLI de multiples fontaneros con -m |

## Funciones y modulos nativos utilizados

| Funcion o modulo | Papel concreto |
|---|---|
| `itertools.permutations` | Genera las permutaciones de la fuerza bruta y de los oraculos. |
| `itertools.product` | Enumera las m^n asignaciones del caso paralelo. |
| `sorted` | Ordena por duracion en SPT y por el cociente t_i/w_i en Smith. |
| `enumerate` | Conserva el indice original mientras se ordenan las duraciones. |
| `time.perf_counter` | Reloj monotónico usado en las mediciones. |
| `statistics.median` | Resumen robusto de las cinco muestras. |
| `random.Random` | Generador independiente por tamaño, con semilla fija. |
| `random.uniform` | Duraciones y pesos aleatorios dentro de un rango. |
| `platform.platform, processor, python_version` | Datos del entorno impresos al inicio. |
| `os.cpu_count` | Numero de CPU logicas informadas en la cabecera. |
| `float('inf')` | Valor inicial para la mejor solucion en los oraculos. |
| `argparse` | Lee los tiempos y las opciones de los cinco runners. |
| `sys.stderr` | Aviso de la fuerza bruta cuando n es grande. |
