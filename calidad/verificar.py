import ast
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
STDLIB = set(sys.stdlib_module_names) | {"src", "agentes", "tests", "calidad", "borrador_ia"}


def cargar_dependencias_aprobadas() -> set[str]:
    archivo = RAIZ / "calidad" / "dependencias_aprobadas.txt"
    return {
        linea.strip().lower().replace("-", "_")
        for linea in archivo.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.startswith("#")
    }


def verificar_dependencias_y_arquitectura(ruta_modulo: Path) -> tuple[bool, str, bool, str]:
    aprobadas = cargar_dependencias_aprobadas()
    arbol = ast.parse(ruta_modulo.read_text(encoding="utf-8"))
    no_aprobadas: list[str] = []
    violaciones_arq: list[str] = []

    for nodo in ast.walk(arbol):
        modulos = []
        if isinstance(nodo, ast.Import):
            modulos = [alias.name for alias in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            modulos = [nodo.module]

        for mod in modulos:
            raiz_mod = mod.split(".")[0]
            if raiz_mod not in STDLIB and raiz_mod.lower() not in aprobadas:
                no_aprobadas.append(raiz_mod)
            if mod.startswith("agentes.") or mod.startswith("borrador_ia"):
                violaciones_arq.append(mod)

    ok_deps = len(no_aprobadas) == 0
    msg_deps = "importaciones aprobadas" if ok_deps else f"no aprobadas: {', '.join(sorted(set(no_aprobadas)))}"

    ok_arq = len(violaciones_arq) == 0
    msg_arq = "dominio desacoplado (sin importar agentes)" if ok_arq else f"acoplamiento prohibido: {', '.join(violaciones_arq)}"
    return ok_deps, msg_deps, ok_arq, msg_arq


def main() -> int:
    if len(sys.argv) < 3:
        print("Uso: python calidad/verificar.py <ruta_modulo.py> <ruta_test.py>")
        return 1

    modulo = Path(sys.argv[1])
    prueba = Path(sys.argv[2])
    modulo_dotted = modulo.with_suffix("").as_posix().replace("/", ".")

    resultados: list[tuple[str, bool, str]] = []

    # 1 y 7. Dependencias aprobadas + Compuerta nueva de Arquitectura
    ok_deps, msg_deps, ok_arq, msg_arq = verificar_dependencias_y_arquitectura(RAIZ / modulo)
    resultados.append(("Dependencias aprobadas", ok_deps, msg_deps))
    resultados.append(("Arquitectura (desacoplamiento)", ok_arq, msg_arq))

    # 2 y 3. Pruebas y Cobertura (>= 85%)
    res_cov = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", f"--cov={modulo_dotted}", "--cov-report=term-missing", "--cov-fail-under=85", str(prueba)],
        cwd=RAIZ,
        capture_output=True,
        text=True,
    )
    ok_tests = res_cov.returncode == 0
    linea_resumen = next((l for l in res_cov.stdout.splitlines() if "passed" in l or "failed" in l), "ejecutado")
    linea_cov = next((l for l in res_cov.stdout.splitlines() if "TOTAL" in l), "cobertura verificada")
    resultados.append(("Pruebas (pytest)", ok_tests, linea_resumen.strip()))
    resultados.append(("Cobertura (>= 85%)", ok_tests, linea_cov.strip()))

    # 4. Ruff (estilo y reglas S de seguridad)
    res_ruff = subprocess.run([sys.executable, "-m", "ruff", "check", str(modulo)], cwd=RAIZ, capture_output=True, text=True)
    resultados.append(("Ruff (estilo y seguridad)", res_ruff.returncode == 0, "0 hallazgos" if res_ruff.returncode == 0 else res_ruff.stdout.strip().splitlines()[0]))

    # 5. Bandit (seguridad)
    res_bandit = subprocess.run([sys.executable, "-m", "bandit", "-q", str(modulo)], cwd=RAIZ, capture_output=True, text=True)
    resultados.append(("Bandit (seguridad)", res_bandit.returncode == 0, "sin hallazgos" if res_bandit.returncode == 0 else "hallazgos detectados"))

    # 6. Radon (complejidad ciclomática <= B)
    res_radon = subprocess.run([sys.executable, "-m", "radon", "cc", "-s", "-n", "C", str(modulo)], cwd=RAIZ, capture_output=True, text=True)
    ok_radon = len(res_radon.stdout.strip()) == 0
    resultados.append(("Radon (complejidad <= B)", ok_radon, "máximo B" if ok_radon else "complejidad >= C detectada"))

    print(f"=== Compuertas de calidad: {modulo.as_posix()} ===")
    fallos = 0
    for nombre, ok, detalle in resultados:
        estado = "PASA" if ok else "FALLA"
        if not ok:
            fallos += 1
        print(f"[{estado}] {nombre}: {detalle}")

    print(f"Resultado: {len(resultados) - fallos}/{len(resultados)} compuertas aprobadas")
    return 1 if fallos > 0 else 0


if __name__ == "__main__":
    raise SystemExit(main())
