"""
Script to rename generated images to report-friendly titles and update references in text files.

Usage:
    python scripts/rename_images_for_report.py

This will rename existing PNG/SVG files based on mapping and update a list of text files to replace old names with new titles.
"""
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / 'diagrams'

mapping = {
    # root files
    'architecture.png': 'Figura 01 - Arquitectura - Reportes Presupuestales (MPP18 y ADM16).png',
    'DIAGRAMA_FLUJO_COMPARATIVO.png': 'Figura 02 - Diagrama de flujo comparativo - Antes vs Despues.png',
    'DIAGRAMA_FLUJO_DETALLADO.png': 'Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png',
    'DISEÑO_REPORTE_VISUALIZACION.png': 'Figura 04 - Diseño de reporte - Visualización interactiva.png',
    'RESUMEN_DOCUMENTOS.png': 'Figura 05 - Resumen de documentos y entregables.png',

    # diagrams charts (png & svg)
    'diagrams/charts/cert_vs_ejecucion.png': 'diagrams/Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.png',
    'diagrams/charts/cert_vs_ejecucion.svg': 'diagrams/Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.svg',
    'diagrams/diagrama_etl.png': 'diagrams/Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png',
    'diagrams/diagrama_etl.svg': 'diagrams/Figura 07 - Diagrama ETL - Unificacion y Normalizacion.svg',
    'diagrams/functions_etl.png': 'diagrams/Figura 08 - Funciones - ETL.png',
    'diagrams/functions_etl.svg': 'diagrams/Figura 08 - Funciones - ETL.svg',
    'diagrams/functions_pdf.png': 'diagrams/Figura 09 - Funciones - Generacion de PDF.png',
    'diagrams/functions_pdf.svg': 'diagrams/Figura 09 - Funciones - Generacion de PDF.svg',
    'diagrams/functions_gui.png': 'diagrams/Figura 10 - Funciones - GUI (PySide6).png',
    'diagrams/functions_gui.svg': 'diagrams/Figura 10 - Funciones - GUI (PySide6).svg',
    'diagrams/functions_helpers.png': 'diagrams/Figura 11 - Funciones - Utilitarios y Normalizacion.png',
    'diagrams/functions_helpers.svg': 'diagrams/Figura 11 - Funciones - Utilitarios y Normalizacion.svg',
    'diagrams/function_calls.png': 'diagrams/Figura 12 - Grafo de llamadas entre modulos.png',
    'diagrams/function_calls.svg': 'diagrams/Figura 12 - Grafo de llamadas entre modulos.svg',
    'diagrams/sequence_generate_report.png': 'diagrams/Figura 13 - Secuencia - Generacion de reporte.png',
    'diagrams/sequence_generate_report.svg': 'diagrams/Figura 13 - Secuencia - Generacion de reporte.svg',
}

# Files whose content references to change
files_to_update = [
    ROOT / 'diagrams' / 'index.html',
    ROOT / 'diagrams' / 'README.md',
    ROOT / 'diagrams' / 'index_instructions.md',
    ROOT / 'DIAGRAMA_FLUJO_DETALLADO.md',
    ROOT / 'DIAGRAMA_ARQUITECTURA.md',
    ROOT / 'DIAGRAMA_FLUJO_COMPARATIVO.md',
    ROOT / 'REFERENCIA_RAPIDA.txt',
]

print('Renaming images and updating references...')

# Rename files
for old_rel, new_rel in mapping.items():
    old_path = ROOT / old_rel if not old_rel.startswith('diagrams/') else ROOT / old_rel
    new_path = ROOT / new_rel
    if old_path.exists():
        try:
            new_path.parent.mkdir(parents=True, exist_ok=True)
            old_abs = old_path
            new_abs = new_path
            # avoid overwriting: if new exists, append -v2
            if new_abs.exists():
                print(f'WARNING: Destination exists: {new_abs}, will append suffix')
                # choose suffix
                i = 2
                base = new_abs.stem
                suffix = new_abs.suffix
                while new_abs.exists():
                    new_abs = new_abs.with_name(f'{base}-v{i}{suffix}')
                    i += 1
            old_abs.rename(new_abs)
            print(f'Renamed: {old_path} -> {new_abs}')
        except Exception as e:
            print('ERROR renaming', old_path, e)
    else:
        # Try checking for upper/lowercase variants
        alt = old_path.parent
        print(f'File not found (skipping): {old_path}')

# Update references in textual files
for f in files_to_update:
    if not f.exists():
        print('Skipping content update (not found):', f)
        continue
    try:
        text = f.read_text(encoding='utf-8')
    except Exception:
        text = f.read_text(encoding='latin-1')
    orig_text = text
    for old_rel, new_rel in mapping.items():
        old_name = Path(old_rel).name
        new_name = Path(new_rel).name
        text = text.replace(old_name, new_name)
        # Also replace paths if present like diagrams/charts/cert_vs_ejecucion.png
        text = text.replace(old_rel, new_rel)
    if text != orig_text:
        try:
            f.write_text(text, encoding='utf-8')
            print('Updated references in', f)
        except Exception as e:
            print('ERROR writing file', f, e)

print('Renaming and references update completed.')
