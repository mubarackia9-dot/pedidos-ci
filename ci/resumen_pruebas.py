"""Convierte un reporte JUnit de pytest en una tabla Markdown.

Uso: python ci/resumen_pruebas.py reports/junit.xml "Python 3.12"
GitHub Actions muestra la salida en el resumen de cada ejecución.
"""

import sys
import xml.etree.ElementTree as ET
from pathlib import Path


def resumen(ruta, titulo):
    archivo = Path(ruta)
    if not archivo.exists():
        return f"### {titulo}\n\nNo se generó el reporte de pruebas.\n"

    raiz = ET.parse(archivo).getroot()
    suites = [raiz] if raiz.tag == "testsuite" else list(raiz.iter("testsuite"))
    total = sum(int(s.get("tests", 0)) for s in suites)
    fallos = sum(int(s.get("failures", 0)) + int(s.get("errors", 0)) for s in suites)
    omitidas = sum(int(s.get("skipped", 0)) for s in suites)
    aprobadas = total - fallos - omitidas
    estado = "✅ Aprobado" if fallos == 0 and total > 0 else "❌ Rechazado"

    lineas = [
        f"### {titulo}: {estado}",
        "",
        "| Total | Aprobadas | Fallidas | Omitidas |",
        "|---|---|---|---|",
        f"| {total} | {aprobadas} | {fallos} | {omitidas} |",
        "",
    ]
    fallidas = [
        caso.get("name")
        for caso in raiz.iter("testcase")
        if caso.find("failure") is not None or caso.find("error") is not None
    ]
    if fallidas:
        lineas += ["Pruebas fallidas:", ""] + [f"- `{nombre}`" for nombre in fallidas] + [""]
    return "\n".join(lineas)


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml"
    titulo = sys.argv[2] if len(sys.argv) > 2 else "Pruebas"
    print(resumen(ruta, titulo))
