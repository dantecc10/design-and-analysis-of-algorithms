"""Compila reporte_comparativo_python.md a PDF con Pandoc + XeLaTeX.

Los bloques Mermaid se renderizan primero a PNG con mermaid-cli (npx) y se
sustituyen por imagenes en una copia temporal del Markdown; el original se
conserva intacto para GitHub / VS Code.
"""

import re
import subprocess
import sys
from pathlib import Path

RUTA = Path(__file__).resolve().parent
ENTRADA = RUTA / "reporte_comparativo_python.md"
SALIDA = RUTA / "Reporte_Comparativo_Python.pdf"
TEMP = RUTA / "_reporte_para_pdf.md"
DIAGRAMAS = RUTA / "diagramas"

BLOQUE_MERMAID = re.compile(r"```mermaid\n(.*?)\n```", re.S)


def renderizar_diagramas(texto: str) -> str:
    DIAGRAMAS.mkdir(exist_ok=True)
    contador = [0]

    def sustituir(match: re.Match) -> str:
        contador[0] += 1
        numero = contador[0]
        codigo = match.group(1)
        mmd = DIAGRAMAS / f"diagrama_{numero}.mmd"
        png = DIAGRAMAS / f"diagrama_{numero}.png"
        mmd.write_text(codigo + "\n", encoding="utf-8")
        comando = [
            "npx", "-y", "@mermaid-js/mermaid-cli",
            "-i", str(mmd), "-o", str(png), "-s", "2", "-b", "white",
        ]
        print(f"Renderizando diagrama {numero}...", flush=True)
        subprocess.run(comando, check=True, cwd=RUTA,
                       stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        return f"![](diagramas/diagrama_{numero}.png)"

    return BLOQUE_MERMAID.sub(sustituir, texto)


def main() -> int:
    if not ENTRADA.exists():
        print(f"No se encuentra {ENTRADA}")
        return 1

    original = ENTRADA.read_text(encoding="utf-8")
    procesado = renderizar_diagramas(original)
    TEMP.write_text(procesado, encoding="utf-8")

    comando = [
        "pandoc", str(TEMP),
        "-o", str(SALIDA),
        "--pdf-engine=xelatex",
        "-V", "geometry:margin=2.5cm",
        "-V", "colorlinks=true",
        "-V", "lang=es",
        "-V", "mainfont=DejaVu Serif",
        "-V", "monofont=DejaVu Sans Mono",
    ]
    print("Compilando PDF con pandoc + xelatex...", flush=True)
    resultado = subprocess.run(comando, cwd=RUTA, capture_output=True, text=True)
    if resultado.returncode != 0:
        print(resultado.stderr[-3000:])
        return resultado.returncode

    TEMP.unlink(missing_ok=True)
    print(f"Generado: {SALIDA} ({SALIDA.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
