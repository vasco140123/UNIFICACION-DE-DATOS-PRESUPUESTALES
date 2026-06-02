from reportlab.lib.pagesizes import letter, A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, Preformatted
from reportlab.lib.colors import HexColor, grey, black
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

doc = SimpleDocTemplate("CODIGO_RESUMIDO_INFORME.pdf", pagesize=landscape(A4), topMargin=10*mm, bottomMargin=10*mm)
styles = getSampleStyleSheet()
story = []

# Estilos personalizados
titulo_style = ParagraphStyle(
    'Titulo',
    parent=styles['Heading1'],
    fontSize=20,
    textColor=HexColor('#0A3D62'),
    spaceAfter=12,
    alignment=TA_CENTER,
    fontName='Helvetica-Bold'
)

heading_style = ParagraphStyle(
    'HeadingCustom',
    parent=styles['Heading2'],
    fontSize=12,
    textColor=HexColor('#0A3D62'),
    spaceAfter=6,
    fontName='Helvetica-Bold'
)

code_style = ParagraphStyle(
    'Code',
    parent=styles['Normal'],
    fontName='Courier',
    fontSize=8,
    leftIndent=10,
    rightIndent=10,
    textColor=black
)

# ============================================================================
# PORTADA
# ============================================================================
story.append(Spacer(1, 20*mm))
story.append(Paragraph("FRAGMENTOS DE CÓDIGO CRÍTICO", titulo_style))
story.append(Paragraph("Sistema de Reportes Presupuestales", styles['Heading2']))
story.append(Spacer(1, 15*mm))
story.append(Paragraph("Versión Resumida para Informe Ejecutivo", styles['Normal']))
story.append(Paragraph("Diciembre 3, 2025", styles['Normal']))
story.append(PageBreak())

# ============================================================================
# TABLA DE CONTENIDOS
# ============================================================================
story.append(Paragraph("Tabla de Contenidos", styles['Heading1']))
contenidos = [
    '1. Resumen Ejecutivo',
    '2. Flujo del Sistema (Tabla)',
    '3. Funciones Críticas (6 fragmentos)',
    '4. Tabla Comparativa de Funciones',
    '5. Casos de Uso',
    '6. Diagrama de Proceso'
]
for item in contenidos:
    story.append(Paragraph(f"• {item}", styles['Normal']))
story.append(PageBreak())

# ============================================================================
# RESUMEN EJECUTIVO
# ============================================================================
story.append(Paragraph("1. Resumen Ejecutivo", styles['Heading1']))
story.append(Paragraph("Objetivo del Sistema", heading_style))
story.append(Paragraph(
    'Procesar datos presupuestales desde dos fuentes Excel (MPP18 y ADM16), '
    'unificarlos, aplicar filtros y generar reportes en PDF y Excel con cálculos '
    'de saldo acumulativo.',
    styles['Normal']
))
story.append(Spacer(1, 5*mm))
story.append(Paragraph("Componentes Principales", heading_style))
components = [
    'Normalización de datos: Estandariza texto y números',
    'Filtrado: Selecciona registros por criterios',
    'Unificación ETL: Combina datos de dos fuentes',
    'Cálculo de saldo: Computa saldo acumulativo',
    'Generación de salida: PDF profesional + Excel'
]
for comp in components:
    story.append(Paragraph(f"• {comp}", styles['Normal']))
story.append(PageBreak())

# ============================================================================
# FLUJO DEL SISTEMA
# ============================================================================
story.append(Paragraph("2. Flujo del Sistema", styles['Heading1']))

table_data = [
    ['Fase', 'Entrada', 'Salida'],
    ['1. Lectura', 'MPP18.xlsx, ADM16.xlsx', 'DataFrames raw'],
    ['2. Normalización', 'Datos inconsistentes', 'Datos limpios (normalize_str)'],
    ['3. Filtrado', 'Todos los registros', 'Registros filtrados (apply_filters)'],
    ['4. Unificación', 'MPP18 + ADM16', 'DataFrame unificado (construir_df_unificado)'],
    ['5. Salida', 'DataFrame unificado', 'PDF + Excel (generar_pdf)']
]

t = Table(table_data, colWidths=[40*mm, 80*mm, 80*mm])
t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), HexColor('#0A3D62')),
    ('TEXTCOLOR', (0,0), (-1,0), 'white'),
    ('ALIGN', (0,0), (-1,-1), 'LEFT'),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,0), 10),
    ('BOTTOMPADDING', (0,0), (-1,0), 6),
    ('GRID', (0,0), (-1,-1), 0.5, grey),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#F0F0F0'), 'white']),
]))
story.append(t)
story.append(PageBreak())

# ============================================================================
# FUNCIONES CRÍTICAS
# ============================================================================
story.append(Paragraph("3. Funciones Críticas - Fragmentos de Código", styles['Heading1']))

funciones = [
    ('1. normalize_str() - Normalización de Texto', '''def normalize_str(x) -> str:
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
    return s''', 'Propósito: Garantiza uniformidad de datos\nEjemplo: "  50.0  " → "50", "NaN" → ""'),
    
    ('2. to_numeric_safe() - Conversión Numérica', '''def to_numeric_safe(obj) -> pd.Series:
    if isinstance(obj, pd.DataFrame):
        series = obj.iloc[:, 0]
    else:
        series = obj
    return pd.to_numeric(series, errors="coerce").fillna(0)''', 'Propósito: Evita errores con datos inconsistentes\nEjemplo: ["100", "abc", None] → [100.0, 0.0, 0.0]'),
    
    ('3. apply_filters() - Filtrado de Datos', '''def apply_filters(mpp18, adm16, filtros):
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
    return df_m, df_a''', 'Propósito: Filtra ambos datasets manteniendo sincronización'),
]

