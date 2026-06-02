"""
Genera diagramas y gráficos para el proyecto de Reportes Presupuestales.
 Genera: `diagrams/Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.png` a partir de `Data_Unificada.csv`

Requisitos: pandas, matplotlib

Ejecución:
     python scripts/generate_diagrams.py
"""

import os
import subprocess
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DIAGRAMS = ROOT / 'diagrams'
CHARTS = ROOT / 'diagrams' / 'charts'
CSV_FILE = ROOT / 'Data_Unificada.csv'

DIAGRAMS.mkdir(parents=True, exist_ok=True)
CHARTS.mkdir(parents=True, exist_ok=True)


def _safe_read_csv(path: Path, nrows: int = 20000) -> pd.DataFrame:
    # try reading sample if file is huge
    try:
        df = pd.read_csv(path, low_memory=False, nrows=nrows)
    except Exception:
        df = pd.read_csv(path, low_memory=False)
    return df


def gen_cert_vs_ejecucion_chart():
    print('Generando gráfico: cert_vs_ejecucion...')
    if not CSV_FILE.exists():
        print('ERROR: Data_Unificada.csv no encontrado en la raíz del proyecto. Abortando gráfico.')
        return
    df = _safe_read_csv(CSV_FILE)

    # Column selection; usar nombres de columnas reales si existen
    monto_col = next((c for c in df.columns if 'monto_certificado' in c), None)
    compromiso_col = next((c for c in df.columns if 'compromiso' in c), None)
    devengado_col = next((c for c in df.columns if 'devengado' in c), None)
    girado_col = next((c for c in df.columns if 'girado' in c), None)

    if monto_col is None and compromiso_col is None:
        print('No se encontraron columnas monetarias reconocidas (monto_certificado/compromiso). Abortando gráfico.')
        return

    cols = [c for c in (monto_col, compromiso_col, devengado_col, girado_col) if c]
    # Reemplazar NaN por 0
    data = df[['fuente_financ'] + cols].copy()
    # Normalizar fuente_financ como str y rellenar vacíos
    data['fuente_financ'] = data['fuente_financ'].astype(str).fillna('SIN FUENTE')
    grouped = data.groupby('fuente_financ')[cols].sum().fillna(0)

    if grouped.empty:
        print('Agrupación vacía (sin datos). No se generó gráfico.')
        return

    ax = grouped.plot(kind='bar', stacked=True, figsize=(12, 6), colormap='tab20')
    ax.set_title('Comparación: Certificado vs Ejecución por Fuente')
    ax.set_ylabel('S/ (Soles)')
    ax.legend(loc='upper right')
    plt.tight_layout()

    out = CHARTS / 'Figura 06 - Comparacion Certificado vs Ejecucion por Fuente.png'
    plt.savefig(out, dpi=200)
    plt.close()
    print(f'Gráfico generado: {out}')


