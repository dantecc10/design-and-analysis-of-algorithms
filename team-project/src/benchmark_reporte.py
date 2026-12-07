"""
Benchmark reproducible para el reporte comparativo de algoritmos del
Problema del Fontanero Diligente (implementaciones en Python).

Mide los cinco solvers de fontanero_solvers.py:
  1. Fuerza bruta          Theta(n * n!)
  2. Vuelta Atrás (poda)   O(n!) peor caso
  3. Voraz SPT             Theta(n log n)
  4. Regla de Smith        Theta(n log n)   [objetivo: suma w_i * C_i]
  5. m fontaneros (m=2)    Theta(n log n)   [objetivo: suma C_j en paralelo]

Protocolo: semilla fija, 5 repeticiones por celda, mediana con
time.perf_counter(). Solo se mide la llamada al solver.

Salida: tablas en Markdown + verificacion de optimalidad por enumeracion
exhaustiva en instancias pequenas. Redirigir a reporte/evidencia_benchmark.txt.
"""

import itertools
import os
import platform
import random
import statistics
import time
from typing import Callable, List, Tuple

from fontanero_solvers import (
    backtracking_fontanero,
    fuerza_bruta_fontanero,
    voraz_fontanero,
    voraz_fontanero_con_pesos,
    voraz_multiples_fontaneros,
)

SEED = 42
REPETICIONES = 5
N_CHICOS = [4, 5, 6, 8, 10]
N_GRANDES = [20, 30, 100, 1000, 10000, 100000]


def generar_tiempos(n: int) -> List[float]:
    """Duraciones deterministas en minutos, entre 5.0 y 120.0."""
    rng = random.Random(SEED + n)
    return [round(rng.uniform(5.0, 120.0), 1) for _ in range(n)]


def generar_pesos(n: int) -> List[float]:
    """Prioridades deterministas en el intervalo [1.0, 5.0]."""
    rng = random.Random(SEED + 1000 + n)
    return [round(rng.uniform(1.0, 5.0), 1) for _ in range(n)]


def medir(func: Callable, *args, repeticiones: int = REPETICIONES) -> float:
    """Devuelve la mediana de 'repeticiones' tiempos en milisegundos."""
    muestras = []
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        func(*args)
        muestras.append((time.perf_counter() - inicio) * 1000.0)
    return statistics.median(muestras)


def fmt(ms: float | None) -> str:
    if ms is None:
        return "—"
    if ms < 0.001:
        return f"{ms:.6f}"
    if ms < 1:
        return f"{ms:.4f}"
    if ms < 1000:
        return f"{ms:.3f}"
    return f"{ms / 1000.0:.3f} s"


def verificar_smith(tiempos: List[float], pesos: List[float]) -> bool:
    """Enumera todas las permutaciones y compara el objetivo suma w_i*C_i."""
    n = len(tiempos)
    mejor = float("inf")
    for perm in itertools.permutations(range(n)):
        acumulado = 0.0
        costo = 0.0
        for idx in perm:
            acumulado += tiempos[idx]
            costo += pesos[idx] * acumulado
        mejor = min(mejor, costo)
    obtenido, _ = voraz_fontanero_con_pesos(tiempos, pesos)
    return abs(obtenido - mejor) < 1e-6


def verificar_multiples(tiempos: List[float], m: int = 2) -> bool:
    """Enumera las m^n asignaciones; dentro de cada cuadrilla aplica SPT.

    Para un conjunto fijo de tareas asignadas a una maquina, el orden que
    minimiza la suma de finalizaciones es SPT, asi que el oraculo debe
    ordenar internamente cada cuadrilla antes de acumular.
    """
    n = len(tiempos)
    mejor = float("inf")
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
    obtenido, _ = voraz_multiples_fontaneros(tiempos, m)
    return abs(obtenido - mejor) < 1e-6


