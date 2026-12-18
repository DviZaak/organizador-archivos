import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import organizador  # noqa: E402

MATERIAS = {
    "Base de datos": ["bd", "sql", "trigger"],
    "Estructura de datos": ["arbol", "arboles"],
}


def crear(carpeta, *nombres):
    for nombre in nombres:
        (carpeta / nombre).write_text("contenido")


def test_normalizar_quita_tildes_y_separadores():
    assert organizador.normalizar("Taller_Árboles-1.PDF") == "taller arboles 1 pdf"


def test_busca_materia_por_palabra_completa():
    assert organizador.buscar_materia("informe-triggers-BD.docx", MATERIAS) == "Base de datos"
    assert organizador.buscar_materia("abdomen.pdf", MATERIAS) is None


def test_si_no_hay_materia_usa_el_tipo(tmp_path):
    crear(tmp_path, "foto.png", "raro.xyz")
    plan = {o.name: d.parent.name for o, d in organizador.planear(tmp_path, MATERIAS)}
    assert plan == {"foto.png": "Imagenes", "raro.xyz": "Otros"}


def test_no_toca_archivos_ocultos_ni_subcarpetas(tmp_path):
    crear(tmp_path, ".oculto", "taller_sql.pdf")
    (tmp_path / "subcarpeta").mkdir()
    plan = organizador.planear(tmp_path, MATERIAS)
    assert [o.name for o, _ in plan] == ["taller_sql.pdf"]


def test_nombres_repetidos_no_se_sobrescriben(tmp_path):
    crear(tmp_path, "taller_sql.pdf")
    (tmp_path / "Base de datos").mkdir()
    crear(tmp_path / "Base de datos", "taller_sql.pdf")
    (origen, destino), = organizador.planear(tmp_path, MATERIAS)
    assert destino.name == "taller_sql (1).pdf"


def test_por_fecha_agrega_subcarpeta_de_mes(tmp_path):
    crear(tmp_path, "taller_sql.pdf")
    fecha = datetime(2026, 3, 15).timestamp()
    os.utime(tmp_path / "taller_sql.pdf", (fecha, fecha))
    (_, destino), = organizador.planear(tmp_path, MATERIAS, por_fecha=True)
    assert destino.parent.relative_to(tmp_path) == Path("Base de datos") / "2026-03"


def test_aplicar_y_deshacer_dejan_la_carpeta_igual(tmp_path):
    crear(tmp_path, "taller_sql.pdf", "foto.png")
    antes = sorted(p.name for p in tmp_path.iterdir())
    organizador.aplicar(tmp_path, organizador.planear(tmp_path, MATERIAS, por_fecha=True))
    assert not (tmp_path / "foto.png").exists()
    organizador.deshacer(tmp_path)
    assert sorted(p.name for p in tmp_path.iterdir()) == antes
