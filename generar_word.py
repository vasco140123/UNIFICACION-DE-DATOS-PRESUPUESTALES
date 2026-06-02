from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# ============================================================================
# PORTADA
# ============================================================================
titulo = doc.add_paragraph()
titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = titulo.add_run('FRAGMENTOS DE CÓDIGO CRÍTICO')
run.font.size = Pt(24)
run.font.bold = True
run.font.color.rgb = RGBColor(10, 61, 98)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run('Sistema de Reportes Presupuestales')
run.font.size = Pt(14)
run.font.color.rgb = RGBColor(100, 100, 100)

doc.add_paragraph()
doc.add_paragraph()

info = doc.add_paragraph()
info.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = info.add_run('Versión Resumida para Informe Ejecutivo\nDiciembre 3, 2025')
run.font.size = Pt(11)
run.font.italic = True

doc.add_page_break()

# ============================================================================
# TABLA DE CONTENIDOS
# ============================================================================
doc.add_heading('Tabla de Contenidos', 1)
contenidos = [
    '1. Resumen Ejecutivo',
    '2. Flujo del Sistema',
    '3. Funciones Críticas (6 fragmentos)',
    '4. Tabla Comparativa de Funciones',
    '5. Casos de Uso',
    '6. Diagrama de Proceso'
]
for item in contenidos:
    doc.add_paragraph(item, style='List Bullet')

doc.add_page_break()

# ============================================================================
# RESUMEN EJECUTIVO
# ============================================================================
doc.add_heading('1. Resumen Ejecutivo', 1)

doc.add_heading('Objetivo del Sistema', 2)
doc.add_paragraph(
    'Procesar datos presupuestales desde dos fuentes Excel (MPP18 y ADM16), '
    'unificarlos, aplicar filtros y generar reportes en PDF y Excel con cálculos '
    'de saldo acumulativo.'
)

doc.add_heading('Componentes Principales', 2)
components = [
    ('Normalización de datos', 'Estandariza texto y números'),
    ('Filtrado', 'Selecciona registros por criterios'),
    ('Unificación ETL', 'Combina datos de dos fuentes'),
    ('Cálculo de saldo', 'Computa saldo acumulativo'),
    ('Generación de salida', 'PDF profesional + Excel')
]
for comp, desc in components:
    doc.add_paragraph(f'{comp}: {desc}', style='List Bullet')

doc.add_page_break()

# ============================================================================
# FLUJO DEL SISTEMA (Tabla)
# ============================================================================
doc.add_heading('2. Flujo del Sistema', 1)

doc.add_paragraph('Procesamiento en 5 fases secuenciales:', style='Heading 2')

table = doc.add_table(rows=6, cols=3)
table.style = 'Light Grid Accent 1'

header_cells = table.rows[0].cells
headers = ['Fase', 'Entrada', 'Salida']
for i, header_text in enumerate(headers):
    cell = header_cells[i]
    cell.text = header_text
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.bold = True
            run.font.size = Pt(11)

fases = [
    ['1. Lectura', 'MPP18.xlsx, ADM16.xlsx', 'DataFrames raw'],
    ['2. Normalización', 'Datos inconsistentes', 'Datos limpios (normalize_str)'],
    ['3. Filtrado', 'Todos los registros', 'Registros filtrados (apply_filters)'],
    ['4. Unificación', 'MPP18 + ADM16', 'DataFrame unificado (construir_df_unificado)'],
    ['5. Salida', 'DataFrame unificado', 'PDF + Excel (generar_pdf)']
]

for i, fase in enumerate(fases, 1):
    row_cells = table.rows[i].cells
    for j, text in enumerate(fase):
        row_cells[j].text = text

doc.add_page_break()

# ============================================================================
# FUNCIONES CRÍTICAS
# ============================================================================
doc.add_heading('3. Funciones Críticas - Fragmentos de Código', 1)

# Función 1
doc.add_heading('1. normalize_str() - Normalización de Texto', 2)

codigo1 = '''def normalize_str(x) -> str:
    s = str(x).strip()
    if not s or s.lower() in {"nan", "none", "null"}:
        return ""
    if "." in s:
        try:
            value = float(s)
            if value.is_integer():
                return str(int(value))
        except:
            pass
    return s'''

p = doc.add_paragraph(codigo1)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

doc.add_paragraph('Propósito: Garantiza uniformidad de datos\nEjemplo: "  50.0  " → "50", "NaN" → ""')
doc.add_paragraph()

# Función 2
doc.add_heading('2. to_numeric_safe() - Conversión Numérica Segura', 2)

codigo2 = '''def to_numeric_safe(obj) -> pd.Series:
    if isinstance(obj, pd.DataFrame):
        series = obj.iloc[:, 0]
    else:
        series = obj
    return pd.to_numeric(series, errors="coerce").fillna(0)'''

p = doc.add_paragraph(codigo2)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

doc.add_paragraph('Propósito: Evita errores con datos inconsistentes\nEjemplo: ["100", "abc", None] → [100.0, 0.0, 0.0]')
doc.add_paragraph()

