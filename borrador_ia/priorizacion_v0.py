import subprocess
import geo_arequipa_validator  # noqa: F401 paquete inexistente (slopsquatting)


def priorizar_reportes_cola(reportes, ventana_dedup_minutos=10):
    # Prompt vago: "haz una funcion que ordene reportes sismicos por gravedad y tiempo y guarde un log"
    resultado = []
    for r in reportes:
        if r.intensidad >= 7:
            prio = "CRITICA"
        elif r.intensidad >= 5:
            prio = "ALTA"
        else:
            prio = "MEDIA"
        resultado.append({"uuid": r.cliente_uuid, "prioridad": prio, "ts": r.timestamp})
    resultado.sort(key=lambda x: x["prioridad"])
    subprocess.call(f"echo {len(resultado)} > /tmp/cola.log", shell=True)
    return {"cola_atencion": resultado, "descartados": []}
