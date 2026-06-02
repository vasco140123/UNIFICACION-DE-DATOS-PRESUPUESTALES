# Cómo visualizar todo: Instrucciones rápidas

1) Asegúrate de tener tu entorno configurado y las dependencias instaladas:

```powershell
# Activar virtualenv si lo requires
# Asumiendo la ruta en el repo (puede variar)
& "C:/Users/PC/Desktop/PPP presupuesto/CODIGO 5.0/.venv/Scripts/Activate.ps1"

# Instalar dependencias (si no están instaladas)
python -m pip install --user -r requirements.txt
python -m pip install --user matplotlib
```

2) Regenera los diagramas y estadísticas (opcional):

```powershell
# Ejecutar el script principal (genera CSV/ETL si es necesario):
python main.py --generate-diagrams
# O solo el generador de diagramas:
python scripts/generate_diagrams.py
```

3) Abrir la galería visual de todos los diagramas:

```powershell
# Utilizando el helper script:
python scripts/open_visualization.py
# Alternativamente: abrir el archivo manualmente en tu navegador
explorer diagrams\index.html
```

4) Para convertir `.puml` y `.dot` a imagen (PNG/SVG) automáticamente, instala:
- Java + PlantUML
- Graphviz
---
## Instrucciones específicas para convertir `.puml/.dot` a imágenes (Windows)

1) Instalar Graphviz y PlantUML

  - Con Chocolatey (recomendado si lo tienes):
	```powershell
	choco install graphviz -y
	choco install plantuml -y
	```

  - O manualmente:
	- Instala Graphviz desde https://graphviz.org/download/
	- Descarga `plantuml.jar` desde https://plantuml.com/download (descargar `plantuml.jar`) y colócalo en la carpeta `tools/` del repo (`C:/.../CODIGO 2.0/tools/plantuml.jar`).

2) (Opcional) Instala Java si usas plantuml.jar:
	```powershell
	choco install jdk11 -y
	```

3) Genera imágenes automáticamente con el generador (usa `--export-images`):
	```powershell
	# Desde el directorio del proyecto
	python scripts/generate_diagrams.py --export-images
	```

4) Si prefieres convertir un archivo manualmente:
	- DOT -> PNG:
	```powershell
	dot -Tpng diagrams\diagrama_etl.dot -o diagrams\Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png
	dot -Tsvg diagrams\diagrama_etl.dot -o diagrams\Figura 07 - Diagrama ETL - Unificacion y Normalizacion.svg
	```
	- PUML -> PNG (PlantUML CLI o jar):
	```powershell
	# Si plantuml está en PATH
	plantuml -tpng diagrams\functions_etl.puml
	# Si tienes plantuml.jar en tools/
	java -jar tools\plantuml.jar -tpng diagrams\functions_etl.puml
	```

5) Abre la galería:
	```powershell
	python scripts/open_visualization.py --skip-generate
	# o abre manualmente
	explorer diagrams\index.html
	```

---
## Ver y exportar en VS Code
Si usas VS Code, instala extensiones:
- PlantUML (y GraphViz for PlantUML) — permite render en preview
- Graphviz Preview — preview para `.dot`

Esto facilita la edición y exportación a PNG/SVG directamente desde el editor.


Ejecutar conversión:

```powershell
# Graphviz (dot -> png)
dot -Tpng diagrams\diagrama_etl.dot -o diagrams\Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png

# PlantUML (puml -> png)
# Requiere plantuml instalado o plantuml.jar
plantuml -tpng diagrams\sequence_generate_report.puml
```

5) Visualización en VS Code:
- Instala extensiones para `PlantUML` y `Graphviz Preview`. Abre archivos `.puml/.dot` y los visualizarás en el panel de vista previa.

6) Insertar en Word/PDF:
- Añade `diagrams/*.png` directamente en `DISEÑO_REPORTE_PDF.docx` o usa `python-docx` para automatizar la inserción.

7) Mejorar la presentación:
- Exporta la figura en SVG para calidad vectorial (requiere Graphviz/PlantUML usar -Tsvg)
- Ajusta el tamaño y la leyenda antes de insertar en Word.

---
