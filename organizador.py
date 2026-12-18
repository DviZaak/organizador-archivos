"""Organiza los archivos de una carpeta por materia o, si no hay coincidencia, por tipo.

Por defecto solo muestra lo que haría. Para mover los archivos hay que usar --aplicar,
y con --deshacer se devuelve todo a su lugar.
"""

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ARCHIVO_LOG = ".organizador_log.json"
ARCHIVO_MATERIAS = Path(__file__).with_name("materias.json")

TIPOS = {
    "Documentos": {".pdf", ".doc", ".docx", ".txt", ".odt"},
    "Presentaciones": {".ppt", ".pptx", ".key"},
    "Hojas de calculo": {".xls", ".xlsx", ".csv"},
    "Imagenes": {".png", ".jpg", ".jpeg", ".gif", ".webp"},
    "Codigo": {".py", ".java", ".cs", ".sql", ".js", ".html", ".css", ".ipynb"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz"},
}


def normalizar(texto):
    """Pasa a minusculas, quita tildes y cambia _ y - por espacios."""
    sin_tildes = unicodedata.normalize("NFD", texto)
    sin_tildes = "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")
    return re.sub(r"[_\-.]+", " ", sin_tildes.lower())


def cargar_materias(ruta):
    with open(ruta, encoding="utf-8") as f:
        return json.load(f)


def buscar_materia(nombre, materias):
    nombre_norm = normalizar(nombre)
    for materia, palabras in materias.items():
        for palabra in palabras:
            patron = r"\b" + re.escape(normalizar(palabra)) + r"\b"
            if re.search(patron, nombre_norm):
                return materia
    return None


def buscar_tipo(archivo):
    extension = archivo.suffix.lower()
    for tipo, extensiones in TIPOS.items():
        if extension in extensiones:
            return tipo
    return "Otros"


def planear(carpeta, materias):
    """Devuelve una lista de (origen, destino) sin tocar nada."""
    plan = []
    reservados = set()
    for archivo in sorted(carpeta.iterdir()):
        if not archivo.is_file() or archivo.name.startswith("."):
            continue
        if archivo.name == Path(__file__).name:
            continue
        subcarpeta = buscar_materia(archivo.name, materias) or buscar_tipo(archivo)
        destino = destino_libre(carpeta / subcarpeta / archivo.name, reservados)
        reservados.add(destino)
        plan.append((archivo, destino))
    return plan


def destino_libre(destino, reservados):
    """Si ya existe un archivo con ese nombre, agrega (1), (2), etc."""
    candidato = destino
    n = 1
    while candidato.exists() or candidato in reservados:
        candidato = destino.with_name(f"{destino.stem} ({n}){destino.suffix}")
        n += 1
    return candidato


def aplicar(carpeta, plan):
    movimientos = []
    for origen, destino in plan:
        destino.parent.mkdir(exist_ok=True)
        shutil.move(str(origen), str(destino))
        movimientos.append({"origen": str(origen), "destino": str(destino)})
    log = carpeta / ARCHIVO_LOG
    with open(log, "w", encoding="utf-8") as f:
        json.dump(movimientos, f, ensure_ascii=False, indent=2)


def deshacer(carpeta):
    log = carpeta / ARCHIVO_LOG
    if not log.exists():
        print("No hay nada que deshacer en esta carpeta.")
        return
    with open(log, encoding="utf-8") as f:
        movimientos = json.load(f)
    for mov in reversed(movimientos):
        origen, destino = Path(mov["origen"]), Path(mov["destino"])
        if destino.exists():
            shutil.move(str(destino), str(origen))
            if not any(destino.parent.iterdir()):
                destino.parent.rmdir()
    log.unlink()
    print(f"Se devolvieron {len(movimientos)} archivos a su lugar.")


def main():
    parser = argparse.ArgumentParser(description="Ordena una carpeta por materia o tipo de archivo.")
    parser.add_argument("carpeta", help="carpeta que quieres ordenar")
    parser.add_argument("--aplicar", action="store_true", help="mueve los archivos de verdad")
    parser.add_argument("--deshacer", action="store_true", help="revierte la ultima organizacion")
    parser.add_argument("--materias", default=str(ARCHIVO_MATERIAS), help="archivo JSON con las materias")
    args = parser.parse_args()

    carpeta = Path(args.carpeta).expanduser().resolve()
    if not carpeta.is_dir():
        sys.exit(f"No encuentro la carpeta: {carpeta}")

    if args.deshacer:
        deshacer(carpeta)
        return

    plan = planear(carpeta, cargar_materias(args.materias))
    if not plan:
        print("No hay archivos para organizar.")
        return

    for origen, destino in plan:
        print(f"{origen.name}  ->  {destino.parent.name}/")

    if args.aplicar:
        aplicar(carpeta, plan)
        print(f"\nListo: {len(plan)} archivos organizados.")
    else:
        print(f"\nSimulacion: {len(plan)} archivos. Usa --aplicar para moverlos.")


if __name__ == "__main__":
    main()
