import importlib
import os
from datetime import datetime, timedelta
import pytest

mod = importlib.import_module(os.environ.get("MODULO", "src.reportes.priorizacion_antiguedad"))

BASE = datetime(2026, 11, 25, 10, 0, 0)


def _rep(uuid: str, distrito: str, intensidad: int, heridos: int, foto: bool, lat: float, lon: float, mins: int):
    return mod.ReporteConTiempo(
        cliente_uuid=uuid,
        distrito=distrito,
        intensidad=intensidad,
        heridos=heridos,
        tiene_foto=foto,
        latitud=lat,
        longitud=lon,
        timestamp=BASE + timedelta(minutes=mins),
    )


def test_01_ordena_por_gravedad_y_luego_por_antiguedad():
    reportes = [
        _rep("u1", "Yanahuara", 6, 0, True, -16.39, -71.54, 1),   # ALTA (min 1)
        _rep("u2", "Cayma", 8, 2, True, -16.38, -71.54, 5),       # CRITICA (min 5)
        _rep("u3", "Cerro Colorado", 7, 1, False, -16.37, -71.56, 2),  # CRITICA (min 2 - más antiguo)
        _rep("u4", "Miraflores", 4, 0, False, -16.40, -71.52, 0), # MEDIA (min 0)
    ]
    res = mod.priorizar_reportes_cola(reportes)
    ids = [r["uuid"] for r in res["cola_atencion"]]
    assert ids == ["u3", "u2", "u1", "u4"]
    assert res["descartados"] == []


def test_02_deduplica_por_uuid_y_ventana_temporal():
    reportes = [
        _rep("u1", "Cayma", 7, 1, True, -16.38, -71.54, 0),
        _rep("u1", "Cayma", 7, 1, True, -16.38, -71.54, 3),  # mismo UUID -> duplicado
        _rep("u2", "cayma", 7, 1, True, -16.38, -71.54, 5),  # mismo evento en <10 min -> duplicado
        _rep("u3", "Cayma", 7, 1, True, -16.38, -71.54, 15), # >10 min -> nuevo evento válido
    ]
    res = mod.priorizar_reportes_cola(reportes, ventana_dedup_minutos=10)
    assert [r["uuid"] for r in res["cola_atencion"]] == ["u1", "u3"]
    assert len(res["descartados"]) == 2
    assert all(d["motivo"] == "reporte_duplicado" for d in res["descartados"])


def test_03_rechaza_coordenadas_fuera_de_arequipa():
    reportes = [
        _rep("u-lima", "Miraflores", 8, 3, True, -12.12, -77.03, 0),  # Lima -> fuera de AQP
        _rep("u-aqp", "Cayma", 6, 0, True, -16.38, -71.54, 1),        # Arequipa -> válido
    ]
    res = mod.priorizar_reportes_cola(reportes)
    assert [r["uuid"] for r in res["cola_atencion"]] == ["u-aqp"]
    assert res["descartados"] == [{"uuid": "u-lima", "motivo": "coordenadas_fuera_de_arequipa"}]


def test_04_lista_vacia_y_ventana_negativa():
    assert mod.priorizar_reportes_cola([]) == {"cola_atencion": [], "descartados": []}
    with pytest.raises(ValueError, match="ventana_dedup_minutos"):
        mod.priorizar_reportes_cola([], ventana_dedup_minutos=-1)
