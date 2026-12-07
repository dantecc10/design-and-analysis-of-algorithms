"""Ejecutar la vuelta atras con poda del Fontanero Diligente.

Uso: python3 solver_backtracking.py 15 8 30 10 5
Parte de la solucion voraz y descarta ramas cuya cota no mejora el mejor costo.
"""

import argparse
import time

from fontanero_solvers import backtracking_fontanero


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Vuelta atras: busqueda DFS con poda por cota inferior."
    )
    parser.add_argument("tiempos", nargs="+", type=float,
                        help="duraciones de las reparaciones en minutos")
    args = parser.parse_args()

    if any(t <= 0 for t in args.tiempos):
        parser.error("las duraciones deben ser positivas")

    inicio = time.perf_counter()
    costo, orden = backtracking_fontanero(args.tiempos)
    elapsed = (time.perf_counter() - inicio) * 1000.0

    print("Tecnica       : Vuelta atras con poda (O(n!) peor caso)")
    print(f"Entrada       : {list(args.tiempos)}")
    print(f"Orden opto (indices) : {orden}")
    print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
    print(f"Costo W(pi)   : {costo:.1f} minutos")
    print(f"Tiempo        : {elapsed:.4f} ms")


if __name__ == "__main__":
    main()
