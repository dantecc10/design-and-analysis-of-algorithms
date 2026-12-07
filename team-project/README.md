# Proyecto en Equipo: Trabajo de Investigación y Exposición
## Análisis y Diseño de Algoritmos — BUAP

> **Docente:** Mtra. Irene Olaya Ayaquica Martínez  
> **Tema Seleccionado:** El Problema del Fontanero Diligente (*Single-Machine Scheduling / Minimización del Tiempo de Espera*)  
> **Integrantes:**  
> • **Dante Castelán Carpinteyro** (Matrícula: 202320271)  
> • **Yoshua Rameli Adán Pérez**  
> **Ponderación:** 30% de la calificación final (20% Reporte escrito + 10% Exposición oral)  
> **Formato de Entrega:** Carpeta comprimida `ApellidoPaterno_ApellidoMaterno_Nombre.rar` con el reporte en PDF y el archivo de las diapositivas.

---

## 📁 Estructura del Proyecto

El repositorio está organizado de forma modular para facilitar el trabajo colaborativo y la culminación del proyecto:

```text
team-project/
├── README.md                          # Visión general y guía rápida del proyecto (este archivo)
├── task.md                            # Especificación y requerimientos oficiales de la materia
├── PLAN_DE_TRABAJO.md                 # Plan maestro y guía de relevo para tu compañero (RACI y Checklist)
│
├── reporte/                           # Entregable 1: Reporte de Investigación Escrito (20%)
│   ├── reporte_investigacion.md       # Documento formal completo con rigor matemático y demostraciones
│   ├── reporte_base_yoshua.md         # Insumo en Markdown limpio para el trabajo de Yoshua
│   ├── compilacion_pdf.md             # Instrucciones para compilar el reporte a 'Reporte_Investigacion.pdf'
│   ├── reporte_comparativo_python.md  # Reporte comparativo de los 5 solvers Python (ambos autores)
│   ├── Reporte_Comparativo_Python.pdf # PDF generado con Pandoc + XeLaTeX
│   ├── evidencia_benchmark.txt        # Transcripción real de la ejecución del benchmark
│   ├── compilar_reporte.py            # Convierte Mermaid a PNG y compila el PDF
│   ├── diagramas/                     # Fuentes .mmd y PNG de las 4 figuras del reporte
│   └── codigo_python/                 # Reporte y guías para exponer los solvers Python
│       ├── REPORT.md                  # Reporte completo: 11 secciones, sin bitácora
│       ├── Reporte_Codigo_Python.pdf  # PDF del reporte, con 4 diagramas Mermaid
│       ├── plantilla_diapositivas_python.md  # 12 diapositivas Marp para exponer
│       ├── Presentacion_Codigo_Python.pdf    # Diapositivas exportadas
│       ├── CODE.md                    # Código numerado de siete archivos + índice de funciones
│       ├── GUIA_ESTUDIO.md            # Preguntas y respuestas para la defensa
│       ├── GUIA_DE_USO.md             # Comandos, guion de 6 minutos y fallos típicos
│       ├── generate_code.py           # Regenera CODE.md desde las fuentes
│       ├── compilar_reporte.py        # Regenera el PDF desde REPORT.md
│       └── diagramas/                 # Fuentes .mmd y PNG del reporte de código
│
├── presentacion/                      # Entregable 2: Material para la Exposición Oral (10%)
│   ├── guion_y_diapositivas.md        # Estructura diapositiva por diapositiva con contenido y notas del orador
│   └── plantilla_presentacion.md      # Diapositivas formateadas en Marp (exportables a PDF, PPTX o Canva)
│
├── src/                               # Soporte Computacional y Evidencia Empírica (Python)
│   ├── fontanero_solvers.py           # Algoritmos: Fuerza Bruta, Voraz SPT, Backtracking, Pesos y Paralelo
│   ├── tsp_solvers.py                 # Algoritmos para el Agente Viajero (referencia de Ramificación y Poda)
│   ├── benchmark.py                   # Script de evaluación empírica de tiempos de ejecución y calidad
│   ├── benchmark_reporte.py           # Benchmark del reporte: 5 solvers, 5 repeticiones, mediana y oráculos
│   ├── solver_fuerza_bruta.py         # Runner CLI: python3 solver_fuerza_bruta.py 15 8 30 10 5
│   ├── solver_voraz.py                # Runner CLI del voraz SPT
│   ├── solver_backtracking.py         # Runner CLI de la vuelta atrás
│   ├── solver_smith.py                # Runner CLI de la regla de Smith (--pesos)
│   └── solver_multiples.py            # Runner CLI de múltiples fontaneros (-m)
│
└── code/                              # Implementación C++ de Yoshua + documentación de la revisión
    ├── Adán_Pérez_Yoshua_Rameli 1.zip # ZIP original: fuentes, ejecutable y reporte individual
    ├── main.cpp                       # Entrada, cronómetro y despacho de las tres técnicas
    ├── voraz.cpp                      # Regla SPT (Θ(n log n))
    ├── backtracking.cpp               # Vuelta Atrás con poda por cota inferior
    ├── ramificacion_poda.cpp          # Ramificación y Poda con cola de prioridad
    ├── documentacion_tecnica_cpp.md   # Revisión técnica: arquitectura, complejidades, Python ↔ C++
    ├── guia_exposicion_cpp.md         # Guion de exposición diapositiva por diapositiva + Q&A
    └── plantilla_diapositivas_cpp.md  # Diapositivas Marp con diagramas Mermaid (exportables a PDF)
```

