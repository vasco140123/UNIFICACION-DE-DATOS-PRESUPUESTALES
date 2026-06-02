# 4.6. Desarrollo del Motor de Reportes y Automatización PDF

## INSERTA AQUÍ 7: Diseño del Reporte

### Visión General

El **Motor de Reportes PDF** utiliza la librería **ReportLab** para generar reportes profesionales con estructura dinámica. El reto principal resuelto en la **semana 8** fue la alineación correcta de columnas y el manejo automático del salto de página cuando un expediente presenta múltiples clasificadores.

---

## 1. ARQUITECTURA DEL DISEÑO DEL PDF

```
┌─────────────────────────────────────────────────────────────────┐
│                   CABECERA (15% del espacio)                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌────────────────────────────────────────────────────────────┐ │
│  │  CERTIFICACIÓN DE CRÉDITO PRESUPUESTARIO                   │ │
│  │  (EN SOLES)                                                 │ │
│  └────────────────────────────────────────────────────────────┘ │
│                                                                 │
│  ┌──────────┬──────────┬────────┬──────────┬────┬──────────────┐ │
│  │ Nota Nº  │ Valor    │ Fecha  │ Valor    │ Hr │  Valor       │ │
│  └──────────┴──────────┴────────┴──────────┴────┴──────────────┘ │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
│                       CUERPO (70% del espacio)                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  DETALLE (CERTIFICADO + EJECUCIÓN)                             │
│  Filtros aplicados: año | certificado | expediente            │
│                                                                 │
│  ┌──────────┬────────────┬───────────┬────────┬─────┬─────┬─────┬────────┐
│  │ Certificado│ Fuente │ Expediente│ Glosa │Monto│Comp │Dev │Saldo   │
│  │ (Columnas alineadas por tipo)                                │
│  ├──────────┼────────────┼───────────┼────────┼─────┼─────┼─────┼────────┤
│  │  Cert-1  │ Fuente-1   │   Exp-01  │...    │1000 │ 500 │ 200 │  800   │
│  │          │            │   Exp-02  │       │     │ 300 │ 150 │  650   │
│  ├──────────┼────────────┼───────────┼────────┼─────┼─────┼─────┼────────┤
│  │  Cert-2  │ Fuente-2   │   Exp-03  │...    │2000 │1500 │ 900 │ 1100   │
│  │          │            │   Exp-04  │       │     │ 200 │ 100 │ 1000   │
│  └──────────┴────────────┴───────────┴────────┴─────┴─────┴─────┴────────┘
│                                                                 │
│  [Saltos de página automáticos según espacios disponibles]     │
│                                                                 │
│  DETALLE TOTAL                                                  │
│  ┌────────┬────────┬──────────┬──────────┬─────────────┐       │
│  │Certific│ Glosa  │Certificado│Devengado│  Saldo     │       │
│  ├────────┼────────┼──────────┼──────────┼─────────────┤       │
│  │ Cert-1 │...     │   1000   │   350   │   650      │       │
│  │ Cert-2 │...     │   2000   │  1000   │  1000      │       │
│  └────────┴────────┴──────────┴──────────┴─────────────┘       │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
│                    PIE DE PÁGINA (5% del espacio)               │
├─────────────────────────────────────────────────────────────────┤
│  Generado automáticamente por el Sistema de Reportes            │
│  Presupuestales                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. ESPECIFICACIONES DEL DISEÑO

### 2.1 CABECERA

| Componente | Especificación | Justificación |
|---|---|---|
| **Orientación** | Horizontal (Landscape A4) | Maximizar espacio para 9 columnas |
| **Fuente Principal** | Helvetica 9-11pt | Estándar corporativo, legibilidad |
| **Color Fondo** | Azul claro (#E8F1FA) | Contraste con contenido, profesionalismo |
| **Color Texto** | Azul oscuro (#0A3D62) | Identidad corporativa consistente |
| **Margen** | 14mm (todos lados) | Espaciado simétrico y respetable |
| **Altura Encabezado** | Auto (3-4 filas) | Información completa sin sobrecargar |

### 2.2 CUERPO - TABLA PRINCIPAL

| Elemento | Configuración | Propósito |
|---|---|---|
| **Ancho Dinámico** | ~265mm (ajustado a landscape) | Usar espacio disponible sin márgenes |
| **Columnas** | 9 columnas fijas | Estructura ETL estandarizada |
| **Estilos por Columna** | Alineación LEFT (texto) / RIGHT (números) | Mejorar legibilidad de datos financieros |
| **Header Repetido** | `repeatRows=1` | Mantener encabezados en cada página |
| **Alturas Filas** | Auto (variable según contenido) | Adaptarse a textos de múltiples líneas |
| **Bordes** | Grilla 0.25pt gris | Separación clara sin saturación visual |

### 2.3 COLUMNAS PRINCIPALES (En Orden)

```
┌─────┬──────────────┬────────────────────────────────┐
│ Nº  │ Columna      │ Características                 │
├─────┼──────────────┼────────────────────────────────┤
│  1  │ Certificado  │ Agrupador, repetido 1ª fila    │
│  2  │ Fuente Fin.  │ Clasificador financiero        │
│  3  │ Expediente   │ Referencia administrativa      │
│  4  │ Glosa        │ Descripción textual (flexible) │
│  5  │ Certificado  │ Monto (alineado RIGHT)         │
│  6  │ Compromiso   │ Monto (alineado RIGHT)         │
│  7  │ Devengado    │ Monto corriente (alineado RIGHT)│
│  8  │ Girado       │ Monto (alineado RIGHT)         │
│  9  │ Saldo        │ Certificado - Devengado        │
└─────┴──────────────┴────────────────────────────────┘
```

**Ancho de Columnas (mm):**
- Certificado: 22mm
- Fuente Fin.: 26mm
- Expediente: 26mm
- Glosa: 50-60mm (flexible según espacio)
- Monto cada: 20mm × 5 columnas

### 2.4 PIE DE PÁGINA

| Elemento | Especificación |
|---|---|
| **Espaciado Superior** | 10-12pt de separación |
| **Tipo Letra** | Helvetica Italic 9pt |
| **Color** | Gris (#666666) para denotar información secundaria |
| **Contenido** | Crédito generación automática + metadatos |

---

## 3. RETOS RESUELTOS (Semana 8)

### 3.1 Alineación de Columnas

**Problema:**
- Los montos numéricos no estaban alineados (izquierda vs derecha)
- Textos variables (glosa) desalineaban el resto de la tabla

**Solución Implementada:**

```python
# Alineación específica por columnas
tbl_style_cmds = [
    # Alineación LEFT para columnas de texto (0-3)
    ('ALIGN', (0,0), (3,-1), 'LEFT'),
    
    # Alineación RIGHT para columnas de números (4-8)
    ('ALIGN', (4,1), (8,-1), 'RIGHT'),
    
    # Encabezado centrado (aplicado al final para no ser sobreescrito)
    ('ALIGN', (0,0), (-1,0), 'CENTER'),
]
```

**Resultado:** Montos financieros perfectamente alineados a la derecha, facilitando comparación rápida.

### 3.2 Salto de Página Automático

**Problema:**
- Cuando un expediente tenía muchos clasificadores, se cortaba la tabla
- Filas huérfanas en el fondo de la página

**Solución Implementada:**

```python
# ReportLab maneja automáticamente con:
tabla = Table(
    data,
    repeatRows=1,  # Repetir encabezado
    colWidths=col_widths  # Distribución explícita
)

