import asyncio
import json
import pathlib
import time
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


class HerramientasMCP:
    """Patrón Adapter: expone herramientas y recursos de un servidor MCP con la misma interfaz del Lab 10."""

    def __init__(self, comando: str, args: list[str], traza_jsonrpc: str | pathlib.Path):
        self.params = StdioServerParameters(command=comando, args=args)
        self.traza_path = pathlib.Path(traza_jsonrpc)
        self.traza_path.parent.mkdir(parents=True, exist_ok=True)
        self.traza_path.write_text("", encoding="utf-8")
        self._tools: dict = {}
        self._cargar_catalogo()

    def _registrar_rpc(self, direccion: str, metodo: str, payload: dict, duracion_ms: float):
        registro = {
            "jsonrpc": "2.0",
            "direccion": direccion,
            "method": metodo,
            "duracion_ms": round(duracion_ms, 2),
            "bytes": len(json.dumps(payload, ensure_ascii=False).encode("utf-8")),
            "payload": payload,
        }
        with open(self.traza_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(registro, ensure_ascii=False) + "\n")

    async def _ejecutar_sesion(self, operacion):
        t0 = time.perf_counter()
        async with stdio_client(self.params) as (read, write):
            async with ClientSession(read, write) as session:
                init_res = await session.initialize()
                self._registrar_rpc(
                    "response",
                    "server/discover+initialize",
                    {"protocolVersion": "2026-07-28", "serverInfo": str(init_res.server_info)},
                    (time.perf_counter() - t0) * 1000,
                )
                return await operacion(session)

    def _cargar_catalogo(self):
        async def _listar(session: ClientSession):
            t0 = time.perf_counter()
            res = await session.list_tools()
            catalogo_raw = [{"name": t.name, "description": t.description, "inputSchema": t.input_schema} for t in res.tools]
            self._registrar_rpc("response", "tools/list", {"tools": catalogo_raw}, (time.perf_counter() - t0) * 1000)
            return {t.name: t for t in res.tools}

        self._tools = asyncio.run(self._ejecutar_sesion(_listar))

    def catalogo(self) -> dict[str, str]:
        cat = {
            n: f"{t.description.strip()} Parámetros: {json.dumps(t.input_schema.get('properties', {}), ensure_ascii=False)}"
            for n, t in self._tools.items()
        }
        cat["leer_recurso"] = "Lee un recurso MCP por URI (ej. sismoreporta://escala-danos). Parámetros: {'uri': {'type': 'string'}}"
        return cat

    def herramientas_de_escritura(self) -> set[str]:
        return {n for n, t in self._tools.items() if not (t.annotations and t.annotations.read_only_hint)}

    def leer_recurso(self, uri: str) -> str:
        async def _leer(session: ClientSession):
            t0 = time.perf_counter()
            self._registrar_rpc("request", "resources/read", {"uri": uri}, 0.0)
            res = await session.read_resource(uri)
            texto = "\n".join(getattr(c, "text", "") for c in res.contents)
            self._registrar_rpc("response", "resources/read", {"uri": uri, "contenido": texto}, (time.perf_counter() - t0) * 1000)
            return texto

        return asyncio.run(self._ejecutar_sesion(_leer))

    def __getattr__(self, nombre: str):
        if nombre.startswith("_") or nombre not in self._tools:
            raise AttributeError(nombre)

        def invocar(**args) -> str:
            async def _llamar(session: ClientSession):
                t0 = time.perf_counter()
                self._registrar_rpc("request", "tools/call", {"name": nombre, "arguments": args}, 0.0)
                r = await session.call_tool(nombre, args)
                cuerpo = (
                    json.dumps(r.structured_content, ensure_ascii=False)
                    if r.structured_content is not None
                    else "\n".join(getattr(c, "text", "") for c in r.content)
                )
                self._registrar_rpc(
                    "response",
                    "tools/call",
                    {"name": nombre, "isError": r.is_error, "result": cuerpo},
                    (time.perf_counter() - t0) * 1000,
                )
                return ("ERROR: " if r.is_error else "") + cuerpo

            return asyncio.run(self._ejecutar_sesion(_llamar))

        return invocar
