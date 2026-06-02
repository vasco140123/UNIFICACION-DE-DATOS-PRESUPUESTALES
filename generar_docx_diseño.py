#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generar documento Word profesional sobre diseño del reporte PDF"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# PORTADA
title = doc.add_heading('INSERTA AQUI 7', level=1)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_format = title.runs[0]
title_format.font.size = Pt(24)
title_format.font.bold = True
title_format.font.color.rgb = RGBColor(10, 61, 98)

subtitle = doc.add_heading('Diseño del Reporte PDF', level=2)
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph()

desc = doc.add_paragraph('Motor de Reportes Presupuestales Automatizados')
desc.alignment = WD_ALIGN_PARAGRAPH.CENTER
desc.runs[0].italic = True

doc.add_paragraph('Libreria: ReportLab | Resolucion: Semana 8')
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.paragraphs[-1].runs[0].font.size = Pt(10)

# SECCION 1: ARQUITECTURA VISUAL
doc.add_page_break()
doc.add_heading('1. ARQUITECTURA VISUAL DEL PDF', level=2)
doc.add_heading('1.1 Esquema General (Wireframe)', level=3)

# Tabla del wireframe
wireframe_table = doc.add_table(rows=5, cols=2)
wireframe_table.style = 'Light Grid Accent 1'

# Fila 1: Cabecera
cell = wireframe_table.rows[0].cells[0]
cell.text = 'CABECERA (15%)'
cell.paragraphs[0].runs[0].font.bold = True
cell = wireframe_table.rows[0].cells[1]
cell.text = 'Logo | Titulo "CERTIFICACION DE CREDITO PRESUPUESTARIO" | Fecha/Hora/Pagina'

# Fila 2: Metadatos
cell = wireframe_table.rows[1].cells[0]
cell.text = 'METADATOS (5%)'
cell.paragraphs[0].runs[0].font.bold = True
cell = wireframe_table.rows[1].cells[1]
cell.text = 'Nota N. | Fecha | Hora | Pagina | Filtros Aplicados'

# Fila 3: Cuerpo
cell = wireframe_table.rows[2].cells[0]
cell.text = 'CUERPO (70%)'
cell.paragraphs[0].runs[0].font.bold = True
cell = wireframe_table.rows[2].cells[1]
cell.text = 'Tabla Principal (9 columnas) | Datos dinamicos | Saltos pagina automaticos'

# Fila 4: Resumen
cell = wireframe_table.rows[3].cells[0]
cell.text = 'DETALLE TOTAL (7%)'
cell.paragraphs[0].runs[0].font.bold = True
cell = wireframe_table.rows[3].cells[1]
cell.text = 'Tabla Resumen | Agregados por certificado'

# Fila 5: Pie
cell = wireframe_table.rows[4].cells[0]
cell.text = 'PIE (3%)'
cell.paragraphs[0].runs[0].font.bold = True
cell = wireframe_table.rows[4].cells[1]
cell.text = 'Credito generacion automatica | Metadatos'

# COMPONENTES
doc.add_heading('1.2 Componentes del Diseño', level=3)

comp_table = doc.add_table(rows=7, cols=3)
comp_table.style = 'Light Grid Accent 1'

headers = comp_table.rows[0].cells
headers[0].text = 'Componente'
headers[1].text = 'Especificacion'
headers[2].text = 'Justificacion'

for h in headers:
    h.paragraphs[0].runs[0].font.bold = True

# Datos
rows_data = [
    ('Orientacion', 'Horizontal (Landscape A4, 297x210 mm)', 'Maximizar espacio para 9 columnas'),
    ('Tipografia', 'Helvetica 9-11pt', 'Estandar corporativo + legibilidad'),
    ('Color Primario', 'Azul Corporativo #0A3D62', 'Identidad visual consistente'),
    ('Color Fondo', 'Azul Claro #E8F1FA', 'Contraste con contenido'),
    ('Margenes', '14mm (todos lados)', 'Espaciado simetrico y respetable'),
    ('Encabezados', 'Repetidos (repeatRows=1)', 'Contexto en cada pagina'),
]