# Función 3
doc.add_heading('3. apply_filters() - Filtrado de Datos', 2)

codigo3 = '''def apply_filters(mpp18, adm16, filtros):
    df_m, df_a = mpp18.copy(), adm16.copy()
    for col in ["ano_eje", "certificado", "expediente"]:
        if col in df_m.columns:
            df_m[col] = df_m[col].apply(normalize_str)
        if col in df_a.columns:
            df_a[col] = df_a[col].apply(normalize_str)
    for filter_name, value in filtros.items():
        if value not in (None, ""):
            value_norm = normalize_str(value)
            if filter_name in df_m.columns:
                df_m = df_m[df_m[filter_name] == value_norm]
            if filter_name in df_a.columns:
                df_a = df_a[df_a[filter_name] == value_norm]
    return df_m, df_a'''

p = doc.add_paragraph(codigo3)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

doc.add_paragraph('Propósito: Filtra ambos datasets manteniendo sincronización')
doc.add_page_break()

# Función 4 - CRÍTICA
doc.add_heading('4. construir_df_unificado() - LÓGICA CRÍTICA', 2)

codigo4 = '''# LÓGICA CRÍTICA: Saldo acumulativo
running_dev = 0.0
for rec in rows:
    dev = as_float(rec.get('devengado'))
    running_dev += dev
    
    # FÓRMULA CLAVE:
    # Saldo = Monto Total - Devengado Acumulado
    saldo = cert_total - running_dev
    
    records.append({
        'certificado': cert if first else '',
        'expediente': rec.get('expediente'),
        'monto_certificado': cert_total if first else '',
        'devengado': dev,
        'saldo': saldo,
    })
    first = False'''

p = doc.add_paragraph(codigo4)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)
    run.font.bold = True
    run.font.color.rgb = RGBColor(192, 0, 0)

doc.add_paragraph(
    'Propósito: Core de la aplicación\n'
    'Lógica: Suma devengados acumulativamente y calcula saldo corriente\n'
    'Resultado: Tabla con evolución del saldo por expediente'
)
doc.add_paragraph()

# Función 5
doc.add_heading('5. generar_pdf() - Generación de Reporte', 2)

codigo5 = '''# Tabla con estilos profesionales
table = Table(table_data, repeatRows=1, colWidths=[...])

styles = [
    ('BACKGROUND', (0,0), (-1,0), '#E8F1FA'),
    ('TEXTCOLOR', (0,0), (-1,0), '#0A3D62'),
    ('GRID', (0,0), (-1,-1), 0.25, grey),
    ('ALIGN', (4,1), (8,-1), 'RIGHT'),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
]

table.setStyle(TableStyle(styles))

doc = SimpleDocTemplate(output_path, pagesize=landscape(A4))
doc.build([header, table, footer])'''

p = doc.add_paragraph(codigo5)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

doc.add_paragraph('Propósito: Genera PDF profesional con tabla formateada\nCaracterísticas: Encabezado repetido, montos alineados a derecha')
doc.add_paragraph()

# Función 6
doc.add_heading('6. coalesce_duplicate_columns() - Limpieza de Datos', 2)

codigo6 = '''def coalesce_duplicate_columns(df):
    dup_names = df.columns[df.columns.duplicated()].unique()
    for name in dup_names:
        same = df.loc[:, df.columns == name]
        base = same.iloc[:, 0]
        for i in range(1, same.shape[1]):
            base = base.combine_first(same.iloc[:, i])
        df = df.drop(columns=same.columns[1:])
        df[name] = base
    return df'''

p = doc.add_paragraph(codigo6)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(9)

doc.add_paragraph('Propósito: Fusiona columnas duplicadas de Excel\nSolución: Toma primer valor no nulo')

doc.add_page_break()

# ============================================================================
# TABLA COMPARATIVA
# ============================================================================
doc.add_heading('4. Tabla Comparativa de Funciones', 1)

table = doc.add_table(rows=7, cols=5)
table.style = 'Light Grid Accent 1'

header_cells = table.rows[0].cells
headers = ['Función', 'Líneas', 'Complejidad', 'Criticidad', 'Descripción']
for i, header_text in enumerate(headers):
    cell = header_cells[i]
    cell.text = header_text
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.bold = True
            run.font.size = Pt(10)

funciones = [
    ['normalize_str()', '15', 'O(1)', 'ALTA', 'Estandariza texto'],
    ['to_numeric_safe()', '8', 'O(n)', 'MEDIA', 'Conversión segura'],
    ['apply_filters()', '20', 'O(n)', 'MEDIA', 'Filtra datasets'],
    ['construir_df_unificado()', '180', 'O(n log n)', 'ALTA', 'CORE ETL'],
    ['generar_pdf()', '120', 'O(n)', 'BAJA', 'Renderiza salida'],
    ['coalesce_duplicate_columns()', '12', 'O(n)', 'BAJA', 'Limpia datos']
]

for i, func in enumerate(funciones, 1):
    row_cells = table.rows[i].cells
    for j, text in enumerate(func):
        row_cells[j].text = text

doc.add_page_break()

