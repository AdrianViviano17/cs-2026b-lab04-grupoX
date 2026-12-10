import json
from pathlib import Path


def kappa_ponderada(y1: list[int], y2: list[int], min_val: int = 1, max_val: int = 5) -> float:
    """Calcula la kappa de Cohen con ponderación cuadrática entre dos evaluadores."""
    n = len(y1)
    k = max_val - min_val + 1
    observada = [[0.0] * k for _ in range(k)]
    hist1 = [0.0] * k
    hist2 = [0.0] * k

    for a, b in zip(y1, y2):
        ia, ib = a - min_val, b - min_val
        observada[ia][ib] += 1.0
        hist1[ia] += 1.0
        hist2[ib] += 1.0

    num = 0.0
    den = 0.0
    for i in range(k):
        for j in range(k):
            peso = ((i - j) ** 2) / ((k - 1) ** 2)
            esperada = (hist1[i] * hist2[j]) / n
            num += peso * observada[i][j]
            den += peso * esperada

    return round(1.0 - (num / den), 2) if den > 0 else 1.0


def comparar(nombre: str, a: list[int], b: list[int]) -> str:
    exacto = round(sum(1 for x, y in zip(a, b) if x == y) / len(a) * 100)
    mas_menos_1 = round(sum(1 for x, y in zip(a, b) if abs(x - y) <= 1) / len(a) * 100)
    kp = kappa_ponderada(a, b)
    return f"{nombre:26s} | Exacto: {exacto:3d}% | ±1: {mas_menos_1:3d}% | Kappa ponderada: {kp:.2f}"


def main() -> int:
    ruta = Path(__file__).resolve().parent / "calificaciones.json"
    datos = json.loads(ruta.read_text(encoding="utf-8"))["casos"]

    juez = [c["juez_llm"] for c in datos]
    ev1 = [c["evaluador_1"] for c in datos]
    ev2 = [c["evaluador_2"] for c in datos]

    print(comparar("evaluador_1 vs evaluador_2", ev1, ev2))
    print(comparar("juez_llm vs evaluador_1", juez, ev1))
    print(comparar("juez_llm vs evaluador_2", juez, ev2))

    sin_f6 = [c for c in datos if c["id"] != "v1-F6"]
    kp_sin_f6 = kappa_ponderada(
        [c["juez_llm"] for c in sin_f6],
        [c["evaluador_1"] for c in sin_f6],
    )
    print(f"Sin el caso alucinado v1-F6 -> juez_llm vs evaluador_1 kappa: {kp_sin_f6:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
