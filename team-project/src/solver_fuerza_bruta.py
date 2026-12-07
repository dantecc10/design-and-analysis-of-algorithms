"""Ejecutar la fuerza bruta del Fontanero Diligente.

Uso: python3 solver_fuerza_bruta.py 15 8 30 10 5
Enumera las n! permutaciones y devuelve la de menor W(pi).
Aviso: crece como Theta(n * n!); a partir de n=11 puede tardar minutos.
"""

import argparse
import sys
import time

from fontanero_solvers import fuerza_bruta_fontanero


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Fuerza bruta: prueba todas las permutaciones de las duraciones."
    )
    parser.add_argument("tiempos", nargs="+", type=float,
                        help="duraciones de las reparaciones en minutos")
    args = parser.parse_args()

    if any(t <= 0 for t in args.tiempos):
        parser.error("las duraciones deben ser positivas")
    if len(args.tiempos) > 10:
        print("Aviso: con n > 10 la fuerza bruta puede tardar minutos.",
              file=sys.stderr)

    inicio = time.perf_counter()
    costo, orden = fuerza_bruta_fontanero(args.tiempos)
    elapsed = (time.perf_counter() - inicio) * 1000.0

    print("Tecnica       : Fuerza bruta (Theta(n * n!))")
    print(f"Entrada       : {list(args.tiempos)}")
    print(f"Orden opto (indices) : {orden}")
    print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
    print(f"Costo W(pi)   : {costo:.1f} minutos")
    print(f"Tiempo        : {elapsed:.4f} ms")


if __name__ == "__main__":
    main()
