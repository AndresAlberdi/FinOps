"""Única puerta de escritura del generador: todo archivo de salida queda dentro de datos/."""

import sys
from pathlib import Path

DATOS = Path(__file__).resolve().parents[2] / "datos"


def ruta_en_datos(ruta):
    """Devuelve la ruta resuelta si cae dentro de datos/; si no, detiene el script."""
    destino = Path(ruta).resolve()
    if not destino.is_relative_to(DATOS.resolve()):
        sys.exit(f"La salida {destino} está fuera de datos/: no se escribe.")
    return destino


def escribir_en_datos(ruta, texto):
    destino_en_datos = ruta_en_datos(ruta)
    destino_en_datos.parent.mkdir(parents=True, exist_ok=True)
    destino_en_datos.write_text(texto, encoding="utf-8")
