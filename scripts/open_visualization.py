"""
Helper script that regenerates diagrams and opens `diagrams/index.html` in the default browser.
- Regenerates charts and templates using `scripts/generate_diagrams.py`
- Ensures `index.html` exists and opens it in the default browser

Usage:
    python scripts/open_visualization.py

Optional: pass `--skip-generate` to not run the generator.
"""

import argparse
import subprocess
import sys
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_GEN = ROOT / 'scripts' / 'generate_diagrams.py'
INDEX_HTML = ROOT / 'diagrams' / 'index.html'


def open_index(skip_generate: bool = False):
    if not INDEX_HTML.exists():
        print('ERROR: index.html no encontrado en diagrams/. Por favor, asegúrese de que el archivo exista.')
        return

    if not skip_generate and SCRIPT_GEN.exists():
        print('Ejecutando el script de generación...')
        try:
            subprocess.check_call([sys.executable, str(SCRIPT_GEN)])
            print('Generación completada.')
        except subprocess.CalledProcessError as e:
            print('⚠️ La generación de diagramas falló:', e)

    # Abrir index.html en el navegador por defecto
    url = INDEX_HTML.as_uri()
    print('Abriendo navegador en', url)
    webbrowser.open(url)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--skip-generate', action='store_true', help='Skip running generator script')
    parser.add_argument('--export-images', action='store_true', help='Try to convert .puml/.dot to PNG/SVG if possible')
    args = parser.parse_args()
    if args.export_images and not args.skip_generate:
        # Pass along to generator
        try:
            subprocess.check_call([sys.executable, str(SCRIPT_GEN), '--export-images'])
        except Exception as e:
            print('⚠️ Error ejecutando el generador con exportación:', e)
    open_index(skip_generate=args.skip_generate)