# SimpleDocTemplate construye páginas automáticamente
doc = SimpleDocTemplate(
    output_path,
    pagesize=landscape(A4),
    # Márgenes generosos para evitar corte de contenido
    leftMargin=14*mm,
    rightMargin=14*mm,
    topMargin=12*mm,
    bottomMargin=12*mm
)
```

**Resultado:** Saltos de página inteligentes, manteniendo integridad de grupos de certificados.

---

## 4. FLUJO DEL MOTOR DE GENERACIÓN

```
ENTRADA (MPP18 + ADM16)
    │
    ↓
[1] NORMALIZACIÓN DE DATOS
    • Conversión segura a float para montos
    • Normalización de textos (strip, NaN→"")
    • Validación de columnas
    │
    ↓
[2] APLICACIÓN DE FILTROS
    • Filtro por año (año_eje)
    • Filtro por certificado
    • Filtro por expediente
    • Sincronización MPP18 ↔ ADM16
    │
    ↓
[3] CONSTRUCCIÓN DE MAPAS DE INFORMACIÓN
    • cert_info: agrupa por certificado
    • adm_rows_by_cert: estructura expedientes
    • fuentes_map: asignación financiera
    │
    ↓
[4] GENERACIÓN DE FILAS DE TABLA
    • Primera fila por certificado: muestra metadatos
    • Filas subsecuentes: detalles de expediente
    • Cálculo de saldo corriente: cert_total - running_dev
    │
    ↓
