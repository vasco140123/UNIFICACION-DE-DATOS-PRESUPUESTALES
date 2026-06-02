import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

def generar_reporte_unificado(mpp18, adm16, ano, cert, output_file="Reporte_Unificado.pdf"):
    """
    Genera un PDF con datos unificados de MPP18 (certificación) y ADM16 (ejecución),
    mostrando los detalles y totales de cada aspecto.
    """

    # === 1. Filtrar datos ===
    df_mpp18 = mpp18[(mpp18["ano_eje"] == int(ano)) & (mpp18["certificado"] == int(cert))]
    df_adm16 = adm16[(adm16["ano_eje"] == int(ano)) & (adm16["certificado"] == int(cert))]

    if df_mpp18.empty:
        raise ValueError("❌ No se encontró información en MPP18 para ese certificado.")
    if df_adm16.empty:
        raise ValueError("❌ No se encontró información en ADM16 para ese certificado.")

    # === 2. Crear documento ===
    doc = SimpleDocTemplate(output_file, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # === 3. Encabezado ===
    titulo = Paragraph(
        f"<b>UNIVERSIDAD NACIONAL DEL CENTRO DEL PERÚ</b><br/>"
        f"<b>ÁREA DE PRESUPUESTO</b><br/><br/>"
        f"<b>REPORTE UNIFICADO DE CERTIFICACIÓN Y EJECUCIÓN</b><br/>"
        f"Nota Nº {cert} - Año {ano}",
        styles['Title']
    )
    elements.append(titulo)
    elements.append(Spacer(1, 12))

    # === 4. Tabla de Certificación (MPP18) ===
    columnas_mpp18 = ["fuente_financ", "meta", "clasificador", "glosa", "monto_certificado"]
    columnas_presentes = [c for c in columnas_mpp18 if c in df_mpp18.columns]

    data_mpp18 = [columnas_presentes]
    for _, row in df_mpp18.iterrows():
        fila = [row.get(c, "") for c in columnas_presentes]
        data_mpp18.append(fila)

    tabla_mpp18 = Table(data_mpp18, repeatRows=1)
    tabla_mpp18.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#003366")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elements.append(Paragraph("<b>Detalle de Certificación (MPP18)</b>", styles['Heading2']))
    elements.append(tabla_mpp18)
    elements.append(Spacer(1, 12))

    # === 5. Tabla de Ejecución (ADM16) ===
    columnas_adm16 = ["expediente", "compromiso", "devengado", "girado"]
    columnas_presentes2 = [c for c in columnas_adm16 if c in df_adm16.columns]

    data_adm16 = [columnas_presentes2]
    for _, row in df_adm16.iterrows():
        fila = [row.get(c, "") for c in columnas_presentes2]
        data_adm16.append(fila)

    tabla_adm16 = Table(data_adm16, repeatRows=1)
    tabla_adm16.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#660000")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,1), (-1,-1), colors.whitesmoke),
    ]))

    elements.append(Paragraph("<b>Detalle de Ejecución (ADM16)</b>", styles['Heading2']))
    elements.append(tabla_adm16)
    elements.append(Spacer(1, 12))

    # === 6. Totales Unificados ===
    total_cert = df_mpp18["monto_certificado"].sum() if "monto_certificado" in df_mpp18 else 0
    total_comp = df_adm16["compromiso"].sum() if "compromiso" in df_adm16 else 0
    total_dev = df_adm16["devengado"].sum() if "devengado" in df_adm16 else 0
    total_gir = df_adm16["girado"].sum() if "girado" in df_adm16 else 0

    saldo = total_cert - total_comp if total_cert else 0

    resumen = Paragraph(
        f"<b>RESUMEN UNIFICADO:</b><br/>"
        f"Total Certificación: {total_cert:,.2f}<br/>"
        f"Total Compromiso: {total_comp:,.2f}<br/>"
        f"Total Devengado: {total_dev:,.2f}<br/>"
        f"Total Girado: {total_gir:,.2f}<br/>"
        f"Saldo (Certificado - Compromiso): {saldo:,.2f}",
        styles['Normal']
    )
    elements.append(resumen)

    # === 7. Pie de página ===
    pie = Paragraph(
        "<br/><i>Generado automáticamente por el Sistema de Unificación de Datos Presupuestales - UNCP</i>",
        styles['Normal']
    )
    elements.append(pie)

    # === 8. Construir PDF ===
    doc.build(elements)
    print(f"✅ Reporte unificado generado: {output_file}")
    