"""Ejecutar la regla de Smith con clientes prioritarios.

Uso: python3 solver_smith.py 15 8 30 10 5 --pesos 1 3 2 1 5
Ordena por t_i / w_i de menor a mayor. Minimiza la suma w_i * C_i,
que NO es el objetivo W(pi) del problema base.
"""

import argparse
import time

from fontanero_solvers import voraz_fontanero_con_pesos


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Regla de Smith: ordena por t_i / w_i (objetivo suma w_i*C_i)."
    )
    parser.add_argument("tiempos", nargs="+", type=float,
                        help="duraciones de las reparaciones en minutos")
    parser.add_argument("--pesos", nargs="+", type=float, required=True,
                        help="prioridades de los clientes, una por duracion")
    args = parser.parse_args()

    if any(t <= 0 for t in args.tiempos):
        parser.error("las duraciones deben ser positivas")
    if any(w <= 0 for w in args.pesos):
        parser.error("los pesos deben ser positivos")
    if len(args.pesos) != len(args.tiempos):
        parser.error("debe haber un peso por cada duracion")

    inicio = time.perf_counter()
    costo, orden = voraz_fontanero_con_pesos(args.tiempos, args.pesos)
    elapsed = (time.perf_counter() - inicio) * 1000.0

    print("Tecnica       : Regla de Smith (Theta(n log n))")
    print(f"Entrada       : {list(args.tiempos)}")
    print(f"Pesos         : {args.pesos}")
    print(f"Orden opto (indices) : {orden}")
    print(f"Duraciones en orden  : {[args.tiempos[i] for i in orden]}")
    print(f"Costo suma w_i*C_i : {costo:.1f}")
    print(f"Tiempo        : {elapsed:.4f} ms")


if __name__ == "__main__":
    main()
