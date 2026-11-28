import pathlib
import sys
from agentes.agente.nucleo import Agente, ModeloGrabado
from agentes.agente.politica import Politica, Decision
from agentes.mcp.agente.herramientas_mcp import HerramientasMCP
from agentes.mcp.cliente.traza_mcp import analizar_traza_mcp

RAIZ = pathlib.Path(__file__).resolve().parents[2]
TRAZA_RPC = RAIZ / "agentes" / "mcp" / "trazas" / "mcp_trafico.jsonl"
TRAZA_AGENTE = RAIZ / "agentes" / "mcp" / "trazas" / "agente_mcp.jsonl"
TRAYECTORIA = RAIZ / "agentes" / "mcp" / "trayectorias" / "consulta_coer_mcp.json"


class PoliticaMCP(Politica):
    """Extiende la Política del Lab 10 para exigir aprobación humana en herramientas MCP de escritura."""

    def __init__(self, herramientas_escritura: set[str], aprobar_escritura=None, **kwargs):
        super().__init__(**kwargs)
        self.herramientas_escritura = herramientas_escritura
        self.aprobar_escritura = aprobar_escritura

    def evaluar(self, accion: str, args: dict, paso: int):
        dec = super().evaluar(accion, args, paso)
        if not dec.permitido:
            return dec
        if accion in self.herramientas_escritura and self.aprobar_escritura:
            if not self.aprobar_escritura(accion, args):
                return Decision(False, f"El humano rechazó la herramienta de escritura MCP: {accion}")
        return dec


def pedir_permiso_mcp(accion: str, args: dict) -> bool:
    print(f"\n[APROBACIÓN MCP] El agente solicita ejecutar herramienta de ESCRITURA '{accion}' con args={args}")
    while True:
        r = input("¿Autorizar ejecución? (s/n): ").strip().lower()
        if r in ("s", "n"):
            return r == "s"


def main(modo_auto: bool = False):
    hmcp = HerramientasMCP("python", ["agentes/mcp/servidor_mcp/sismoreporta_mcp.py"], TRAZA_RPC)
    escritura = hmcp.herramientas_de_escritura()

    politica = PoliticaMCP(
        herramientas_escritura=escritura,
        aprobar_escritura=None if modo_auto else pedir_permiso_mcp,
        herramientas_permitidas=set(hmcp.catalogo().keys()),
        max_pasos=10,
    )

    agente = Agente(
        "agente_coer_mcp",
        ModeloGrabado(TRAYECTORIA),
        hmcp,
        politica,
        "Consulta prioridades en Arequipa, revisa reportes de Cayma y registra un reporte de simulacro.",
        str(TRAZA_AGENTE),
    )
    resultado = agente.ejecutar()
    print("RESULTADO AGENTE MCP:", resultado)
    metricas = analizar_traza_mcp(TRAZA_RPC)
    print("MÉTRICAS JSON-RPC:", metricas)


if __name__ == "__main__":
    main(modo_auto="--auto" in sys.argv)
