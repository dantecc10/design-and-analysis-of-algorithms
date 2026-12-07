"""Genera CODE.md con el codigo Python numerado y el indice de funciones.

Fuentes: team-project/src/fontanero_solvers.py y
         team-project/src/benchmark_reporte.py
Salida:  CODE.md en esta misma carpeta.
"""

from pathlib import Path

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
FUENTES = [
    ("src/fontanero_solvers.py", "Modulo de los cinco solvers del Fontanero Diligente"),
    ("src/solver_fuerza_bruta.py", "Runner independiente de la fuerza bruta"),
    ("src/solver_voraz.py", "Runner independiente del voraz SPT"),
    ("src/solver_backtracking.py", "Runner independiente de la vuelta atras"),
    ("src/solver_smith.py", "Runner independiente de la regla de Smith"),
    ("src/solver_multiples.py", "Runner independiente de multiples fontaneros"),
    ("src/benchmark_reporte.py", "Script de medicion, tablas y oraculos de optimalidad"),
]

FUNCIONES_PROPIAS = [
    ("calcular_tiempo_espera_total", "24-34", "Calcula W(pi) = suma (n-i) * t_i"),
    ("fuerza_bruta_fontanero", "37-57", "Enumera las n! permutaciones y conserva la mejor"),
    ("voraz_fontanero", "60-76", "Ordena por SPT y devuelve indices"),
    ("backtracking_fontanero", "79-133", "Busqueda DFS con cota inferior ajustada"),
    ("cota_inferior_parcial", "94-107", "Cota del prefijo completando con SPT"),
    ("backtrack", "112-132", "Recursion con poda por cota"),
    ("voraz_fontanero_con_pesos", "136-153", "Regla de Smith: ordena por t_i / w_i"),
    ("voraz_multiples_fontaneros", "156-176", "Reparte en round-robin entre m cuadrillas"),
    ("generar_tiempos", "41-44", "Duraciones deterministas en [5.0, 120.0]"),
    ("generar_pesos", "47-50", "Prioridades deterministas en [1.0, 5.0]"),
    ("medir", "53-60", "Mediana de cinco tiempos en milisegundos"),
    ("fmt", "63-72", "Formatea la celda segun la magnitud"),
    ("verificar_smith", "75-87", "Oraculo por las n! permutaciones ponderadas"),
    ("verificar_multiples", "90-112", "Oraculo por las 2^n asignaciones con SPT interno"),
    ("main", "115-191", "Imprime entorno, cuatro tablas y verificacion"),
    ("main (fuerza bruta)", "15-42", "CLI de la fuerza bruta: lee tiempos y muestra el optimo"),
    ("main (voraz)", "13-37", "CLI del voraz SPT"),
    ("main (vuelta atras)", "13-37", "CLI de la vuelta atras con poda"),
    ("main (Smith)", "14-45", "CLI de Smith con --pesos"),
    ("main (multiples)", "14-44", "CLI de multiples fontaneros con -m"),
]

NATIVAS = [
    ("itertools.permutations", "Genera las permutaciones de la fuerza bruta y de los oraculos."),
    ("itertools.product", "Enumera las m^n asignaciones del caso paralelo."),
    ("sorted", "Ordena por duracion en SPT y por el cociente t_i/w_i en Smith."),
    ("enumerate", "Conserva el indice original mientras se ordenan las duraciones."),
    ("time.perf_counter", "Reloj monotónico usado en las mediciones."),
    ("statistics.median", "Resumen robusto de las cinco muestras."),
    ("random.Random", "Generador independiente por tamaño, con semilla fija."),
    ("random.uniform", "Duraciones y pesos aleatorios dentro de un rango."),
    ("platform.platform, processor, python_version", "Datos del entorno impresos al inicio."),
    ("os.cpu_count", "Numero de CPU logicas informadas en la cabecera."),
    ("float('inf')", "Valor inicial para la mejor solucion en los oraculos."),
    ("argparse", "Lee los tiempos y las opciones de los cinco runners."),
    ("sys.stderr", "Aviso de la fuerza bruta cuando n es grande."),
]


def main() -> None:
    lineas = ["# Código Python numerado — Fontanero Diligente", ""]
    lineas.append(
        "Generado por `generate_code.py` a partir de las fuentes reales en `team-project/src/`. "
        "El contenido es el codigo actual, sin resúmenes ni recortes."
    )
    lineas.append("")

    for ruta_relativa, descripcion in FUENTES:
        ruta = RAIZ / ruta_relativa
        texto = ruta.read_text(encoding="utf-8").splitlines()
        lineas.append(f"## {ruta_relativa}")
        lineas.append("")
        lineas.append(descripcion)
        lineas.append("")
        lineas.append("```python")
        for numero, linea in enumerate(texto, 1):
            lineas.append(f"{numero:4d}  {linea}")
        lineas.append("```")
        lineas.append("")

    lineas.append("## Indice de funciones propias")
    lineas.append("")
    lineas.append("| Funcion | Lineas | Proposito |")
    lineas.append("|---|---|---|")
    for nombre, rango, proposito in FUNCIONES_PROPIAS:
        lineas.append(f"| `{nombre}` | {rango} | {proposito} |")
    lineas.append("")

    lineas.append("## Funciones y modulos nativos utilizados")
    lineas.append("")
    lineas.append("| Funcion o modulo | Papel concreto |")
    lineas.append("|---|---|")
    for nombre, papel in NATIVAS:
        lineas.append(f"| `{nombre}` | {papel} |")
    lineas.append("")

    salida = CARPETA / "CODE.md"
    salida.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Generado: {salida}")


if __name__ == "__main__":
    main()