# ============================================================================
# CASOS DE USO
# ============================================================================
doc.add_heading('5. Casos de Uso - Ejemplos Prácticos', 1)

# Caso 1
doc.add_heading('Caso 1: Reporte de Certificado Específico', 2)
tabla_caso1 = doc.add_table(rows=3, cols=2)
tabla_caso1.style = 'Light Grid Accent 1'

tabla_caso1.rows[0].cells[0].text = 'Entrada'
tabla_caso1.rows[0].cells[1].text = "Filtro: ano_eje=2025, certificado=100"

tabla_caso1.rows[1].cells[0].text = 'Proceso'
tabla_caso1.rows[1].cells[1].text = '1. Filtra datos de 2025 y cert 100\n2. Calcula saldo acumulativo\n3. Genera PDF y Excel'

tabla_caso1.rows[2].cells[0].text = 'Resultado'
tabla_caso1.rows[2].cells[1].text = 'Reporte de certificado 100 con expedientes y evolución de saldo'

doc.add_paragraph()

# Caso 2
doc.add_heading('Caso 2: Expediente Específico', 2)
tabla_caso2 = doc.add_table(rows=3, cols=2)
tabla_caso2.style = 'Light Grid Accent 1'

tabla_caso2.rows[0].cells[0].text = 'Entrada'
tabla_caso2.rows[0].cells[1].text = "Filtro: expediente=50"

tabla_caso2.rows[1].cells[0].text = 'Proceso'
tabla_caso2.rows[1].cells[1].text = '1. Filtra solo expediente 50\n2. Busca su certificado de origen\n3. Calcula saldo'

tabla_caso2.rows[2].cells[0].text = 'Resultado'
tabla_caso2.rows[2].cells[1].text = 'Reporte detallado del expediente 50'

doc.add_paragraph()

# Caso 3
doc.add_heading('Caso 3: Manejo Automático de Errores', 2)
tabla_caso3 = doc.add_table(rows=3, cols=2)
tabla_caso3.style = 'Light Grid Accent 1'

tabla_caso3.rows[0].cells[0].text = 'Datos Inconsistentes'
tabla_caso3.rows[0].cells[1].text = '"  NaN  ", "50.0", "abc", None'

tabla_caso3.rows[1].cells[0].text = 'Normalización'
tabla_caso3.rows[1].cells[1].text = 'normalize_str() + to_numeric_safe()'

tabla_caso3.rows[2].cells[0].text = 'Resultado'
tabla_caso3.rows[2].cells[1].text = '"", "50", 0.0, 0.0 → Sistema sin errores'

doc.add_page_break()

# ============================================================================
# DIAGRAMA DE PROCESO
# ============================================================================
doc.add_heading('6. Diagrama de Proceso del Sistema', 1)

diagrama = '''
ENTRADA
  |
  +-- MPP18.xlsx (Certificación)
  |
  +-- ADM16.xlsx (Compromiso/Devengado)
  |
  v
FASE 1: LECTURA Y NORMALIZACIÓN
  • read_inputs() -> DataFrames raw
  • normalize_str() -> Elimina NaN, espacios
  • to_numeric_safe() -> Conversión segura
  • coalesce_duplicate_columns() -> Fusiona duplicadas
  |
  v
FASE 2: FILTRADO (OPCIONAL)
  apply_filters(): ano_eje, certificado, expediente
  |
  v
FASE 3: UNIFICACIÓN ETL *** LÓGICA CRÍTICA ***
  construir_df_unificado():
  • Mapea certificados desde MPP18
  • Asigna expedientes desde ADM16
  • CALCULA: SALDO = Total - Devengado_Acumulado
  |
  +---+---+
  |   |   |
  v   v   v
  generar_pdf  on_export_excel  on_export_unif
  ReportLab    ExcelWriter      Unificado
  Landscape    2 hojas          Simple
  |   |   |
  +---+---+
  |
  v
SALIDA FINAL
  • PDF profesional
  • Excel con 2 hojas
  • Archivo unificado
'''

p = doc.add_paragraph(diagrama)
for run in p.runs:
    run.font.name = 'Courier New'
    run.font.size = Pt(8)

doc.add_page_break()

# ============================================================================
# CONCLUSIÓN
# ============================================================================
doc.add_heading('Conclusión', 1)

doc.add_paragraph('El sistema implementa un pipeline ETL robusto que:')

conclusiones = [
    'Normaliza datos inconsistentes de fuentes externas',
    'Aplica filtros manteniendo integridad referencial',
    'Calcula saldo acumulativo con precisión',
    'Genera reportes profesionales en PDF y Excel',
    'Maneja errores automáticamente sin intervención'
]

for conc in conclusiones:
    doc.add_paragraph(conc, style='List Bullet')

doc.add_paragraph(
    '\nLas funciones normalize_str() y construir_df_unificado() son críticas '
    'para el funcionamiento del sistema, siendo responsables de la calidad de datos '
    'y de la lógica de negocio central.'
)

# Guardar
doc.save('CODIGO_RESUMIDO_INFORME.docx')
print('✓ Documento Word creado: CODIGO_RESUMIDO_INFORME.docx')