Los `.cpp` están descomprimidos en `code/` para compilarlos directamente:

```bash
cd team-project/code
g++ -std=c++17 -Wall -Wextra -O2 main.cpp voraz.cpp backtracking.cpp ramificacion_poda.cpp -o fd
printf '5\n15 8 30 10 5\n' | ./fd
```

### Reporte comparativo de los algoritmos Python

[Nuevo reporte](reporte/reporte_comparativo_python.md) y [su PDF](reporte/Reporte_Comparativo_Python.pdf), a nombre de Dante y Yoshua. Evalúa los cinco solvers de `fontanero_solvers.py` con semilla fija y 5 repeticiones: fuerza bruta, voraz SPT, vuelta atrás, regla de Smith y dos fontaneros en paralelo. Incluye tablas de tiempos reales, verificación exhaustiva de optimalidad, análisis de complejidad paso a paso y 4 figuras Mermaid. La evidencia cruda está en [`evidencia_benchmark.txt`](reporte/evidencia_benchmark.txt).

```bash
cd team-project/src && python3 benchmark_reporte.py > ../reporte/evidencia_benchmark.txt
cd ../reporte && python3 compilar_reporte.py   # requiere pandoc, xelatex y npx
```

### Reporte y guías del código Python

Nuevo conjunto en [`reporte/codigo_python/`](reporte/codigo_python/), preparado para **exponer los solvers de Python** siguiendo el estilo de los reportes de Sistemas Operativos II: [`REPORT.md`](reporte/codigo_python/REPORT.md) (11 secciones, con comandos de ejecución, salida real, fragmentos explicados, diagramas Mermaid y sin bitácora), [`CODE.md`](reporte/codigo_python/CODE.md) con el código numerado, [`GUIA_ESTUDIO.md`](reporte/codigo_python/GUIA_ESTUDIO.md) y [`GUIA_DE_USO.md`](reporte/codigo_python/GUIA_DE_USO.md) con el guion de 6 minutos. Cada solver tiene además su propio ejecutable en `src/` (`solver_fuerza_bruta.py`, `solver_voraz.py`, `solver_backtracking.py`, `solver_smith.py`, `solver_multiples.py`), que se llama con las duraciones como argumentos. Incluye además [12 diapositivas Marp](reporte/codigo_python/plantilla_diapositivas_python.md) y su [PDF para proyectar](reporte/codigo_python/Presentacion_Codigo_Python.pdf). El PDF del reporte se regenera con `python3 compilar_reporte.py` y el de diapositivas con `npx @marp-team/marp-cli plantilla_diapositivas_python.md --pdf --allow-local-files -o Presentacion_Codigo_Python.pdf`, desde esa misma carpeta.

### Documentación del código C++ de Yoshua

Los tres archivos en `code/` documentan y preparan para exponer la implementación en C++17 paralela a `src/`:

* [Documentación técnica](code/documentacion_tecnica_cpp.md): inventario, modelo objetivo, análisis por archivo, complejidades paso a paso, correspondencia Python ↔ C++, recomendaciones de revisión y verificación cruzada (40 instancias contra la fuerza bruta de Python). Incluye 5 diagramas Mermaid.
* [Guion de exposición](code/guia_exposicion_cpp.md): 14 diapositivas con notas del orador, demostración en vivo, preguntas frecuentes y checklist. Incluye 10 diagramas Mermaid.
* [Plantilla Marp](code/plantilla_diapositivas_cpp.md): diapositivas listas para exportar con `npx @marp-team/marp-cli plantilla_diapositivas_cpp.md --pdf -o Presentacion_Codigo_CPP.pdf`.