for i, (comp, espec, just) in enumerate(rows_data, start=1):
    row = comp_table.rows[i].cells
    row[0].text = comp
    row[1].text = espec
    row[2].text = just

# COLUMNAS TABLA
doc.add_page_break()
doc.add_heading('2. ESTRUCTURA DE TABLA PRINCIPAL', level=2)
doc.add_heading('2.1 Las 9 Columnas (En Orden)', level=3)

col_table = doc.add_table(rows=10, cols=4)
col_table.style = 'Light Grid Accent 1'

headers = col_table.rows[0].cells
headers[0].text = 'N.'
headers[1].text = 'Columna'
headers[2].text = 'Alineacion'
headers[3].text = 'Caracteristicas'

for h in headers:
    h.paragraphs[0].runs[0].font.bold = True
    h.paragraphs[0].runs[0].font.color.rgb = RGBColor(10, 61, 98)

cols_data = [
    ('1', 'No. de certificado', 'LEFT', 'Agrupador primario, repetido en 1a fila'),
    ('2', 'Fuente de financiamiento', 'LEFT', 'Clasificador financiero'),
    ('3', 'Expediente', 'LEFT', 'Referencia administrativa unica'),
    ('4', 'Glosa', 'LEFT', 'Descripcion textual (variable, flexible)'),
    ('5', 'Monto certificado', 'RIGHT', 'Monto del certificado (numerico)'),
    ('6', 'Compromiso anual', 'RIGHT', 'Monto comprometido (numerico)'),
    ('7', 'Devengado', 'RIGHT', 'Monto devengado corriente (numerico)'),
    ('8', 'Girado', 'RIGHT', 'Monto girado (numerico)'),
    ('9', 'Saldo', 'RIGHT', 'Saldo = Certificado - Devengado (DINAMICO)'),
]

for i, (num, col, align, desc) in enumerate(cols_data, start=1):
    row = col_table.rows[i].cells
    row[0].text = num
    row[1].text = col
    row[2].text = align
    row[3].text = desc

# ANCHOS
doc.add_heading('2.2 Anchos de Columna (A4 Landscape)', level=3)

widths_table = doc.add_table(rows=11, cols=3)
widths_table.style = 'Light Grid Accent 1'

headers = widths_table.rows[0].cells
headers[0].text = 'Columna'
headers[1].text = 'Ancho'
headers[2].text = 'Notas'

for h in headers:
    h.paragraphs[0].runs[0].font.bold = True

widths_data = [
    ('Certificado', '22mm', 'Referencia corta'),
    ('Fuente', '26mm', 'Texto variable'),
    ('Expediente', '26mm', 'Identificador'),
    ('Glosa', '50-60mm', 'FLEXIBLE segun espacio'),
    ('Monto Cert', '20mm', 'Alineado RIGHT'),
    ('Compromiso', '20mm', 'Alineado RIGHT'),
    ('Devengado', '20mm', 'Alineado RIGHT'),
    ('Girado', '20mm', 'Alineado RIGHT'),
    ('Saldo', '20mm', 'Alineado RIGHT (Dinamico)'),
]

for i, (col, ancho, notas) in enumerate(widths_data, start=1):
    row = widths_table.rows[i].cells
    row[0].text = col
    row[1].text = ancho
    row[2].text = notas

# RETOS
doc.add_page_break()
doc.add_heading('3. RETOS RESUELTOS (Semana 8)', level=2)

doc.add_heading('3.1 Reto: Alineacion de Columnas', level=3)
p = doc.add_paragraph('Problema identificado:', style='List Bullet')
doc.add_paragraph('Montos numericos desalineados (Left vs Right)', style='List Bullet 2')
doc.add_paragraph('Textos variables (glosa) desalineaban tabla', style='List Bullet 2')
doc.add_paragraph('Imposible comparar cifras a primera vista', style='List Bullet 2')