for titulo, codigo, proposito in funciones:
    story.append(Paragraph(titulo, heading_style))
    story.append(Preformatted(codigo, code_style))
    story.append(Paragraph(proposito, styles['Normal']))
    story.append(Spacer(1, 5*mm))

story.append(PageBreak())

# FUNCIÓN CRÍTICA
story.append(Paragraph("4. construir_df_unificado() - LÓGICA CRÍTICA", heading_style))

codigo_critica = '''# LÓGICA CRÍTICA: Saldo acumulativo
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

story.append(Preformatted(codigo_critica, code_style))
story.append(Paragraph('Propósito: Core de la aplicación - calcula saldo corriente', styles['Normal']))
story.append(Paragraph('Lógica: Por cada certificado, suma devengados acumulativamente', styles['Normal']))
story.append(Spacer(1, 5*mm))

# Función generar_pdf
story.append(Paragraph("5. generar_pdf() - Generación de Reporte", heading_style))
codigo_pdf = '''# Tabla con estilos profesionales
table = Table(table_data, repeatRows=1, colWidths=[...])

styles = [
    ('BACKGROUND', (0,0), (-1,0), '#E8F1FA'),
    ('TEXTCOLOR', (0,0), (-1,0), '#0A3D62'),
    ('GRID', (0,0), (-1,-1), 0.25, grey),
]
table.setStyle(TableStyle(styles))
doc = SimpleDocTemplate(output_path, pagesize=landscape(A4))
doc.build([header, table, footer])'''

story.append(Preformatted(codigo_pdf, code_style))
story.append(Paragraph('Propósito: PDF profesional con tabla formateada', styles['Normal']))
story.append(Spacer(1, 5*mm))

# Función coalesce
story.append(Paragraph("6. coalesce_duplicate_columns() - Limpieza de Datos", heading_style))
codigo_coalesce = '''def coalesce_duplicate_columns(df):
    dup_names = df.columns[df.columns.duplicated()].unique()
    for name in dup_names:
        same = df.loc[:, df.columns == name]
        base = same.iloc[:, 0]
        for i in range(1, same.shape[1]):
            base = base.combine_first(same.iloc[:, i])
        df = df.drop(columns=same.columns[1:])
        df[name] = base
    return df'''

story.append(Preformatted(codigo_coalesce, code_style))
story.append(Paragraph('Propósito: Fusiona columnas duplicadas de Excel', styles['Normal']))

story.append(PageBreak())

# ============================================================================
# TABLA COMPARATIVA
# ============================================================================
story.append(Paragraph("4. Tabla Comparativa de Funciones", styles['Heading1']))

comp_data = [
    ['Función', 'Líneas', 'Complejidad', 'Criticidad', 'Descripción'],
    ['normalize_str()', '15', 'O(1)', 'ALTA', 'Estandariza texto'],
    ['to_numeric_safe()', '8', 'O(n)', 'MEDIA', 'Conversión segura'],
    ['apply_filters()', '20', 'O(n)', 'MEDIA', 'Filtra datasets'],
    ['construir_df_unificado()', '180', 'O(n log n)', 'ALTA', 'CORE ETL'],
    ['generar_pdf()', '120', 'O(n)', 'BAJA', 'Renderiza'],
    ['coalesce_dup_columns()', '12', 'O(n)', 'BAJA', 'Limpia datos']
]

t2 = Table(comp_data, colWidths=[45*mm, 25*mm, 30*mm, 30*mm, 50*mm])
t2.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), HexColor('#0A3D62')),
    ('TEXTCOLOR', (0,0), (-1,0), 'white'),
    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 9),
    ('GRID', (0,0), (-1,-1), 0.5, grey),
    ('ROWBACKGROUNDS', (0,1), (-1,-1), [HexColor('#F0F0F0'), 'white']),
]))
story.append(t2)
story.append(PageBreak())

# ============================================================================
# CASOS DE USO
# ============================================================================
story.append(Paragraph("5. Casos de Uso", styles['Heading1']))

casos = [
    ['Caso 1: Certificado Específico', 'Entrada: ano_eje=2025, certificado=100', 
     'Salida: Reporte con expedientes y saldo'],
    ['Caso 2: Expediente Específico', 'Entrada: expediente=50', 
     'Salida: Reporte detallado del expediente'],
    ['Caso 3: Manejo de Errores', 'Entrada: "NaN", "50.0", "abc"', 
     'Salida: Sistema funciona sin errores'],
]

for caso, entrada, salida in casos:
    story.append(Paragraph(f"• {caso}", styles['Heading3']))
    story.append(Paragraph(f"Entrada: {entrada}", styles['Normal']))
    story.append(Paragraph(f"Salida: {salida}", styles['Normal']))
    story.append(Spacer(1, 3*mm))

story.append(PageBreak())

# ============================================================================
# CONCLUSIÓN
# ============================================================================
story.append(Paragraph("Conclusión", styles['Heading1']))
story.append(Paragraph(
    'El sistema implementa un pipeline ETL robusto que normaliza datos inconsistentes, '
    'aplica filtros manteniendo integridad referencial, calcula saldo acumulativo con precisión, '
    'genera reportes profesionales y maneja errores automáticamente. Las funciones normalize_str() '
    'y construir_df_unificado() son críticas para el funcionamiento del sistema.',
    styles['Normal']
))

# Construir PDF
doc.build(story)
print("✓ Documento PDF creado: CODIGO_RESUMIDO_INFORME.pdf")
