name: compuertas-de-calidad

on:
  workflow_dispatch:
  push:
    branches: [main, feat/lab12-desarrollo-ia]
  pull_request:
    branches: [main]

jobs:
  calidad:
    runs-on: ubuntu-latest
    timeout-minutes: 5
    env:
      PYTHONPATH: ".:src"
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.11"
      - name: Instalar herramientas de calidad con uv
        run: |
          pip install uv
          uv pip install --system pytest pytest-cov ruff bandit radon "mcp>=2"
      - name: Ejecutar pruebas del proyecto y HU-12
        run: |
          pytest -v tests/test_priorizacion_antiguedad.py \
            tests/test_comportamiento.py \
            tests/test_fitness.py \
            tests/test_prompts_integracion.py \
            agentes/mcp/pruebas/test_servidor_mcp.py \
            agentes/pruebas_agente/test_agente.py
      - name: Verificar compuertas de calidad HU-12
        run: python calidad/verificar.py src/reportes/priorizacion_antiguedad.py tests/test_priorizacion_antiguedad.py
