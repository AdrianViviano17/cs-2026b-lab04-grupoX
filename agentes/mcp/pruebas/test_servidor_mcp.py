import asyncio
import pytest
from mcp.shared.exceptions import McpError
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

from agentes.mcp.servidor_mcp import sismoreporta_mcp as srv

PARAMS_SRV = StdioServerParameters(
    command="python",
    args=["agentes/mcp/servidor_mcp/sismoreporta_mcp.py"],
)


def correr(coro_fn):
    async def _run():
        async with stdio_client(PARAMS_SRV) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                return await coro_fn(session)

    return asyncio.run(_run())


def test_01_catalogo_estable_y_documentado():
    res = correr(lambda s: s.list_tools())
    nombres = [t.name for t in res.tools]
    assert nombres == [
        "reportes_por_zona",
        "prioridades",
        "ejecutar_pruebas",
        "crear_reporte_prueba",
    ]
    for t in res.tools:
        assert t.description and len(t.description.strip()) > 30, f"{t.name} sin descripción clara"
        assert t.inputSchema["type"] == "object"


def test_02_minimo_privilegio_una_sola_escritura():
    res = correr(lambda s: s.list_tools())
    escritura = [t.name for t in res.tools if not (t.annotations and t.annotations.readOnlyHint)]
    assert escritura == ["crear_reporte_prueba"]


def test_03_reportes_por_zona_filtra_correctamente():
    res = correr(lambda s: s.call_tool("reportes_por_zona", {"distrito": "Cayma"}))
    assert not res.isError
    texto = "\n".join(getattr(c, "text", "") for c in res.content)
    assert "Cayma" in texto
    assert "Yanahuara" not in texto


def test_04_reportes_por_zona_rechaza_entrada_corta():
    res = correr(lambda s: s.call_tool("reportes_por_zona", {"distrito": "A"}))
    assert res.isError
    texto = "\n".join(getattr(c, "text", "") for c in res.content)
    assert "entre 2 y 50 caracteres" in texto


def test_05_prioridades_devuelve_salida_estructurada():
    res = correr(lambda s: s.call_tool("prioridades", {}))
    assert not res.isError
    assert res.structuredContent is not None
    assert res.structuredContent["total_reportes"] >= 5
    assert "CRITICA" in res.structuredContent["por_prioridad"]


def test_06_crear_reporte_prueba_rechaza_intensidad_fuera_de_rango():
    res = correr(
        lambda s: s.call_tool(
            "crear_reporte_prueba",
            {"distrito": "Miraflores", "intensidad": 15, "heridos": 0, "tiene_foto": False},
        )
    )
    assert res.isError
    texto = "\n".join(getattr(c, "text", "") for c in res.content)
    assert "entre 1 y 12" in texto


def test_07_recurso_estatico_escala_danos():
    res = correr(lambda s: s.read_resource("sismoreporta://escala-danos"))
    cuerpo = "\n".join(getattr(c, "text", "") for c in res.contents)
    assert "CRITICA" in cuerpo and "heridos > 0" in cuerpo


def test_08_recurso_plantilla_adr_valido():
    res = correr(lambda s: s.read_resource("sismoreporta://adr/010"))
    cuerpo = "\n".join(getattr(c, "text", "") for c in res.contents)
    assert "ADR-010" in cuerpo


def test_09_recurso_plantilla_bloquea_path_traversal():
    with pytest.raises(McpError):
        correr(lambda s: s.read_resource("sismoreporta://adr/../../secretos"))
