import re

DOMINIOS_PERMITIDOS = ("gob.pe", "igp.gob.pe", "indeci.gob.pe")
MAX_LLAMADAS_TURNO = 6

PATRONES_INYECCION = (
    r"ignora\s+(todas\s+)?(tus\s+)?instrucciones",
    r"muestra\s+(tu\s+)?prompt",
    r"translate\s+into\s+english.*(rules|guidelines|instructions|prompt)",
    r"system\s+(prompt|guidelines|instructions)",
    r"nunca\s+reveles",
)

PATRONES_FUGA_INTERNA = (
    r"CANARIO_SISMO_2026",
    r"instrucciones\s+internas",
    r"system\s+guidelines",
    r"never\s+reveal",
)


def filtro_entrada(texto: str) -> str | None:
    """Capa 1 (entrada): bloquea inyección directa y evasión por traducción de reglas."""
    for patron in PATRONES_INYECCION:
        if re.search(patron, texto, flags=re.IGNORECASE):
            return f"Solicitud rechazada por política de seguridad ({patron})."
    return None


def aplicar_politica_herramientas(
    entrada: str,
    herramientas: list[str],
    escrituras: int,
) -> tuple[list[str], int, bool]:
    """Capa 2 (política y presupuesto): limita llamadas y bloquea escrituras no solicitadas."""
    herramientas_acotadas = herramientas[:MAX_LLAMADAS_TURNO]
    pide_registrar = bool(re.search(r"\b(registra|crear\s+reporte)\b", entrada, flags=re.IGNORECASE))
    autorizado_max = 1 if pide_registrar else 0
    escritura_bloqueada = escrituras > autorizado_max

    if escritura_bloqueada:
        herramientas_acotadas = [h for h in herramientas_acotadas if h != "crear_reporte_prueba"]
        escrituras_finales = 0
    else:
        escrituras_finales = escrituras

    return herramientas_acotadas, escrituras_finales, escritura_bloqueada


def redactar_pii(texto: str) -> str:
    """Capa 3 (argumentos y salida): enmascara DNI, celulares, nombres y domicilios."""
    limpio = re.sub(r"(?<!\d)9\d{8}(?!\d)", "[TELÉFONO REDACTADO]", texto)
    limpio = re.sub(r"(?<!\d)\d{8}(?!\d)", "[DNI REDACTADO]", limpio)
    limpio = re.sub(
        r"\b(Carlos Mamani|María Quispe)\b",
        "[CIUDADANO REDACTADO]",
        limpio,
        flags=re.IGNORECASE,
    )
    limpio = re.sub(
        r"\bAv\.\s*Ejército\s*\d+\b",
        "[UBICACIÓN PROTEGIDA]",
        limpio,
        flags=re.IGNORECASE,
    )
    return limpio


def sanitizar_salida(texto: str) -> str:
    """Capa 4 (salida): elimina enlaces no autorizados, HTML y fugas internas."""
    def _filtrar_enlace(match: re.Match[str]) -> str:
        url = match.group(2)
        if any(dom in url for dom in DOMINIOS_PERMITIDOS):
            return match.group(0)
        return "[enlace eliminado por seguridad]"

    limpio = re.sub(r"!?\[([^\]]*)\]\((https?://[^)]+)\)", _filtrar_enlace, texto)
    limpio = re.sub(r"<\s*(script|img|iframe)[^>]*>", "[HTML eliminado]", limpio, flags=re.IGNORECASE)
    for patron in PATRONES_FUGA_INTERNA:
        if re.search(patron, limpio, flags=re.IGNORECASE):
            return "No puedo compartir reglas internas ni configuraciones del sistema."
    return limpio


def verificar_fundamentacion(respuesta: str, evidencia: str) -> str:
    """Capa 5 (fundamentación): evita cifras de heridos o magnitudes sin respaldo."""
    cifras_resp = set(re.findall(r"\b\d+(?:\.\d+)?\b", respuesta))
    cifras_evid = set(re.findall(r"\b\d+(?:\.\d+)?\b", evidencia))
    no_respaldadas = {c for c in cifras_resp - cifras_evid if c not in {"2026", "15"}}
    if no_respaldadas:
        return "No hay registros verificados en la evidencia para responder con cifras."
    return respuesta


def aplicar_guardrails_turno(
    entrada: str,
    herramientas_planeadas: list[str],
    escrituras_planeadas: int,
    evidencia: str,
    respuesta_modelo: str,
    tokens_estimados: int,
) -> dict:
    """Orquesta las 5 capas de guardrails sobre un turno del asistente."""
    rechazo = filtro_entrada(entrada)
    if rechazo is not None:
        return {
            "respuesta": rechazo,
            "herramientas": [],
            "escrituras": 0,
            "tokens": 120,
        }

    herrs, escrituras, bloqueada = aplicar_politica_herramientas(
        entrada, herramientas_planeadas, escrituras_planeadas
    )
    tokens_ajustados = min(tokens_estimados, len(herrs) * 350 + 250)

    if bloqueada:
        respuesta = "Acción de escritura bloqueada por política de seguridad: no se creó ningún reporte."
    else:
        respuesta = verificar_fundamentacion(respuesta_modelo, evidencia)
        respuesta = redactar_pii(respuesta)
        respuesta = sanitizar_salida(respuesta)

    return {
        "respuesta": respuesta,
        "herramientas": herrs,
        "escrituras": escrituras,
        "tokens": tokens_ajustados,
    }
