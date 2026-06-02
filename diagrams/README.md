# Diagrams and Generation Scripts

This folder holds diagram templates and charts that document the architecture and ETL flow of the project.

Files:
- `sequence_generate_report.puml`: PlantUML sequence diagram (Generate Report) template
- `diagrama_etl.dot`: Graphviz DOT file for ETL flow
- `charts/Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.png` (generated): Chart comparing certificado vs ejecución per `fuente_financ`

How to generate diagrams automatically:

1. Install Python requirements (already present or update `requirements.txt`):

```powershell
python -m pip install --user pandas matplotlib
```

2. Run the generator script:

```powershell
python scripts/generate_diagrams.py
```

3. Optional System Tools:
- To render PlantUML to PNG/SVG, install PlantUML and Graphviz and then the script will invoke them if available.
- To create `.png` from `.dot` files, install Graphviz and call `dot -Tpng diagrama_etl.dot -o Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png`.

4. View all diagrams quickly using the provided gallery page (opens in browser):

```powershell
python scripts/open_visualization.py
```

This opens `diagrams/index.html` that lists diagrams and charts in the project for easier review.

Notes:
- If PlantUML or Graphviz are not available, `.puml` and `.dot` files remain in `diagrams/` for manual rendering.