def gen_dot_and_puml_files():
    print('Escribiendo PlantUML y DOT (plantillas) en diagrams/')
    puml_text = """@startuml
    title Generar reporte: Secuencia
    actor Usuario
    participant GUI
    participant ETL
    participant DF as "DataFrame Unificado"
    participant PDF as "generar_pdf()"

    Usuario -> GUI : click "Generar"
    GUI -> ETL : read_inputs(mpp,adm)
    ETL -> ETL: coalesce_duplicate_columns()
    ETL -> ETL: apply_filters()
    ETL -> DF : construir_df_unificado()
    GUI -> PDF : generar_pdf(DF, filtros)
    PDF -> filesystem : write output (PDF)
    GUI -> Usuario : mostrar mensaje "OK"
    @enduml
    """
    dot_text = """digraph ETL {
      rankdir=LR;
      node [shape=box, style=rounded, fontname="Helvetica"];
      MPP18 [label="MPP18.xlsx\n(Entradas)"];
      ADM16 [label="ADM16.xlsx\n(Entradas)"];
      GUI [label="GUI - PySide6"];
      ETL [label="ETL (Pandas)\nread -> clean -> map -> merge"];
      DF [label="DataFrame Unificado"];
      PDF [label="generar_pdf() / XLSX Export"];

      MPP18 -> ETL;
      ADM16 -> ETL;
      GUI -> ETL [label="trigger", style=dashed];
      ETL -> DF;
      DF -> PDF;
      PDF -> filesystem [label="PDF/XLSX"];
    }
    """

    (DIAGRAMS / 'sequence_generate_report.puml').write_text(puml_text)
    (DIAGRAMS / 'diagrama_etl.dot').write_text(dot_text)
    # Write additional function-level diagrams
    fn_etl = (DIAGRAMS / 'functions_etl.puml')
    fn_pdf = (DIAGRAMS / 'functions_pdf.puml')
    fn_gui = (DIAGRAMS / 'functions_gui.puml')
    fn_helpers = (DIAGRAMS / 'functions_helpers.puml')
    fn_dot = (DIAGRAMS / 'function_calls.dot')

    fn_etl.write_text('''@startuml\ntitle ETL - Funciones detalladas\npackage "Módulo ETL" {\n  [read_inputs(mpp_path, adm_path)] as read_inputs\n  [coalesce_duplicate_columns(df)] as coalesce_dup\n  [apply_filters(mpp, adm, filtros)] as apply_filters\n  [construir_df_unificado(mpp, adm)] as construir_unificado\n  [normalize_str(value)] as normalize_str\n  [to_numeric_safe(obj)] as to_numeric\n}\nread_inputs -down-> coalesce_dup\nread_inputs -down-> normalize_str\napply_filters -down-> normalize_str\nconstruir_unificado -down-> apply_filters\nconstruir_unificado -down-> to_numeric\n@enduml''')
    fn_pdf.write_text('''@startuml\ntitle Módulo de Salida - PDF (Funciones)\npackage "Módulo PDF" {\n  [generar_pdf(mpp18, adm16, filtros, output_path)] as gen_pdf\n  [format_money(v)] as fmt_money\n  [table_styles/styles] as styles\n  [calculo_saldos(df)] as calc_saldos\n  [agrupar_por_fuente(df, fuente_col)] as agrupar_fuente\n}\ngen_pdf -down-> fmt_money\ngen_pdf -down-> calc_saldos\ngen_pdf -down-> agrupar_fuente\n@enduml''')
    fn_gui.write_text('''@startuml\ntitle GUI - Funciones (PySide6)\npackage "Interfaz (GUI)" {\n  [seleccionar_archivos()] as sel_files\n  [actualizar_preview(df)] as preview\n  [aplicar_filtros(y, certificados)] as apply_filters_gui\n  [on_generate_click()] as on_generate\n  [on_export_excel()] as on_export\n}\nsel_files -down-> preview\non_generate -down-> apply_filters_gui\non_generate -down-> sel_files\non_generate -down-> on_export\n@enduml''')
    fn_helpers.write_text('''@startuml\ntitle Utilitarios / Helpers (Funciones)\npackage "Utilities" {\n  [normalize_str(x)] as normalize\n  [sort_key_numeric(value)] as sort_key\n  [to_numeric_safe(obj)] as to_numeric_safe\n  [coalesce_duplicate_columns(df)] as coalesce\n}\nsort_key -down-> normalize\ncoalesce -down-> to_numeric_safe\n@enduml''')
    fn_dot.write_text('''digraph FunctionCalls {\n  rankdir=LR;\n  node [shape=box, style=rounded, fontname=\"Helvetica\"];\n\n  GUI [label=\"GUI.on_generate()\\nGUI.on_export()\\nGUI.preview\"];\n  ETL [label=\"ETL.read_inputs()\\nETL.coalesce_duplicate_columns()\\nETL.apply_filters()\\nETL.construir_df_unificado()\"];\n  HELP [label=\"normalize_str()\\nsort_key_numeric()\\nto_numeric_safe()\\ncoalesce_duplicate_columns()\\nformat_money()\"];\n  PDF [label=\"generar_pdf()\\ncalculo_saldos()\\nagrupar_por_fuente()\\nformat_money()\"];\n\n  GUI -> ETL;\n  ETL -> HELP;\n  ETL -> PDF [label=\"provides DataFrame unificado\"];\n  PDF -> HELP;\n}\n''')
    print('Archivos escritos: sequence_generate_report.puml, diagrama_etl.dot')

    # Try to run Graphviz/dot to produce PNG automatically
    try:
        dot_path = subprocess.run(['dot', '-V'], capture_output=True, text=True)
        # If dot is present, call it
        print('dot (Graphviz) disponible: intentando generar PNG...')
            out_diagrama_etl = DIAGRAMS / 'Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png'
            subprocess.run(['dot', '-Tpng', str(DIAGRAMS / 'diagrama_etl.dot'), '-o', str(out_diagrama_etl)], check=True)
            print('diagrama_etl ->', out_diagrama_etl)
        # Rename default dot output to report-friendly name
        src = DIAGRAMS / 'diagrama_etl.png'
        dst = DIAGRAMS / 'Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png'
        if src.exists() and not dst.exists():
            src.rename(dst)
            print('Renombrado diagrama_etl.png ->', dst)
    except Exception:
        print('dot (Graphviz) no está disponible o falló; omitiendo generación automática de PNG para dot.')

    # Try to run plantuml
    try:
        plantuml_path = subprocess.run(['plantuml', '-version'], capture_output=True, text=True)
        print('plantuml disponible: intentando generar PNG...')
        subprocess.run(['plantuml', '-tpng', str(DIAGRAMS / 'sequence_generate_report.puml')], check=True, cwd=str(DIAGRAMS))
        print('sequence_generate_report.png generado usando plantuml')
        # Rename plantuml output file to report-friendly name
        src = DIAGRAMS / 'sequence_generate_report.png'
        dst = DIAGRAMS / 'Figura 13 - Secuencia - Generacion de reporte.png'
        if src.exists() and not dst.exists():
            src.rename(dst)
            print('Renombrado sequence_generate_report.png ->', dst)
    except Exception:
        print('plantuml no está disponible o falló; omitiendo generación automática de PNG para puml.')


