"""Ejecutar la generalizacion con multiples fontaneros.

Uso: python3 solver_multiples.py 15 8 30 10 5 -m 2
Ordena por SPT y reparte en round-robin entre m cuadrillas. Minimiza
la suma de finalizaciones en maquinas paralelas, no W(pi).
"""

import argparse
import time

from fontanero_solvers import voraz_multiples_fontaneros


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Multiples fontaneros: SPT y reparto round-robin entre m cuadrillas."
    )
    parser.add_argument("tiempos", nargs="+", type=float,
                        help="duraciones de las reparaciones en minutos")
    parser.add_argument("-m", "--fontaneros", type=int, default=2,
                        help="numero de cuadrillas (por defecto 2)")
    args = parser.parse_args()

    if any(t <= 0 for t in args.tiempos):
        parser.error("las duraciones deben ser positivas")
    if args.fontaneros < 1:
        parser.error("el numero de fontaneros debe ser al menos 1")

    inicio = time.perf_counter()
    costo, asignaciones = voraz_multiples_fontaneros(args.tiempos, args.fontaneros)
    elapsed = (time.perf_counter() - inicio) * 1000.0

    print("Tecnica       : Multiple fontanero (Theta(n log n))")
    print(f"Entrada       : {list(args.tiempos)}")
    print(f"Cuadrillas    : {args.fontaneros}")
    for fontanero, tareas in asignaciones.items():
        print(f"  Fontanero {fontanero}: indices {tareas} -> "
              f"duraciones {[args.tiempos[i] for i in tareas]}")
    print(f"Costo suma C_j : {costo:.1f} minutos")
    print(f"Tiempo        : {elapsed:.4f} ms")


if __name__ == "__main__":
    main()