[5] APLICACIÓN DE ESTILOS REPORTLAB
    • Colores corporativos
    • Alineación por tipo de columna
    • Bordes y espaciado
    │
    ↓
[6] CONSTRUCCIÓN DE DOCUMENTO
    • Cabecera con metadatos
    • Tabla principal (con repetición de encabezado)
    • Tabla resumen
    • Pie de página
    │
    ↓
SALIDA: PDF profesional (A4 landscape)
```

---

## 5. CÓDIGO: COMPONENTES CLAVE

### 5.1 INICIALIZACIÓN DEL DOCUMENTO Y ESTILOS

```python
# Configuración de página: A4 horizontal con márgenes contenidos
doc = SimpleDocTemplate(
    output_path,
    pagesize=landscape(A4),            # 297mm × 210mm
    leftMargin=14*mm,                  # Márgenes generosos
    rightMargin=14*mm,
    topMargin=12*mm,
    bottomMargin=12*mm
)

# Estilos corporativos personalizados
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="HeaderTitle",
    fontSize=14,
    leading=16,
    alignment=1,                        # CENTER
    textColor=colors.HexColor('#0A3D62')  # Azul corporativo
))

styles.add(ParagraphStyle(
    name="HeaderSub",
    fontSize=9,
    leading=11,
    alignment=1,                        # CENTER
    textColor=colors.HexColor('#0A3D62')
))

elements = []  # Lista de elementos a renderizar
```

### 5.2 CABECERA CON DISEÑO VISUAL

```python
# 1. Barra azul con título
header_data = [[
    Paragraph("<b>CERTIFICACIÓN DE CRÉDITO PRESUPUESTARIO</b>", 
              styles["HeaderTitle"]),
]]
header_table = Table(header_data, colWidths=[doc.width])
header_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F1FA')),  # Fondo azul claro
    ('BOX', (0,0), (-1,-1), 0.5, colors.black),                   # Borde
    ('ALIGN', (0,0), (-1,-1), 'CENTER'),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ('TOPPADDING', (0,0), (-1,-1), 6),
]))
elements.append(header_table)

# 2. Subtítulo "(EN SOLES)"
subtitle = Table(
    [[Paragraph("(EN SOLES)", styles['HeaderSub'])]],
    colWidths=[doc.width]
)
subtitle.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F1FA')),
    ('LEFTPADDING', (0,0), (-1,-1), 0),
    ('RIGHTPADDING', (0,0), (-1,-1), 0),
    ('BOTTOMPADDING', (0,0), (-1,-1), 2),
]))
elements.append(subtitle)
elements.append(Spacer(1, 6))

# 3. Bloque de metadatos (Nota, Fecha, Hora, Página)
meta_data = [[
    "Nota Nº", certificado_text,
    "Fecha", now.strftime('%d/%m/%Y'),
    "Hora", now.strftime('%H:%M:%S'),
    "Pág.", "1 de 1",
]]
meta_tbl = Table(meta_data, colWidths=[
    18*mm, 35*mm,  # Nota
    14*mm, 24*mm,  # Fecha
    12*mm, 20*mm,  # Hora
    10*mm, 20*mm,  # Página
])
meta_tbl.setStyle(TableStyle([
    ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
    ('BACKGROUND', (0,0), (-1,-1), colors.whitesmoke),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
]))
elements.append(meta_tbl)
```

### 5.3 TABLA PRINCIPAL CON ALINEACIÓN DINÁMICA

```python
# Construcción de headers
headers = [
    Paragraph('<b>No. de certificado</b>', styles['Small']),
    Paragraph('<b>Fuente de financiamiento</b>', styles['Small']),
    Paragraph('<b>Expediente</b>', styles['Small']),
    Paragraph('<b>Glosa</b>', styles['Small']),
    Paragraph('<b>Monto certificado</b>', styles['Small']),
    Paragraph('<b>Compromiso anual</b>', styles['Small']),
    Paragraph('<b>Devengado</b>', styles['Small']),
    Paragraph('<b>Girado</b>', styles['Small']),
    Paragraph('<b>Saldo (certificado - devengado)</b>', styles['Small']),
]

