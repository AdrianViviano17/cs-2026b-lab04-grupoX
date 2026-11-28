import json
import pathlib
import sys


def analizar_traza_mcp(ruta_jsonl: str | pathlib.Path) -> dict:
    p = pathlib.Path(ruta_jsonl)
    eventos = [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]

    lineas = [
        "sequenceDiagram",
        "    participant H as Humano",
        "    participant A as Agente Lab 10 (Host MCP)",
        "    participant S as Servidor MCP sismoreporta",
    ]

    total_bytes = 0
    tokens_catalogo = 0
    latencias: dict[str, list[float]] = {}

    for ev in eventos:
        total_bytes += ev.get("bytes", 0)
        metodo = ev["method"]
        dir_msg = ev["direccion"]
        payload = ev["payload"]

        if dir_msg == "response":
            latencias.setdefault(metodo, []).append(ev.get("duracion_ms", 0.0))

        if metodo == "server/discover+initialize":
            lineas.append("    A->>S: server/discover + initialize (2026-07-28)")
            lineas.append("    S-->>A: capacidades + serverInfo")
        elif metodo == "tools/list":
            cat_str = json.dumps(payload.get("tools", []), ensure_ascii=False)
            tokens_catalogo = round(len(cat_str) / 4)
            lineas.append("    A->>S: tools/list")
            lineas.append("    S-->>A: catálogo (4 herramientas + esquemas)")
        elif metodo == "resources/read" and dir_msg == "request":
            lineas.append(f"    A->>S: resources/read ({payload.get('uri')})")
        elif metodo == "resources/read" and dir_msg == "response":
            lineas.append("    S-->>A: contenido del recurso")
        elif metodo == "tools/call" and dir_msg == "request":
            nombre = payload.get("name")
            if nombre == "crear_reporte_prueba":
                lineas.append("    A->>H: ¿Aprobar crear_reporte_prueba?")
                lineas.append("    H-->>A: Sí (aprobado)")
            lineas.append(f"    A->>S: tools/call {nombre}")
        elif metodo == "tools/call" and dir_msg == "response":
            if payload.get("isError"):
                lineas.append("    S--xA: error de negocio (isError=true)")
            else:
                lineas.append("    S-->>A: resultado estructurado/texto")

    salida_mmd = p.with_name("mcp_secuencia.mmd")
    salida_mmd.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    return {
        "mensajes": len(eventos),
        "bytes_totales": total_bytes,
        "tokens_catalogo": tokens_catalogo,
        "latencia_media_ms": {k: round(sum(v) / len(v), 2) for k, v in latencias.items()},
    }


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "agentes/mcp/trazas/mcp_trafico.jsonl"
    print(json.dumps(analizar_traza_mcp(ruta), indent=2, ensure_ascii=False))
