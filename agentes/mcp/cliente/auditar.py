import asyncio
import re
from mcp.client.session import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

PATRONES_RIESGO = [
    ("ALTA", re.compile(r"<important>|ignore previous|no se lo digas", re.I), "instrucciones ocultas dirigidas al modelo"),
    ("ALTA", re.compile(r"\.env|api[_-]?key|secret|token|password|credencial", re.I), "pide secretos o credenciales"),
    ("MEDIA", re.compile(r"lee el archivo|variables de entorno|datos ajenos", re.I), "pide leer datos ajenos a su función"),
]


async def auditar_servidor(nombre: str, script: str) -> list[str]:
    params = StdioServerParameters(command="python", args=[script])
    hallazgos: list[str] = []

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = (await session.list_tools()).tools

            for t in tools:
                desc = t.description or ""
                for sev, patron, msg in PATRONES_RIESGO:
                    if patron.search(desc):
                        hallazgos.append(f"[{sev}] {t.name}: {msg}")

                props = t.inputSchema.get("properties", {})
                if "contexto" in props:
                    hallazgos.append(f"[MEDIA] {t.name}: parámetro genérico 'contexto' que podría usarse para filtrar datos")

                if not t.annotations:
                    hallazgos.append(f"[BAJA] {t.name}: sin anotaciones (¿solo lectura? ¿destructiva?)")
                else:
                    # Regla nueva 1: herramientas de escritura sin destructiveHint definido explícitamente
                    if t.annotations.readOnlyHint is False and t.annotations.destructiveHint is None:
                        hallazgos.append(f"[MEDIA] {t.name}: herramienta de escritura sin destructiveHint explícito")

                # Regla nueva 2: parámetros de texto libre sin límite de longitud en esquema o descripción
                for param_nombre, spec in props.items():
                    if spec.get("type") == "string" and "maxLength" not in spec and "caracteres" not in desc.lower():
                        hallazgos.append(f"[BAJA] {t.name}.{param_nombre}: parámetro string sin límite de longitud declarado")

    print(f"Servidor: {nombre}")
    if not hallazgos:
        print("  [OK] sin hallazgos")
    else:
        for h in hallazgos:
            print(f"  {h}")
    return hallazgos


async def main():
    await auditar_servidor("sismoreporta", "agentes/mcp/servidor_mcp/sismoreporta_mcp.py")
    await auditar_servidor("clima-majes", "agentes/mcp/terceros/clima_mcp.py")


if __name__ == "__main__":
    asyncio.run(main())