p = doc.add_paragraph('Solucion implementada:', style='List Bullet')
doc.add_paragraph('Alineacion LEFT para columnas de texto (0-3)', style='List Bullet 2')
doc.add_paragraph('Alineacion RIGHT para columnas numericas (4-8)', style='List Bullet 2')
doc.add_paragraph('Encabezado centrado aplicado al final (no sobreescrito)', style='List Bullet 2')

doc.add_paragraph('Resultado: Montos perfectamente alineados, legibilidad optimizada')
doc.paragraphs[-1].runs[0].font.bold = True
doc.paragraphs[-1].runs[0].font.color.rgb = RGBColor(34, 139, 34)

# CODIGO
doc.add_heading('Codigo de Alineacion:', level=4)
code = doc.add_paragraph()
code_text = """tbl_style_cmds = [
    ('ALIGN', (0,0), (3,-1), 'LEFT'),      # Cols 0-3: Texto
    ('ALIGN', (4,1), (8,-1), 'RIGHT'),     # Cols 4-8: Numeros
    ('ALIGN', (0,0), (-1,0), 'CENTER'),    # Header (ultimo)
]"""
code.add_run(code_text).font.name = 'Courier New'
code.runs[0].font.size = Pt(8)

# RETO 2
doc.add_heading('3.2 Reto: Salto de Pagina Automatico', level=3)
p = doc.add_paragraph('Problema identificado:', style='List Bullet')
doc.add_paragraph('Expedientes con muchos clasificadores cortaban tabla', style='List Bullet 2')
doc.add_paragraph('Filas huerfanas en fondo de pagina', style='List Bullet 2')
doc.add_paragraph('Encabezados no se repetian en paginas posteriores', style='List Bullet 2')

p = doc.add_paragraph('Solucion implementada:', style='List Bullet')
doc.add_paragraph('SimpleDocTemplate maneja paginacion automatica', style='List Bullet 2')
doc.add_paragraph('Parametro repeatRows=1 en Table', style='List Bullet 2')
doc.add_paragraph('Margenes generosos para evitar corte de contenido', style='List Bullet 2')

doc.add_paragraph('Resultado: Saltos inteligentes, integridad de grupos, encabezados repetidos')
doc.paragraphs[-1].runs[0].font.bold = True
doc.paragraphs[-1].runs[0].font.color.rgb = RGBColor(34, 139, 34)

# CODIGO 2
doc.add_heading('Codigo de Configuracion:', level=4)
code = doc.add_paragraph()
code_text = """tabla = Table(data, repeatRows=1, colWidths=col_widths)

doc = SimpleDocTemplate(
    output_path,
    pagesize=landscape(A4),
    leftMargin=14*mm,   # Margenes generosos
    rightMargin=14*mm,
    topMargin=12*mm,
    bottomMargin=12*mm
)"""
code.add_run(code_text).font.name = 'Courier New'
code.runs[0].font.size = Pt(8)

# FLUJO
doc.add_page_break()
doc.add_heading('4. FLUJO DE GENERACION DEL REPORTE', level=2)

flow_table = doc.add_table(rows=7, cols=2)
flow_table.style = 'Light Grid Accent 1'

flow_data = [
    ('Paso 1', 'NORMALIZACION DE DATOS\nConversion segura a float | Normalizacion textos | Validacion columnas'),
    ('Paso 2', 'APLICACION DE FILTROS\nFiltro ano | Filtro certificado | Filtro expediente | Sincronizacion'),
    ('Paso 3', 'CONSTRUCCION DE MAPAS\ncert_info | adm_rows_by_cert | fuentes_map'),
    ('Paso 4', 'GENERACION DE FILAS\n1a fila: metadatos | Filas subsecuentes: expedientes | Saldo corriente'),
    ('Paso 5', 'APLICACION DE ESTILOS\nColores corporativos | Alineacion por tipo | Bordes y espaciado'),
    ('Paso 6', 'CONSTRUCCION DOCUMENTO\nCabecera + Tabla principal + Tabla resumen + Pie'),
]

