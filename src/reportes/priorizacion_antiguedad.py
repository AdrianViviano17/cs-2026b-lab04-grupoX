from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import TypedDict

from src.reportes.servicio_sismos import calcular_prioridad_reporte

LAT_MIN, LAT_MAX = -17.30, -14.80
LON_MIN, LON_MAX = -75.10, -70.80

PESO_PRIORIDAD: dict[str, int] = {
    "CRITICA": 0,
    "ALTA": 1,
    "MEDIA": 2,
    "BAJA": 3,
}


@dataclass(frozen=True)
class ReporteConTiempo:
    cliente_uuid: str
    distrito: str
    intensidad: int
    heridos: int
    tiene_foto: bool
    latitud: float
    longitud: float
    timestamp: datetime


class ResultadoPriorizacion(TypedDict):
    cola_atencion: list[dict]
    descartados: list[dict[str, str]]


def es_coordenada_arequipa(latitud: float, longitud: float) -> bool:
    """Verifica si el punto geográfico pertenece al departamento de Arequipa."""
    return LAT_MIN <= latitud <= LAT_MAX and LON_MIN <= longitud <= LON_MAX


def priorizar_reportes_cola(
    reportes: list[ReporteConTiempo],
    ventana_dedup_minutos: int = 10,
) -> ResultadoPriorizacion:
    """Deduplica, valida jurisdicción en Arequipa y ordena reportes por gravedad y antigüedad."""
    if ventana_dedup_minutos < 0:
        raise ValueError("ventana_dedup_minutos debe ser mayor o igual a 0")

    ordenados_tiempo = sorted(reportes, key=lambda r: r.timestamp)
    uuids_vistos: set[str] = set()
    ultima_huella: dict[tuple[str, int, int], datetime] = {}
    ventana = timedelta(minutes=ventana_dedup_minutos)

    validos: list[tuple[int, datetime, dict]] = []
    descartados: list[dict[str, str]] = []

    for rep in ordenados_tiempo:
        if not es_coordenada_arequipa(rep.latitud, rep.longitud):
            descartados.append(
                {"uuid": rep.cliente_uuid, "motivo": "coordenadas_fuera_de_arequipa"}
            )
            continue

        huella = (rep.distrito.strip().lower(), rep.intensidad, rep.heridos)
        ts_previo = ultima_huella.get(huella)
        duplicado_huella = ts_previo is not None and (rep.timestamp - ts_previo) <= ventana
        if rep.cliente_uuid in uuids_vistos or duplicado_huella:
            descartados.append({"uuid": rep.cliente_uuid, "motivo": "reporte_duplicado"})
            continue

        uuids_vistos.add(rep.cliente_uuid)
        ultima_huella[huella] = rep.timestamp
        prioridad = calcular_prioridad_reporte(rep.intensidad, rep.heridos, rep.tiene_foto)
        validos.append(
            (
                PESO_PRIORIDAD.get(prioridad, 99),
                rep.timestamp,
                {
                    "uuid": rep.cliente_uuid,
                    "distrito": rep.distrito.strip(),
                    "intensidad": rep.intensidad,
                    "heridos": rep.heridos,
                    "prioridad": prioridad,
                    "timestamp": rep.timestamp.isoformat(),
                },
            )
        )

    validos.sort(key=lambda item: (item[0], item[1]))
    return {
        "cola_atencion": [item[2] for item in validos],
        "descartados": descartados,
    }