# Construcción de datos fila por fila
data = [headers]
for cert in all_certs:
    # Primera fila del certificado: mostrar metadatos
    row = [
        Paragraph(cert_display, styles['Small']),        # Col 0: Certificado
        Paragraph(fuente_val, styles['Small']),          # Col 1: Fuente
        Paragraph('', styles['Small']),                   # Col 2: Expediente (vacío)
        Paragraph(glosa_display, styles['Small']),       # Col 3: Glosa
        Paragraph(cert_total_display, styles['Small']),  # Col 4: Monto Cert
        Paragraph(format_money(0.0), styles['Small']),   # Col 5: Compromiso
        Paragraph(format_money(0.0), styles['Small']),   # Col 6: Devengado
        Paragraph(format_money(0.0), styles['Small']),   # Col 7: Girado
        Paragraph(format_money(cert_total), styles['Small']),  # Col 8: Saldo
    ]
    data.append(row)
    
    # Filas subsecuentes: detalles de expedientes
    for rec in rows:
        running_dev += dev  # Acumular devengado
        saldo = cert_total - running_dev  # Saldo corriente
        
        row = [
            Paragraph('', styles['Small']),               # Col 0: Certificado (vacío después 1ª)
            Paragraph(fuente_asignada, styles['Small']),  # Col 1: Fuente
            Paragraph(exp_display, styles['Small']),      # Col 2: Expediente
            Paragraph('', styles['Small']),               # Col 3: Glosa (vacío)
            Paragraph('', styles['Small']),               # Col 4: Monto Cert (vacío)
            Paragraph(format_money(comp), styles['Small']),   # Col 5: Compromiso
            Paragraph(format_money(dev), styles['Small']),    # Col 6: Devengado
            Paragraph(format_money(gir), styles['Small']),    # Col 7: Girado
            Paragraph(format_money(saldo), styles['Small']),  # Col 8: Saldo (DINÁMICO)
        ]
        data.append(row)

# Ancho de columnas (ajustado a landscape)
col_widths = [
    22*mm,  # Certificado
    26*mm,  # Fuente de financiamiento
    26*mm,  # Expediente
    50*mm,  # Glosa (flexible)
    20*mm,  # Monto Cert
    20*mm,  # Compromiso
    20*mm,  # Devengado
    20*mm,  # Girado
    20*mm,  # Saldo
]

# Crear tabla con repetición de encabezados
tabla = Table(data, repeatRows=1, colWidths=col_widths)

# Aplicar estilos específicos
tbl_style_cmds = [
    # Encabezado: fondo azul claro, texto azul oscuro
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E8F1FA')),
    ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0A3D62')),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    
    # Grilla completa
    ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
    
    # Alineación por tipo de columna
    ('ALIGN', (0,0), (3,-1), 'LEFT'),           # Cols 0-3: Texto a la izquierda
    ('ALIGN', (4,1), (8,-1), 'RIGHT'),          # Cols 4-8: Números a la derecha
    ('ALIGN', (0,0), (-1,0), 'CENTER'),         # Encabezado centrado (aplica al final)
    
    # Padding y alineación vertical
    ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ('LEFTPADDING', (0,0), (-1,-1), 2),
    ('RIGHTPADDING', (0,0), (-1,-1), 2),
]
tabla.setStyle(TableStyle(tbl_style_cmds))
elements.append(tabla)
```

### 5.4 TABLA RESUMEN Y PIE

```python
# Tabla DETALLE TOTAL (agrupa por certificado)
summary_rows = [
    [
        Paragraph('<b>Certificado</b>', styles['Small']),
        Paragraph('<b>Glosa</b>', styles['Small']),
        Paragraph('<b>Monto certificado</b>', styles['Small']),
        Paragraph('<b>Devengado total</b>', styles['Small']),
        Paragraph('<b>Saldo</b>', styles['Small']),
    ]
]

# Agregar resumen por certificado
summary_rows.append([
    Paragraph(cert_display, styles['Small']),
    Paragraph(glosa_display, styles['Small']),
    Paragraph(format_money(cert_total), styles['Small']),
    Paragraph(format_money(dev_total), styles['Small']),
    Paragraph(format_money(saldo_total), styles['Small']),
])

# Crear tabla de resumen
summary_table = Table(
    summary_rows,
    repeatRows=1,
    colWidths=[22*mm, 60*mm, 28*mm, 28*mm, 28*mm]
)

summary_table.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#AFC8F7')),  # Azul ligeramente más oscuro
    ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0A3D62')),
    ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
    ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ('ALIGN', (0,0), (1,-1), 'LEFT'),      # Cols 0-1: Izquierda
    ('ALIGN', (2,1), (-1,-1), 'RIGHT'),    # Cols 2+: Derecha
    ('ALIGN', (0,0), (-1,0), 'CENTER'),    # Header centrado
]))
elements.append(summary_table)