for i, (paso, desc) in enumerate(flow_data, start=1):
    row = flow_table.rows[i].cells
    row[0].text = paso
    row[0].paragraphs[0].runs[0].font.bold = True
    row[1].text = desc

# CARACTÉRISTICAS
doc.add_page_break()
doc.add_heading('5. CARACTERISTICAS ESPECIALES IMPLEMENTADAS', level=2)

doc.add_heading('5.1 Calculo Dinamico del Saldo', level=3)
doc.add_paragraph('El saldo se calcula de forma acumulada (running sum):')
doc.add_paragraph('Saldo = Monto Certificado - SUMA(Devengado hasta la fila actual)')

code = doc.add_paragraph()
code_text = """running_dev = 0.0
for rec in rows:
    dev = as_float(rec.get('devengado'))
    running_dev += dev              # Acumular devengado
    saldo = cert_total - running_dev    # Saldo dinamico
    if abs(saldo) < 0.005:
        saldo = 0.0                 # Redondeo"""
code.add_run(code_text).font.name = 'Courier New'
code.runs[0].font.size = Pt(8)

doc.add_heading('5.2 Asignacion de Fuentes de Financiamiento', level=3)
doc.add_paragraph('Las fuentes (MPP18) se asignan a las filas (ADM16) mediante mapeo de montos.')

doc.add_heading('5.3 Repeticion Automatica de Encabezados', level=3)
doc.add_paragraph('Cada página repetida comienza con la cabecera completa, manteniendo contexto.')

# VALIDACION
doc.add_page_break()
doc.add_heading('6. VALIDACION Y PRUEBAS', level=2)

val_table = doc.add_table(rows=7, cols=3)
val_table.style = 'Light Grid Accent 1'

headers = val_table.rows[0].cells
headers[0].text = 'Escenario'
headers[1].text = 'Prueba'
headers[2].text = 'Resultado'

for h in headers:
    h.paragraphs[0].runs[0].font.bold = True

val_data = [
    ('Multiples certificados', '5+ certificados por PDF', 'OK: Tabla agrupa correctamente'),
    ('Salto de pagina', '50+ expedientes en 1 cert', 'OK: Encabezado se repite'),
    ('Alineacion numerica', 'Montos variados (1-7 digitos)', 'OK: Alineados RIGHT'),
    ('Caracteres especiales', 'Glosas con acentos, ñ', 'OK: UTF-8 mantenido'),
    ('Valores nulos', 'Celulas vacias, NaN, None', 'OK: Convertidas a seguramente'),
    ('Filtros complejos', 'Combinacion año+cert+exp', 'OK: Sincronizacion correcta'),
]

for i, (escenario, prueba, resultado) in enumerate(val_data, start=1):
    row = val_table.rows[i].cells
    row[0].text = escenario
    row[1].text = prueba
    row[2].text = resultado

# CONCLUSION
doc.add_page_break()
doc.add_heading('7. CONCLUSION', level=2)

doc.add_paragraph('El Motor de Reportes PDF implementa una arquitectura profesional que cumple con todos los requisitos:')

doc.add_paragraph('Alineacion de columnas perfeccionada', style='List Bullet')
doc.add_paragraph('Saltos de pagina automaticos e inteligentes', style='List Bullet')
doc.add_paragraph('Datos dinamicos con calculos de saldo corriente', style='List Bullet')
doc.add_paragraph('Diseño consistente con identidad corporativa', style='List Bullet')
doc.add_paragraph('Escalable a grandes volumenes de datos', style='List Bullet')

doc.add_paragraph()
p = doc.add_paragraph('Tecnologias: ')
p.add_run('ReportLab (PDF generation)').bold = True
p.add_run(' | ')
p.add_run('Pandas (data processing)').bold = True
p.add_run(' | ')
p.add_run('PySide6 (UI)').bold = True

p = doc.add_paragraph('Resultado: Reportes PDF profesionales, automatizados y listos para distribucion.')
p.runs[0].italic = True

# GUARDAR
doc.save('DISEÑO_REPORTE_PDF.docx')
print('Documento Word creado: DISEÑO_REPORTE_PDF.docx')