---

## 🚀 Estado Actual y Flujo de Trabajo (Handover)

### Lo que ya está realizado:
1. **Especificación oficial estructurada:** Requisitos, rúbrica y reglas de entrega documentadas en [task.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/task.md).
2. **Marco teórico y matemático completo:** [reporte_investigacion.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/reporte/reporte_investigacion.md) y [reporte_base_yoshua.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/reporte/reporte_base_yoshua.md) cuentan con:
   * Resumen formal del problema.
   * Formulación matemática rigurosa y demostración de equivalencia del tiempo medio ponderado: $W(\pi) = \sum_{i=1}^n (n - i + 1) t_{\pi_i}$.
   * Análisis exhaustivo de 5 técnicas de diseño (Fuerza Bruta, Voraz SPT, Vuelta Atrás, Ramificación y Poda, Regla de Smith con pesos y $m$ fontaneros paralelos).
   * **Demostración matemática formal de optimalidad voraz** por el argumento de intercambio (*Exchange Argument*).
   * 4 aplicaciones interdisciplinarias reales (Planificación de CPU - SJF, Triage hospitalario, Servidores web/SQL y Mantenimiento industrial).
   * Demostración formal de pertenencia a las clases **$P$** y **$NP$**, y análisis de la frontera donde se vuelve **$NP\text{-Duro}$** (*Traveling Repairman Problem*).
   * 6 referencias bibliográficas canónicas (Guerequeta & Vallecillo, Brassard & Bratley, Cormen, Smith, Pinedo, Garey & Johnson).
3. **Código de algoritmos y benchmark funcional:** [fontanero_solvers.py](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/src/fontanero_solvers.py) y [benchmark.py](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/src/benchmark.py) ejecutados con éxito, comprobando que el método voraz resuelve 100,000 tareas en 54 milisegundos.
4. **Guion y diapositivas preparadas:** [guion_y_diapositivas.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/presentacion/guion_y_diapositivas.md) y [plantilla_presentacion.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/presentacion/plantilla_presentacion.md) listos con 13 diapositivas y guion de exposición.
5. **Código C++ de Yoshua revisado y documentado:** [documentacion_tecnica_cpp.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/code/documentacion_tecnica_cpp.md), [guia_exposicion_cpp.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/code/guia_exposicion_cpp.md) y [plantilla_diapositivas_cpp.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/code/plantilla_diapositivas_cpp.md): revisión técnica, guion y diapositivas con diagramas Mermaid, validados compilando con GCC 13.3.0 y contrastando 40 instancias aleatorias contra Python.

### Lo que le corresponde realizar a tu compañero:
1. **Revisar [PLAN_DE_TRABAJO.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/PLAN_DE_TRABAJO.md)** para entender el checklist y las responsabilidades.
2. **Generar el archivo de presentación visual:** Trasladar las diapositivas a PowerPoint, Canva, Google Slides o compilar la plantilla Marp a PDF/PPTX.
3. **Exportar el reporte a PDF:** Generar `Reporte_Investigacion.pdf` siguiendo [compilacion_pdf.md](file:///media/darkseid/DATA/Repos/design-and-analysis-of-algorithms/team-project/reporte/compilacion_pdf.md).
4. **Empaquetar y verificar:** Crear la carpeta y el comprimido `.rar` o `.zip` con el formato:
   * **Si sube Dante:** `Castelan_Carpinteyro_Dante.rar` conteniendo la carpeta `Castelan_Carpinteyro_Dante/`
   * **Si sube Yoshua:** `Adan_Perez_YoshuaRameli.rar` conteniendo la carpeta `Adan_Perez_YoshuaRameli/`
   ```text
   Castelan_Carpinteyro_Dante/   (o Adan_Perez_YoshuaRameli/)
   ├── Reporte_Investigacion.pdf
   └── Presentacion_Exposicion.pdf (o .pptx)
   ```

---

## ⚡ Comprobación Rápida de los Algoritmos

Para replicar las pruebas de rendimiento en cualquier máquina:
```bash
cd team-project/src
python3 benchmark.py
```
El script generará en consola la tabla comparativa con los tiempos de ejecución y porcentajes de error de las aproximaciones.