def main() -> None:
    print("=" * 96)
    print("   BENCHMARK REPRODUCIBLE — PROBLEMA DEL FONTANERO DILIGENTE (PYTHON)")
    print("=" * 96)
    print(f"Sistema operativo : {platform.platform()}")
    print(f"Procesador        : {platform.processor() or 'No disponible'}")
    print(f"Nucleos logicos   : {os.cpu_count()}")
    print(f"Python            : {platform.python_version()}")
    print(f"Semilla           : {SEED}   Repeticiones por celda: {REPETICIONES}")
    print("Medida            : mediana de time.perf_counter() sobre la llamada al solver")
    print("=" * 96)

    # ---------- Tabla 1: problema base (objetivo W(pi)) ----------
    print("\nTABLA 1. Problema base — objetivo W(pi) = suma de tiempos acumulados")
    print("| n | Fuerza bruta (ms) | Vuelta Atras (ms) | Voraz SPT (ms) | Optimo verificado |")
    print("|---:|---:|---:|---:|:---:|")
    for n in N_CHICOS:
        t = generar_tiempos(n)
        c_fb, _ = fuerza_bruta_fontanero(t)
        c_bt, _ = backtracking_fontanero(t)
        c_vz, _ = voraz_fontanero(t)
        t_fb = medir(fuerza_bruta_fontanero, t)
        t_bt = medir(backtracking_fontanero, t)
        t_vz = medir(voraz_fontanero, t)
        ok = abs(c_fb - c_bt) < 1e-6 and abs(c_fb - c_vz) < 1e-6
        print(f"| {n} | {fmt(t_fb)} | {fmt(t_bt)} | {fmt(t_vz)} | {'Si' if ok else 'NO'} |")

    # ---------- Tabla 2: escalabilidad del problema base ----------
    print("\nTABLA 2. Escalabilidad del problema base (solo algoritmos polinomiales)")
    print("| n | Vuelta Atras (ms) | Voraz SPT (ms) | Costo optimo W(pi) |")
    print("|---:|---:|---:|---:|")
    for n in N_GRANDES:
        t = generar_tiempos(n)
        c_vz, _ = voraz_fontanero(t)
        # Backtracking solo hasta donde sea razonable (n = 20).
        t_bt = medir(backtracking_fontanero, t) if n <= 20 else None
        print(f"| {n} | {fmt(t_bt)} | {fmt(medir(voraz_fontanero, t))} | {c_vz:.1f} |")

    # ---------- Tabla 3: generalizaciones ----------
    print("\nTABLA 3. Generalizaciones — objetivos distintos a W(pi)")
    print("| n | Regla de Smith (ms) | 2 fontaneros (ms) | Costo Smith | Costo 2 fontaneros |")
    print("|---:|---:|---:|---:|---:|")
    for n in N_CHICOS + N_GRANDES:
        if n > 1000:
            # Para n muy grande se omite el calculo del costo para no duplicar trabajo.
            t = generar_tiempos(n)
            w = generar_pesos(n)
            t_sm = medir(voraz_fontanero_con_pesos, t, w)
            t_m2 = medir(voraz_multiples_fontaneros, t, 2)
            print(f"| {n} | {fmt(t_sm)} | {fmt(t_m2)} | — | — |")
            continue
        t = generar_tiempos(n)
        w = generar_pesos(n)
        c_sm, _ = voraz_fontanero_con_pesos(t, w)
        c_m2, _ = voraz_multiples_fontaneros(t, 2)
        t_sm = medir(voraz_fontanero_con_pesos, t, w)
        t_m2 = medir(voraz_multiples_fontaneros, t, 2)
        print(f"| {n} | {fmt(t_sm)} | {fmt(t_m2)} | {c_sm:.1f} | {c_m2:.1f} |")

    # ---------- Verificacion exhaustiva ----------
    print("\nTABLA 4. Verificacion de optimalidad por enumeracion exhaustiva")
    print("| n | Smith = optimo (n! permutaciones) | 2 fontaneros = optimo (2^n asignaciones) |")
    print("|---:|:---:|:---:|")
    for n in [4, 5, 6, 7]:
        t = generar_tiempos(n)
        w = generar_pesos(n)
        ok_sm = verificar_smith(t, w)
        ok_m2 = verificar_multiples(t, 2)
        print(f"| {n} | {'Si' if ok_sm else 'NO'} | {'Si' if ok_m2 else 'NO'} |")

    print("\n" + "=" * 96)
    print("FIN DEL BENCHMARK")
    print("=" * 96)


if __name__ == "__main__":
    main()
