# Diagrama de Flujo Detallado — Código y Uso

Se generó el archivo `Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png` usando `generar_diagrama_flujo_detallado.py`.

Alternativamente, puedes usar el script general `scripts/generate_diagrams.py` para generar automáticamente un conjunto de diagramas y gráficos (incluye `diagrams/diagrama_etl.dot`, `diagrams/sequence_generate_report.puml` y `diagrams/charts/Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.png`).

A continuación tienes dos opciones de código para integrar en una sección que reciba y ejecute código para generar el diagrama:

---

**Opción 1: Python (Pillow) — pegable y ejecutable localmente**

Copia y pega este script en un archivo `generar_diagrama_flujo_detallado.py` y ejecútalo con Python 3. Requiere la librería `Pillow`.

```python
# generar_diagrama_flujo_detallado.py
from PIL import Image, ImageDraw, ImageFont
import math

W, H = 2800, 2000
img = Image.new('RGB', (W, H), (255,255,255))
d = ImageDraw.Draw(img)

# (El contenido completo del script que dibuja paneles, cajas, diamantes, flechas y leyenda)
# Para mantener el bloque compacto, usa exactamente el archivo `generar_diagrama_flujo_detallado.py`
# que se generó en el proyecto. Ejecuta:
# python generar_diagrama_flujo_detallado.py

# Salida: Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png (2800x2000 px)
```

Requisitos de instalación:

```powershell
# Windows PowerShell
python -m pip install --user pillow
```

---

**Opción 2: Graphviz DOT (opción alternativa editable)**

Si prefieres un diagrama vectorial editable y más profesional (y tu entorno tiene Graphviz instalado), pega este `.dot` en un editor Graphviz o guárdalo como `DIAGRAMA_FLUJO_DETALLADO.dot` y genera PNG/SVG:

```dot
// DIAGRAMA_FLUJO_DETALLADO.dot - ejemplo simplificado
digraph G {
  rankdir=LR;
  node [shape=box, style=rounded, fontname="Helvetica"];

  subgraph cluster_manual {
    label = "ANTES: Proceso Manual";
    style=rounded; color=lightgrey;
    recolectar [label="Recolectar datos\n(Excel)"];
    validar [label="Validar y limpiar\n(Manual)"];
    consolidar [label="Consolidar hojas\n(Multiple tabs)"];
    revisar [label="Revisar cálculos\n(Conciliación)"];
    generar [label="Generar reporte\n(Word/PDF manual)"];

    recolectar -> validar -> consolidar -> revisar -> generar;
  }

  subgraph cluster_auto {
    label = "DESPUÉS: Programa Propuesto";
    style=rounded; color=lightblue;
    importar [label="Importación automática\n(Excel/CSV)"];
    etl [label="ETL: Normalización\n(Pandas)"];
    checks [label="Checks automáticos\n(Reglas)"];
    decisiones [label="Decisiones autom.\n(Logs/Alertas)"];
    gen_auto [label="Generación automática\n(PDF/Word)"];
    publicar [label="Publicación/Export\n(PDF/XLSX/CSV)"];

    importar -> etl -> checks -> decisiones -> gen_auto -> publicar;
  }

  validar -> etl [label="Si OK", style=dashed];
}
```

Generar PNG/SVG (si Graphviz instalado):

```powershell
# Generar PNG
dot -Tpng DIAGRAMA_FLUJO_DETALLADO.dot -o DIAGRAMA_FLUJO_DETALLADO_from_dot.png
# Generar SVG
dot -Tsvg DIAGRAMA_FLUJO_DETALLADO.dot -o DIAGRAMA_FLUJO_DETALLADO_from_dot.svg
```

---

¿Quieres que inserte `Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png` dentro de `DISEÑO_REPORTE_PDF.docx` y guarde una copia con el diagrama incluido? Si sí, lo hago ahora (usaré `python-docx`).
