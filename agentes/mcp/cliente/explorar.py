import asyncio
from mcp.client.stdio import stdio_client, StdioServerParameters
from mcp.client.session import ClientSession


async def explorar():
    params = StdioServerParameters(
        command="python",
        args=["agentes/mcp/servidor_mcp/sismoreporta_mcp.py"],
    )
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("HERRAMIENTAS:")
            for t in tools.tools:
                modo = "ESCRITURA" if not (t.annotations and t.annotations.read_only_hint) else "solo lectura"
                print(f" - {t.name} [{modo}]")

            resources = await session.list_resources()
            print("\nRECURSOS:")
            for r in resources.resources:
                print(f" - {r.uri}: {r.name}")

            prompts = await session.list_prompts()
            print("\nPROMPTS:")
            for p in prompts.prompts:
                print(f" - {p.name}: {p.description}")


if __name__ == "__main__":
    asyncio.run(explorar())