def _convert_all_pumls_and_dots(export_svg: bool = False):
    """Attempt to convert all .puml/.dot files in diagrams/ to PNG (and optionally SVG)
    using available tools (dot, plantuml)."""
    print('\nIntentando convertir todos los .puml y .dot a imágenes (PNG/SVG si solicitado)...')
    dot_found = False
    plantuml_found = False
    java_found = False

    # Check tools availability
    try:
        subprocess.run(['dot', '-V'], capture_output=True, text=True, check=True)
        dot_found = True
    except Exception:
        dot_found = False
    try:
        subprocess.run(['plantuml', '-version'], capture_output=True, text=True, check=True)
        plantuml_found = True
    except Exception:
        plantuml_found = False
    try:
        subprocess.run(['java', '-version'], capture_output=True, text=True, check=True)
        java_found = True
    except Exception:
        java_found = False

    diagrams_dir = DIAGRAMS
    puml_files = list(diagrams_dir.glob('*.puml'))
    dot_files = list(diagrams_dir.glob('*.dot'))

    # Convert dot files using dot if available
    for f in dot_files:
        out_png = f.with_suffix('.png')
        out_svg = f.with_suffix('.svg')
        if dot_found:
            try:
                subprocess.run(['dot', '-Tpng', str(f), '-o', str(out_png)], check=True)
                print(f'Convertido DOT a PNG: {out_png}')
                if export_svg:
                    subprocess.run(['dot', '-Tsvg', str(f), '-o', str(out_svg)], check=True)
                    print(f'Convertido DOT a SVG: {out_svg}')
                # rename output to report-friendly file name if mapping exists
                if f.name == 'diagrama_etl.dot':
                    dst = DIAGRAMS / 'Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png'
                    if out_png.exists() and not dst.exists():
                        out_png.rename(dst)
                        print('Renombrado', out_png, '->', dst)
                    if export_svg:
                        dst_svg = DIAGRAMS / 'Figura 07 - Diagrama ETL - Unificacion y Normalizacion.svg'
                        if out_svg.exists() and not dst_svg.exists():
                            out_svg.rename(dst_svg)
                            print('Renombrado', out_svg, '->', dst_svg)
            except Exception as e:
                print('Error al convertir dot:', f, e)
        else:
            print('dot no disponible: omitiendo conversión para', f)

    # Convert puml files using plantuml if available, otherwise try java -jar plantuml.jar
    for f in puml_files:
        out_png = f.with_suffix('.png')
        out_svg = f.with_suffix('.svg')
        converted = False
        if plantuml_found:
            try:
                cmd = ['plantuml', '-tpng', str(f)]
                subprocess.run(cmd, check=True)
                print(f'Convertido PUML a PNG: {out_png}')
                converted = True
                if export_svg:
                    cmd = ['plantuml', '-tsvg', str(f)]
                    subprocess.run(cmd, check=True)
                    print(f'Convertido PUML a SVG: {out_svg}')
            # Attempt to rename common outputs created by PlantUML to friendly names
            # e.g., functions_etl.puml -> Figura 08 - Funciones - ETL.png
            base = f.stem
            rename_map = {
                'functions_etl': DIAGRAMS / 'Figura 08 - Funciones - ETL.png',
                'functions_pdf': DIAGRAMS / 'Figura 09 - Funciones - Generacion de PDF.png',
                'functions_gui': DIAGRAMS / 'Figura 10 - Funciones - GUI (PySide6).png',
                'functions_helpers': DIAGRAMS / 'Figura 11 - Funciones - Utilitarios y Normalizacion.png',
                'function_calls': DIAGRAMS / 'Figura 12 - Grafo de llamadas entre modulos.png',
                'sequence_generate_report': DIAGRAMS / 'Figura 13 - Secuencia - Generacion de reporte.png',
                'diagrama_etl': DIAGRAMS / 'Figura 07 - Diagrama ETL - Unificacion y Normalizacion.png'
            }
            if base in rename_map:
                dstp = rename_map[base]
                if out_png.exists() and not dstp.exists():
                    out_png.rename(dstp)
                    print('Renombrado', out_png, '->', dstp)
                if export_svg:
                    dstsvg = dstp.with_suffix('.svg')
                    if out_svg.exists() and not dstsvg.exists():
                        out_svg.rename(dstsvg)
                        print('Renombrado', out_svg, '->', dstsvg)
            except Exception as e:
                print('Error al convertir puml con plantuml CLI:', f, e)
        if not converted and java_found:
            # Try to find local plantuml.jar in tools/ or the root
            jars = [ROOT / 'tools' / 'plantuml.jar', ROOT / 'plantuml.jar']
            jar = next((j for j in jars if j.exists()), None)
            if jar:
                try:
                    cmd = ['java', '-jar', str(jar), '-tpng', str(f)]
                    subprocess.run(cmd, check=True)
                    print(f'Convertido PUML a PNG usando plantuml.jar: {out_png}')
                    converted = True
                    if export_svg:
                        cmd = ['java', '-jar', str(jar), '-tsvg', str(f)]
                        subprocess.run(cmd, check=True)
                        print(f'Convertido PUML a SVG usando plantuml.jar: {out_svg}')
                except Exception as e:
                    print('Error al convertir puml con plantuml.jar:', f, e)
        if not converted:
            print('No se pudo convertir PUML (herramientas faltantes):', f)


def main(export_images: bool = False):
    gen_cert_vs_ejecucion_chart()
    gen_dot_and_puml_files()
    if export_images:
        _convert_all_pumls_and_dots(export_svg=True)
    print('\nHecho. Revisa `diagrams/` para ver los archivos de salida.')


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='Generador de diagramas y gráficos')
    parser.add_argument('--export-images', action='store_true', help='Intenta convertir .puml/.dot a PNG/SVG si las herramientas están disponibles')
    args = parser.parse_args()
    main(export_images=args.export_images)


if __name__ == '__main__':
    gen_cert_vs_ejecucion_chart()
    gen_dot_and_puml_files()
    print('\nHecho. Revisa `diagrams/` para ver los archivos de salida.')
