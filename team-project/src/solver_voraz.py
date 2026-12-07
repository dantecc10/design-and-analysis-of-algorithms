"""Ejecutar el algoritmo voraz SPT del Fontanero Diligente.

Uso: python3 solver_voraz.py 15 8 30 10 5
Ordena las reparaciones de menor a mayor duracion. Es el optimo exacto.
"""

import argparse
import time

from fontanero_solvers import voraz_fontanero


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Voraz SPT: ordena por duracion ascendente (optimo exacto)."
    )
    parser.add_argument("tiempos", nargs="+", type=float,
                        help="duraciones de las reparaciones en minutos")
    args = parser.parse_args()

    if any(t <= 0 for t in args.tiempos):
        parser.error("las duraciones deben ser positivas")

    inicio = time.perf_counter()
    costo, orden = voraz_fontanero(args.tiempos)
    elapsed = (time.perf_counter() - inicio) * 1000.0

    print("Tecnica       : Voraz SPT (Theta(n log n))")
    print(f"Entrada       : {list(args.tiempos)}")
    print(f"Orden opto (indices) : {orden}")
    print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
    print(f"Costo W(pi)   : {costo:.1f} minutos")
    print(f"Tiempo        : {elapsed:.4f} ms")


if __name__ == "__main__":
    main()
