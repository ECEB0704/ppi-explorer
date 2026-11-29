"""Validación de particiones y exportación CSV, sin abrir ventanas."""
import csv

from src.grafo import Grafo
from src.gui.vista_componentes import coinciden_particiones, exportar_componente


def test_validacion_compara_miembros_no_solo_cantidad():
    assert coinciden_particiones([[1, 2], [3, 4]], {1: 2, 2: 2, 3: 4, 4: 4})
    assert not coinciden_particiones([[1, 2], [3, 4]], {1: 1, 3: 1, 2: 2, 4: 2})
    assert not coinciden_particiones([[1, 2]], {1: 1})
    assert coinciden_particiones([], {})


def test_exportar_componente_y_aislado(tmp_path):
    g = Grafo([10, 20, 30, 99], [(10, 20), (20, 30)])
    ruta = tmp_path / "componente.csv"
    exportar_componente(ruta, 1, [10, 20, 30], g)
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        assert list(csv.DictReader(archivo)) == [
            {"componente": "1", "proteina": "10", "grado": "1"},
            {"componente": "1", "proteina": "20", "grado": "2"},
            {"componente": "1", "proteina": "30", "grado": "1"},
        ]
    exportar_componente(ruta, 2, [99], g)
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        assert list(csv.DictReader(archivo)) == [
            {"componente": "2", "proteina": "99", "grado": "0"},
        ]