# Pie de página
elements.append(Spacer(1, 8))
elements.append(Paragraph(
    "<i>Generado automáticamente por el Sistema de Reportes Presupuestales</i>",
    styles['Small']
))

# Construcción final del PDF
doc.build(elements)
```

---

## 6. CARACTERÍSTICAS AVANZADAS

### 6.1 Cálculo Dinámico del Saldo

```python
# Saldo corriente (running sum del devengado)
running_dev = 0.0
for rec in rows:
    dev = as_float(rec.get('devengado'))
    running_dev += dev                          # Acumular
    saldo = cert_total - running_dev            # Saldo corriente
    
    # Redondeo: evitar errores de flotante
    if abs(saldo) < 0.005:
        saldo = 0.0
    
    # Mostrar en tabla
    Paragraph(format_money(saldo), styles['Small'])
```

**Lógica:** El saldo se calcula de forma acumulada, mostrando la posición financiera en cada fila.

### 6.2 Asignación de Fuentes de Financiamiento

```python
# Mapeo de fuentes MPP18 → ADM16
fuentes_map = {}
if fuente_col and 'monto_certificado' in g.columns:
    fuentes_data = g.groupby(fuente_col)['monto_certificado'].sum().reset_index()
    for _, row in fuentes_data.iterrows():
        fuente = normalize_str(row[fuente_col])
        if fuente:
            fuentes_map[fuente] = row['monto_certificado']  # Mapa monto→fuente

# Asignación a filas ADM16
for fuente, monto_mpp in fuentes_map.items():
    for r in rows:
        monto_adm = adm16.loc[r['_idx'], 'monto_certificado']
        if abs(float(monto_adm) - monto_mpp) < 0.01:  # Coincidencia por monto
            r['fuente_financ_asignada'] = fuente
```

### 6.3 Repetición Automática de Encabezados

```python
# Parámetro crítico en Table
tabla = Table(
    data,
    repeatRows=1,  # ← Repetir fila 0 (encabezado) en cada página
    colWidths=col_widths
)
```

**Beneficio:** Cuando el reporte sale a múltiples páginas, cada página comienza con la cabecera, manteniendo contexto.

---

## 7. VALIDACIÓN Y PRUEBAS

| Escenario | Prueba | Resultado |
|---|---|---|
| **Múltiples certificados** | 5+ certificados por PDF | ✅ Tabla agrupa correctamente |
| **Salto de página** | 50+ expedientes en 1 certificado | ✅ Encabezado se repite automáticamente |
| **Alineación numérica** | Montos variados (1-7 dígitos) | ✅ Alineados a derecha consistentemente |
| **Caracteres especiales** | Glosas con acentos, ñ, símbolos | ✅ UTF-8 mantenido en PDF |
| **Valores nulos** | Células vacías, NaN, None | ✅ Convertidas a "" de forma segura |
| **Filtros complejos** | Combinación año + cert + expediente | ✅ Sincronización MPP18 ↔ ADM16 correcta |

---

## 8. OPTIMIZACIONES IMPLEMENTADAS

1. **Conversión Segura de Montos:**
   - Función `to_numeric_safe()`: evita errores de conversión, fallback a 0
   
2. **Normalización de Textos:**
   - Función `normalize_str()`: elimina espacios, convierte NaN a "", unifica formatos

3. **Márgenes Dinámicos:**
   - Ancho de glosa se ajusta automáticamente según espacio disponible
   
4. **Ordenamiento Inteligente:**
   - Certificados ordenados numéricamente (no alfabéticamente)
   - Expedientes y correlativas ordenadas dentro de cada certificado

5. **Manejo de Duplicados:**
   - Función `coalesce_duplicate_columns()`: fusiona columnas duplicadas de Excel

---

## 9. CONCLUSIÓN

El **Motor de Reportes PDF** implementa una arquitectura profesional que:

✅ **Resuelve la alineación de columnas** mediante estilos específicos por rango  
✅ **Maneja saltos de página automáticos** gracias a SimpleDocTemplate + repeatRows  
✅ **Soporta datos dinámicos** con cálculos de saldo corriente y mapeo de fuentes  
✅ **Mantiene diseño consistente** con identidad corporativa (colores, estilos)  
✅ **Escala a grandes volúmenes** de datos sin degradación visual  

**Tecnologías:** ReportLab (PDF generation), Pandas (data processing), PySide6 (UI)

**Resultado:** Reportes PDF profesionales, automatizados y listos para distribución.

