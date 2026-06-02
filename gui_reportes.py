# -*- coding: utf-8 -*-
"""
GUI para generar reportes PDF profesionales a partir de MPP18 (certificación) y ADM16 (ejecución),
con filtros por año, certificado y expediente.

- Permite seleccionar manualmente ambos Excel.
- Aplica filtros opcionales: año (ano_eje), certificado, expediente.
- Genera un PDF con formato profesional inspirado en la "NOTA" de certificación.

Requisitos:
    pip install pandas reportlab openpyxl PySide6

Ejecución:
    py gui_reportes.py
"""

import os
import sys
import datetime as dt
import traceback

import pandas as pd

# UI (PySide6)
from PySide6 import QtCore, QtGui, QtWidgets

# ReportLab
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm

APP_TITLE = "Reportes Presupuestales - PDF/Excel (Notas de certificación + Certificado de compromiso)"
DEFAULT_OUTPUT_BASENAME = "Reporte_Presupuestal"

# Mapeos de columnas (compatibles con main.py)
MAP_MPP18 = {
    "monto": "monto_certificado",
    # glosa en main.py fue renombrado a detalle_gasto; aquí soportaremos ambos nombres
}

MAP_ADM16 = {
    "monto_comp_anual": "compromiso",
    "monto_devengado": "devengado",
    "monto_girado": "girado",
}

MERGE_KEYS = ["ano_eje", "certificado"]


# ==========================
# Utilitarios de datos
# ==========================

def coalesce_duplicate_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Si existen columnas duplicadas, combina sus valores (primero no nulo) y deja solo una columna.
    Esto evita que df["col"] devuelva un DataFrame cuando hay duplicados.
    """
    # Identificar nombres duplicados
    dup_names = df.columns[df.columns.duplicated()].unique()
    for name in dup_names:
        # Todas las columnas con ese nombre
        same = df.loc[:, df.columns == name]
        # Tomar la primera columna como base y combinar con el resto (primer no nulo)
        base = same.iloc[:, 0]
        for i in range(1, same.shape[1]):
            base = base.combine_first(same.iloc[:, i])
        # Eliminar duplicados excepto la primera ocurrencia
        df = df.drop(columns=same.columns[1:])
        # Reasignar la columna combinada
        df[name] = base
    return df


def read_inputs(mpp18_path: str, adm16_path: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    mpp18 = pd.read_excel(mpp18_path, dtype={'fuente_financ': str})
    # Preservar columna original 'monto' antes del renombrado
    if 'monto' in mpp18.columns:
        mpp18['monto_mpp18'] = mpp18['monto']
    adm16 = pd.read_excel(adm16_path)
    # Renombrado de columnas base
    mpp18 = mpp18.rename(columns=MAP_MPP18)
    adm16 = adm16.rename(columns=MAP_ADM16)
    # Fusionar columnas duplicadas si las hubiera
    mpp18 = coalesce_duplicate_columns(mpp18)
    adm16 = coalesce_duplicate_columns(adm16)
    return mpp18, adm16


def normalize_str(x) -> str:
    try:
        s = str(x).strip()
    except Exception:
        return ""
    if not s:
        return ""
    if s.lower() in {"nan", "none", "null"}:
        return ""
    if "." in s:
        try:
            value = float(s)
        except Exception:
            return s
        if value.is_integer():
            return str(int(value))
    return s


def sort_key_numeric(value) -> tuple[int, float | str]:
    """Ordena como numérico cuando sea posible; de lo contrario, usa el valor texto."""
    s = normalize_str(value)
    if s == "":
        return (2, "")
    try:
        return (0, int(s))
    except ValueError:
        try:
            return (1, float(s))
        except ValueError:
            return (2, s.lower())


def to_numeric_safe(obj) -> pd.Series:
    """Convierte a numérico de forma segura aceptando Series o DataFrame (toma la primera columna).
    Devuelve una Series numérica sin NaNs (rellena con 0).
    """
    if isinstance(obj, pd.DataFrame):
        series = obj.iloc[:, 0]
    else:
        series = obj
    return pd.to_numeric(series, errors="coerce").fillna(0)


def apply_filters(mpp18: pd.DataFrame, adm16: pd.DataFrame, filtros: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica filtros opcionales a los DataFrames.
    Filtros soportados: ano_eje, certificado, expediente
    """
    df_m = mpp18.copy()
    df_a = adm16.copy()

    # Normalización ligera de columnas relevantes a str para filtrar
    for col in ["ano_eje", "certificado", "expediente"]:
        if col in df_m.columns:
            df_m[col] = df_m[col].apply(normalize_str)
        if col in df_a.columns:
            df_a[col] = df_a[col].apply(normalize_str)

    # año
    ano = filtros.get("ano_eje")
    if ano not in (None, ""):
        ano_s = normalize_str(ano)
        if "ano_eje" in df_m.columns:
            df_m = df_m[df_m["ano_eje"] == ano_s]
        if "ano_eje" in df_a.columns:
            df_a = df_a[df_a["ano_eje"] == ano_s]

    # certificado
    cert = filtros.get("certificado")
    if cert not in (None, ""):
        cert_s = normalize_str(cert)
        if "certificado" in df_m.columns:
            df_m = df_m[df_m["certificado"] == cert_s]
        if "certificado" in df_a.columns:
            df_a = df_a[df_a["certificado"] == cert_s]

    # expediente (aplica típicamente a ADM16)
    exp = filtros.get("expediente")
    if exp not in (None, "") and "expediente" in df_a.columns:
        exp_s = normalize_str(exp)
        if exp_s.endswith(".0"):
            exp_s = exp_s[:-2] or exp_s
        df_a = df_a[df_a["expediente"] == exp_s]

    return df_m, df_a


# ==========================
# Generación de PDF
# ==========================

def format_money(v) -> str:
    try:
        return f"{float(v):,.2f}"
    except Exception:
        return "0.00"


def generar_pdf(mpp18: pd.DataFrame, adm16: pd.DataFrame, filtros: dict, output_path: str) -> None:
    """Genera un PDF con una tabla unificada y el orden exacto de columnas solicitado.

    Columnas (en orden):
      1. N° de certificado
      2. Expediente
      3. Glosa
      4. Certificacion
      5. C. Anual
      6. Devengado
      7. Saldo
    """
    # Preparar estilos
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="Small", fontSize=9, leading=11))
    styles.add(ParagraphStyle(name="HeaderTitle", fontSize=14, leading=16, alignment=1, textColor=colors.HexColor('#0A3D62')))
    styles.add(ParagraphStyle(name="HeaderSub", fontSize=9, leading=11, alignment=1, textColor=colors.HexColor('#0A3D62')))
    styles.add(ParagraphStyle(name="SectionTitle", fontSize=12, leading=14, spaceAfter=6))

    doc = SimpleDocTemplate(output_path, pagesize=landscape(A4), leftMargin=14*mm, rightMargin=14*mm, topMargin=12*mm, bottomMargin=12*mm)
    elements = []

    # Header tipo "NOTA"
    certificado_text = normalize_str(filtros.get("certificado")) or "VARIOS"
    now = dt.datetime.now()

    # Barra de encabezado azul oscuro
    header_data = [[
        Paragraph("<b>CERTIFICACIÓN DE CRÉDITO PRESUPUESTARIO</b>", styles["HeaderTitle"]),
    ]]
    header_table = Table(header_data, colWidths=[doc.width])
    header_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F1FA')),
        ('BOX', (0,0), (-1,-1), 0.5, colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ('TOPPADDING', (0,0), (-1,-1), 6),
    ]))
    elements.append(header_table)

    # Subtítulo
    subtitle = Table([[Paragraph("(EN SOLES)", styles['HeaderSub'])]], colWidths=[doc.width])
    subtitle.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#E8F1FA')),
        ('LEFTPADDING', (0,0), (-1,-1), 0),
        ('RIGHTPADDING', (0,0), (-1,-1), 0),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
        ('TOPPADDING', (0,0), (-1,-1), 0),
    ]))
    elements.append(subtitle)
    elements.append(Spacer(1, 6))

    # Bloque con metadatos (Nota Nº, Fecha, Hora, Página)
    meta_data = [
        ["Nota Nº", certificado_text, "Fecha", now.strftime('%d/%m/%Y'), "Hora", now.strftime('%H:%M:%S'), "Pág.", "1 de 1"],
    ]
    meta_tbl = Table(meta_data, colWidths=[18*mm, 35*mm, 14*mm, 24*mm, 12*mm, 20*mm, 10*mm, 20*mm])
    meta_tbl.setStyle(TableStyle([
        ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica'),
        ('BACKGROUND', (0,0), (-1,-1), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
    ]))
    elements.append(meta_tbl)
    elements.append(Spacer(1, 6))

    # Sección UNIFICADA con el orden de columnas solicitado
    elements.append(Paragraph("Detalle (Certificado + Ejecución)", styles['SectionTitle']))

    # Filtros aplicados (mostrados fuera de la tabla)
    filt_clean = {k: normalize_str(v) for k, v in (filtros or {}).items() if v not in (None, "")}
    if filt_clean:
        filts_text = " | ".join(f"{k}: {v}" for k, v in filt_clean.items())
    else:
        filts_text = "Sin filtros (todos los datos)"
    elements.append(Paragraph(f"<i>Filtros aplicados:</i> {filts_text}", styles['Small']))
    elements.append(Spacer(1, 4))

    # Determinar columna de glosa y fuente de financiamiento
    glosa_col = 'detalle_gasto' if 'detalle_gasto' in mpp18.columns else ('glosa' if 'glosa' in mpp18.columns else None)
    fuente_col = 'fuente_financ' if 'fuente_financ' in mpp18.columns else None

    # Conversión numérica segura
    if 'monto_certificado' in mpp18.columns:
        mpp18['monto_certificado'] = to_numeric_safe(mpp18['monto_certificado'])  # type: ignore[index]
    if 'monto_mpp18' in mpp18.columns:
        mpp18['monto_mpp18'] = to_numeric_safe(mpp18['monto_mpp18'])  # type: ignore[index]
    if 'compromiso' in adm16.columns:
        adm16['compromiso'] = to_numeric_safe(adm16['compromiso'])  # type: ignore[index]
    if 'devengado' in adm16.columns:
        adm16['devengado'] = to_numeric_safe(adm16['devengado'])  # type: ignore[index]
    if 'girado' in adm16.columns:
        adm16['girado'] = to_numeric_safe(adm16['girado'])  # type: ignore[index]

    # Normalizar claves relevantes
    for df in (mpp18, adm16):
        if 'certificado' in df.columns:
            df['certificado'] = df['certificado'].apply(normalize_str)
        if 'expediente' in df.columns:
            df['expediente'] = df['expediente'].apply(normalize_str)

    # Mapas agregados por certificado para certificación y anulación
    cert_info: dict[str, dict] = {}
    if 'certificado' in mpp18.columns:
        for cert_val, g in mpp18.groupby('certificado'):
            if 'monto_certificado' in g.columns:
                if 'ind_anulacion' in g.columns:
                    mask_anul = g['ind_anulacion'].astype(str).str.upper().eq('S')
                    total_anul = float(g.loc[mask_anul, 'monto_certificado'].sum())
                    total_cert = float(g.loc[~mask_anul, 'monto_certificado'].sum())
                else:
                    total_anul = 0.0
                    total_cert = float(g['monto_certificado'].sum())
            else:
                total_anul = 0.0
                total_cert = 0.0

            glosa_val = ''
            if glosa_col and glosa_col in g.columns:
                # primera glosa no vacía
                vals = [normalize_str(v) for v in g[glosa_col].tolist()]
                glosa_val = next((v for v in vals if v), '')
            
            fuente_val = ''
            if fuente_col and fuente_col in g.columns:
                # Unir todas las fuentes de financiamiento únicas, sin duplicados y ordenadas
                vals_fte = [normalize_str(v) for v in g[fuente_col].unique().tolist() if v]
                fuente_val = ", ".join(sorted(vals_fte))

            total_monto = float(g['monto_mpp18'].sum()) if 'monto_mpp18' in g.columns else total_cert
            
            # Almacenar información de fuentes y sus montos para el mapeo
            fuentes_map = {}
            if fuente_col and 'monto_certificado' in g.columns and 'monto_certificado' in adm16.columns:
                # Agrupar por fuente y sumar montos certificados
                fuentes_data = g.groupby(fuente_col)['monto_certificado'].sum().reset_index()
                for _, row in fuentes_data.iterrows():
                    fuente = normalize_str(row[fuente_col])
                    if fuente:
                        fuentes_map[fuente] = row['monto_certificado']
            # Almacenar información de fuentes y sus montos para el mapeo
            fuentes_map = {}
            if fuente_col and 'monto_certificado' in df_m.columns and 'monto_certificado' in df_a.columns:
                # Agrupar por fuente y sumar montos certificados
                fuentes_data = g.groupby(fuente_col)['monto_certificado'].sum().reset_index()
                for _, row in fuentes_data.iterrows():
                    fuente = normalize_str(row[fuente_col])
                    if fuente:
                        fuentes_map[fuente] = row['monto_certificado']

            cert_info[normalize_str(cert_val)] = {
                'certificacion': total_cert,
                'anulacion': total_anul,
                'glosa': glosa_val,
                'fuente_financ': fuente_val, # Múltiples fuentes para la cabecera
                'fuentes_map': fuentes_map, # Mapa detallado para la asignación
                'monto': total_monto,
            }

    # Agregar certificados presentes en ADM16 aunque no esten en MPP18
    if 'certificado' in adm16.columns:
        for cert_val in adm16['certificado'].dropna().unique().tolist():
            key = normalize_str(cert_val)
            cert_info.setdefault(key, {'certificacion': 0.0, 'anulacion': 0.0, 'glosa': '', 'fuentes_map': {}})

    # Registrar filas de ADM16 por certificado, conservando duplicados
    adm_rows_by_cert: dict[str, list[dict[str, object]]] = {}
    if 'certificado' in adm16.columns:
        adm16_iter = adm16.reset_index(drop=True)
        for idx, row in adm16_iter.iterrows():
            cert_key = normalize_str(row.get('certificado'))
            if not cert_key:
                continue
            rec: dict[str, object] = {
                '_idx': idx,
                'expediente': normalize_str(row.get('expediente')),
                'compromiso': row.get('compromiso', 0.0),
                'devengado': row.get('devengado', 0.0),
                'girado': row.get('girado', 0.0),
            }
            for seq_col in ('secuencia_adm16', 'secuencia', 'correlativo'):
                if seq_col in adm16_iter.columns:
                    rec[seq_col] = normalize_str(row.get(seq_col))
                    break
            adm_rows_by_cert.setdefault(cert_key, []).append(rec)


    # Preparar cabecera y datos con el orden solicitado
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

    data = [headers]

    summary_rows = [
        [
            Paragraph('<b>Certificado</b>', styles['Small']),
            Paragraph('<b>Glosa</b>', styles['Small']),
            Paragraph('<b>Monto certificado</b>', styles['Small']),
            Paragraph('<b>Devengado total</b>', styles['Small']),
            Paragraph('<b>Saldo</b>', styles['Small']),
        ]
    ]

    # Determinar el conjunto de certificados y expedientes para construir filas
    cert_sources = set(cert_info.keys()) | set(adm_rows_by_cert.keys())
    all_certs = sorted([c for c in cert_sources if c], key=sort_key_numeric)
    if not all_certs and cert_sources:
        all_certs = ['']
    if not all_certs and 'certificado' in adm16.columns:
        all_certs = [normalize_str(v) for v in adm16['certificado'].dropna().unique().tolist()]

    def as_float(value: object) -> float:
        if value is None:
            return 0.0
        try:
            if pd.isna(value):  # type: ignore[arg-type]
                return 0.0
        except TypeError:
            pass
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0


    # Si no hay datos, informar
    if not all_certs:
        elements.append(Paragraph('Sin datos para mostrar con los filtros aplicados.', styles['Small']))
    else:
        for cert in all_certs:
            cert_row_info = cert_info.get(cert, {'certificacion': 0.0, 'anulacion': 0.0, 'glosa': '', 'monto': 0.0})
            cert_total = cert_row_info['certificacion']
            glosa_val = cert_row_info['glosa']
            fuente_val = normalize_str(cert_row_info.get('fuente_financ', ''))
            fuentes_map = cert_row_info.get('fuentes_map', {})
            
            # Asignar fuente de financiamiento a cada fila de ADM16 basado en el monto
            rows = adm_rows_by_cert.get(cert, [])
            if rows and fuentes_map:
                # Crear un mapeo del monto_certificado del ADM16 a la fuente del MPP18
                # Buscamos el monto_certificado correspondiente en ADM16 para cada suma de fuente en MPP18
                for r in rows:
                    r['fuente_financ_asignada'] = '' # Columna temporal
                
                monto_cert_adm_col = 'monto_certificado'
                if monto_cert_adm_col in adm16.columns:
                    for fuente, monto_mpp in fuentes_map.items():
                        # Buscar filas en ADM16 que coincidan con el monto y aún no tengan fuente asignada
                        for r in rows:
                            monto_adm_val = adm16.loc[r['_idx'], monto_cert_adm_col] if r['_idx'] < len(adm16) else 0
                            if not r.get('fuente_financ_asignada') and monto_adm_val and abs(float(monto_adm_val) - monto_mpp) < 0.01:
                                r['fuente_financ_asignada'] = fuente

            if rows:
                rows.sort(
                    key=lambda r: (
                        sort_key_numeric(r.get('expediente')),
                        sort_key_numeric(r.get('secuencia_adm16') or r.get('secuencia') or r.get('correlativo') or ''),
                        r.get('_idx', 0),
                    )
                )

            if not rows:
                cert_display = normalize_str(cert)
                glosa_display = normalize_str(glosa_val)
                cert_total_display = format_money(cert_total)
                row = [
                    Paragraph(cert_display, styles['Small']),
                    Paragraph(fuente_val, styles['Small']),
                    Paragraph('', styles['Small']),
                    Paragraph(glosa_display, styles['Small']),
                    Paragraph(cert_total_display, styles['Small']),
                    Paragraph(format_money(0.0), styles['Small']),
                    Paragraph(format_money(0.0), styles['Small']),
                    Paragraph(format_money(0.0), styles['Small']),
                    Paragraph(format_money(cert_total), styles['Small']),
                ]
                data.append(row)

                saldo_total = cert_total
                summary_rows.append([
                    Paragraph(cert_display, styles['Small']),
                    Paragraph(glosa_display, styles['Small']),
                    Paragraph(cert_total_display, styles['Small']),
                    Paragraph(format_money(0.0), styles['Small']),
                    Paragraph(format_money(saldo_total), styles['Small']),
                ])
                continue

            first_row_for_cert = True
            running_dev = 0.0
            for rec in rows:
                exp_display = normalize_str(rec.get('expediente'))
                if exp_display.endswith('.0'):
                    exp_display = exp_display[:-2] or exp_display
                
                # Usar la fuente asignada si existe, si no, la general (para la primera fila)
                fuente_asignada = rec.get('fuente_financ_asignada', '')
                fuente_display = fuente_asignada if fuente_asignada else (normalize_str(fuente_val) if first_row_for_cert else '')
                
                comp = as_float(rec.get('compromiso'))
                dev = as_float(rec.get('devengado'))
                gir = as_float(rec.get('girado'))
                running_dev += dev
                saldo = cert_total - running_dev
                if abs(saldo) < 0.005:
                    saldo = 0.0
                cert_display = normalize_str(cert) if first_row_for_cert else ''
                glosa_display = normalize_str(glosa_val) if first_row_for_cert else ''
                cert_total_display = format_money(cert_total) if first_row_for_cert else ''
                row = [
                    Paragraph(cert_display, styles['Small']),
                    Paragraph(fuente_display, styles['Small']),
                    Paragraph(exp_display, styles['Small']),
                    Paragraph(glosa_display, styles['Small']),
                    Paragraph(cert_total_display, styles['Small']),
                    Paragraph(format_money(comp), styles['Small']),
                    Paragraph(format_money(dev), styles['Small']),
                    Paragraph(format_money(gir), styles['Small']),
                    Paragraph(format_money(saldo), styles['Small']),
                ]
                data.append(row)
                first_row_for_cert = False

            dev_total = running_dev
            saldo_total = cert_total - dev_total
            if abs(saldo_total) < 0.005:
                saldo_total = 0.0
            summary_rows.append([
                Paragraph(normalize_str(cert), styles['Small']),
                Paragraph(normalize_str(glosa_val), styles['Small']),
                Paragraph(format_money(cert_total), styles['Small']),
                Paragraph(format_money(dev_total), styles['Small']),
                Paragraph(format_money(saldo_total), styles['Small']),
            ])

        # Ajuste de anchos para página horizontal (landscape)
        num_w = 20*mm
        cert_w = 22*mm
        fuente_w = 26*mm
        exp_w = 26*mm
        other_total = cert_w + fuente_w + exp_w + (5 * num_w)
        glosa_w = max(50*mm, doc.width - other_total)
        col_widths = [cert_w, fuente_w, exp_w, glosa_w, num_w, num_w, num_w, num_w, num_w]
        tabla = Table(data, repeatRows=1, colWidths=col_widths)

        tbl_style_cmds = [
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#E8F1FA')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0A3D62')),
            ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 2),
            ('RIGHTPADDING', (0,0), (-1,-1), 2),
            ('ALIGN', (0,0), (3,-1), 'LEFT'),
            ('ALIGN', (4,1), (8,-1), 'RIGHT'),
            # Centrar header al final para no ser sobreescrito por otras alineaciones
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ]
        tabla.setStyle(TableStyle(tbl_style_cmds))
        elements.append(tabla)

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Detalle total", styles['SectionTitle']))
        summary_cert_w = 22*mm
        summary_money_w = 28*mm
        summary_glosa_w = max(60*mm, doc.width - (summary_cert_w + 3 * summary_money_w))
        summary_table = Table(summary_rows, repeatRows=1, colWidths=[summary_cert_w, summary_glosa_w, summary_money_w, summary_money_w, summary_money_w])
        summary_style_cmds = [
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#AFC8F7')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#0A3D62')),
            ('GRID', (0,0), (-1,-1), 0.25, colors.grey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('LEFTPADDING', (0,0), (-1,-1), 2),
            ('RIGHTPADDING', (0,0), (-1,-1), 2),
            ('ALIGN', (0,0), (1,-1), 'LEFT'),
            ('ALIGN', (2,1), (-1,-1), 'RIGHT'),
            ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ]
        summary_table.setStyle(TableStyle(summary_style_cmds))
        elements.append(summary_table)

    # Pie de página
    elements.append(Spacer(1, 8))
    elements.append(Paragraph(
        "<i>Generado automáticamente por el Sistema de Reportes Presupuestales</i>",
        styles['Small']
    ))

    # Construcción
    doc.build(elements)


# ==========================
# GUI (Qt / PySide6)
# ==========================

# Funciones auxiliares para exportación a Excel

def construir_df_unificado(mpp18: pd.DataFrame, adm16: pd.DataFrame, filtros: dict) -> pd.DataFrame:
    """Construye el DataFrame unificado (detalle) con el mismo orden/criterio que el PDF."""
    df_m, df_a = apply_filters(mpp18, adm16, filtros)

    glosa_col = 'detalle_gasto' if 'detalle_gasto' in df_m.columns else ('glosa' if 'glosa' in df_m.columns else None)
    fuente_col = 'fuente_financ' if 'fuente_financ' in df_m.columns else None

    if 'monto_certificado' in df_m.columns:
        df_m['monto_certificado'] = to_numeric_safe(df_m['monto_certificado'])  # type: ignore[index]
    if 'monto_mpp18' in df_m.columns:
        df_m['monto_mpp18'] = to_numeric_safe(df_m['monto_mpp18'])  # type: ignore[index]
    if 'compromiso' in df_a.columns:
        df_a['compromiso'] = to_numeric_safe(df_a['compromiso'])  # type: ignore[index]
    if 'devengado' in df_a.columns:
        df_a['devengado'] = to_numeric_safe(df_a['devengado'])  # type: ignore[index]
    if 'girado' in df_a.columns:
        df_a['girado'] = to_numeric_safe(df_a['girado'])  # type: ignore[index]

    for df in (df_m, df_a):
        if 'certificado' in df.columns:
            df['certificado'] = df['certificado'].apply(normalize_str)
        if 'expediente' in df.columns:
            df['expediente'] = df['expediente'].apply(normalize_str)

    cert_info: dict[str, dict] = {}
    if 'certificado' in df_m.columns:
        for cert_val, g in df_m.groupby('certificado'):
            if 'monto_certificado' in g.columns:
                if 'ind_anulacion' in g.columns:
                    mask_anul = g['ind_anulacion'].astype(str).str.upper().eq('S')
                    total_cert = float(g.loc[~mask_anul, 'monto_certificado'].sum())
                else:
                    total_cert = float(g['monto_certificado'].sum())
            else:
                total_cert = 0.0

            glosa_val = ''
            if glosa_col and glosa_col in g.columns:
                vals = [normalize_str(v) for v in g[glosa_col].tolist()]
                glosa_val = next((v for v in vals if v), '')

            fuente_val = ''
            if fuente_col and fuente_col in g.columns:
                vals_fte = [normalize_str(v) for v in g[fuente_col].unique().tolist() if v]
                fuente_val = ", ".join(sorted(vals_fte))

            total_monto = float(g['monto_mpp18'].sum()) if 'monto_mpp18' in g.columns else total_cert
            
            fuentes_map = {}
            if fuente_col and 'monto_certificado' in g.columns:
                fuentes_data = g.groupby(fuente_col)['monto_certificado'].sum().reset_index()
                for _, row in fuentes_data.iterrows():
                    fuente = normalize_str(row[fuente_col])
                    if fuente:
                        fuentes_map[fuente] = row['monto_certificado']
            
            cert_info[normalize_str(cert_val)] = {
                'certificacion': total_cert,
                'glosa': glosa_val,
                'fuente_financ': fuente_val,
                'fuentes_map': fuentes_map,
                'monto': total_monto,
            }

    if 'certificado' in df_a.columns:
        for cert_val in df_a['certificado'].dropna().unique().tolist():
            key = normalize_str(cert_val)
            cert_info.setdefault(key, {'certificacion': 0.0, 'glosa': '', 'fuentes_map': {}})

    adm_rows_by_cert: dict[str, list[dict[str, object]]] = {}
    if 'certificado' in df_a.columns:
        df_a_iter = df_a.reset_index(drop=True)
        for idx, row in df_a_iter.iterrows():
            cert_key = normalize_str(row.get('certificado'))
            if not cert_key:
                continue
            rec: dict[str, object] = {
                '_idx': idx,
                'expediente': normalize_str(row.get('expediente')),
                'compromiso': row.get('compromiso', 0.0),
                'devengado': row.get('devengado', 0.0),
                'girado': row.get('girado', 0.0),
            }
            for seq_col in ('secuencia_adm16', 'secuencia', 'correlativo'):
                if seq_col in df_a_iter.columns:
                    rec[seq_col] = normalize_str(row.get(seq_col))
                    break
            adm_rows_by_cert.setdefault(cert_key, []).append(rec)

    def as_float(value: object) -> float:
        if value is None:
            return 0.0
        try:
            if pd.isna(value):  # type: ignore[arg-type]
                return 0.0
        except TypeError:
            pass
        try:
            return float(value)
        except (TypeError, ValueError):
            return 0.0

    records: list[dict[str, object]] = []
    cert_sources = set(cert_info.keys()) | set(adm_rows_by_cert.keys())
    all_certs = sorted([c for c in cert_sources if c], key=sort_key_numeric)
    if not all_certs and cert_sources:
        all_certs = ['']
    if not all_certs and 'certificado' in df_a.columns:
        all_certs = [normalize_str(v) for v in df_a['certificado'].dropna().unique().tolist()]

    for cert in all_certs:
        info = cert_info.get(cert, {'certificacion': 0.0, 'glosa': '', 'monto': 0.0})
        cert_total = float(info.get('certificacion') or 0.0)
        glosa_val = normalize_str(info.get('glosa'))
        fuente_val = normalize_str(info.get('fuente_financ'))
        fuentes_map = info.get('fuentes_map', {})
        
        rows = adm_rows_by_cert.get(cert, [])
        if rows and fuentes_map:
            for r in rows:
                r['fuente_financ_asignada'] = ''
            
            monto_cert_adm_col = 'monto_certificado'
            if monto_cert_adm_col in df_a.columns:
                for fuente, monto_mpp in fuentes_map.items():
                    for r in rows:
                        monto_adm_val = df_a.loc[r['_idx'], monto_cert_adm_col] if r['_idx'] < len(df_a) else 0
                        if not r.get('fuente_financ_asignada') and monto_adm_val and abs(float(monto_adm_val) - monto_mpp) < 0.01:
                            r['fuente_financ_asignada'] = fuente
        
        if rows:
            rows.sort(
                key=lambda r: (
                    sort_key_numeric(r.get('expediente')),
                    sort_key_numeric(r.get('secuencia_adm16') or r.get('secuencia') or r.get('correlativo') or ''),
                    r.get('_idx', 0),
                )
            )
        if not rows:
            records.append({
                'certificado': normalize_str(cert),
                'fuente_financ': fuente_val,
                'expediente': '',
                'glosa': glosa_val,
                'monto_certificado': cert_total,
                'compromiso': 0.0,
                'devengado': 0.0,
                'girado': 0.0,
                'saldo': cert_total,
            })
            continue

        running_dev = 0.0
        first = True
        for rec in rows:
            exp_display = normalize_str(rec.get('expediente'))
            if exp_display.endswith('.0'):
                exp_display = exp_display[:-2] or exp_display
            comp = as_float(rec.get('compromiso'))
            dev = as_float(rec.get('devengado'))
            gir = as_float(rec.get('girado'))
            running_dev += dev
            saldo = cert_total - running_dev
            if abs(saldo) < 0.005:
                saldo = 0.0
            fuente_asignada = rec.get('fuente_financ_asignada', '')
            fuente_display = fuente_asignada if fuente_asignada else (fuente_val if first else '')
            
            records.append({
                'certificado': normalize_str(cert) if first else '',
                'fuente_financ': fuente_display,
                'expediente': exp_display,
                'glosa': glosa_val if first else '',
                'monto_certificado': cert_total if first else '',
                'compromiso': comp,
                'devengado': dev,
                'girado': gir,
                'saldo': saldo,
            })
            first = False

    df_unificado = pd.DataFrame.from_records(records, columns=[
        'certificado', 'fuente_financ', 'expediente', 'glosa', 'monto_certificado', 'compromiso', 'devengado', 'girado', 'saldo'
    ])
    return df_unificado

class LogTextEdit(QtWidgets.QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setReadOnly(True)
        self.setMinimumHeight(120)
        self.setObjectName("logText")

    def log(self, text: str):
        self.append(text)
        self.verticalScrollBar().setValue(self.verticalScrollBar().maximum())


class FileField(QtWidgets.QWidget):
    pathChanged = QtCore.Signal(str)

    def __init__(self, label: str, mode: str = "file", filter_str: str = "", parent=None):
        super().__init__(parent)
        self.mode = mode  # 'file' or 'dir'
        lay = QtWidgets.QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.lbl = QtWidgets.QLabel(label)
        self.edit = QtWidgets.QLineEdit()
        self.btn = QtWidgets.QToolButton()
        self.btn.setText("...")
        self.btn.clicked.connect(self.on_browse)
        lay.addWidget(self.lbl)
        lay.addWidget(self.edit, 1)
        lay.addWidget(self.btn)
        self.filter_str = filter_str
        self.edit.textChanged.connect(self.pathChanged.emit)

    def setText(self, text: str):
        self.edit.setText(text)

    def text(self) -> str:
        return self.edit.text().strip()

    def on_browse(self):
        if self.mode == "file":
            path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "Seleccionar archivo", "", self.filter_str)
        else:
            path = QtWidgets.QFileDialog.getExistingDirectory(self, "Seleccionar carpeta")
        if path:
            self.setText(path)


class PreviewTableModel(QtCore.QAbstractTableModel):
    def __init__(self, df: pd.DataFrame | None = None, parent=None):
        super().__init__(parent)
        self.df = df if df is not None else pd.DataFrame()

    def rowCount(self, parent=QtCore.QModelIndex()):
        return 0 if self.df is None else min(len(self.df), 1000)

    def columnCount(self, parent=QtCore.QModelIndex()):
        return 0 if self.df is None else len(self.df.columns)

    def data(self, index, role=QtCore.Qt.DisplayRole):
        if not index.isValid() or self.df is None:
            return None
        if role == QtCore.Qt.DisplayRole:
            val = self.df.iloc[index.row(), index.column()]
            return str(val)
        return None

    def headerData(self, section, orientation, role=QtCore.Qt.DisplayRole):
        if role != QtCore.Qt.DisplayRole or self.df is None:
            return None
        if orientation == QtCore.Qt.Horizontal:
            return str(self.df.columns[section])
        return str(section + 1)

    def setFrame(self, df: pd.DataFrame | None):
        self.beginResetModel()
        self.df = df if df is not None else pd.DataFrame()
        self.endResetModel()


class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_TITLE)
        self.resize(1080, 700)
        self.setWindowIcon(QtGui.QIcon())

        # Central splitter: left form + right preview
        splitter = QtWidgets.QSplitter()
        splitter.setOrientation(QtCore.Qt.Horizontal)
        self.setCentralWidget(splitter)

        # Left panel (inputs + filters + output)
        left_widget = QtWidgets.QWidget()
        left_lay = QtWidgets.QVBoxLayout(left_widget)
        left_lay.setContentsMargins(8, 8, 8, 8)
        left_lay.setSpacing(8)

        group_files = QtWidgets.QGroupBox("Archivos de entrada")
        gf_lay = QtWidgets.QFormLayout(group_files)
        gf_lay.setLabelAlignment(QtCore.Qt.AlignLeft)

        self.ff_mpp18 = FileField("Notas de certificación (MPP18):", mode="file", filter_str="Excel (*.xlsx *.xls);;Todos (*.*)")
        self.ff_adm16 = FileField("Certificado de compromiso (ADM16):", mode="file", filter_str="Excel (*.xlsx *.xls);;Todos (*.*)")
        gf_lay.addRow(self.ff_mpp18)
        gf_lay.addRow(self.ff_adm16)

        group_filters = QtWidgets.QGroupBox("Filtros (opcionales)")
        grid = QtWidgets.QGridLayout(group_filters)
        self.in_ano = QtWidgets.QLineEdit(); self.in_ano.setPlaceholderText("ano_eje")
        self.in_cert = QtWidgets.QLineEdit(); self.in_cert.setPlaceholderText("certificado")
        self.in_exp = QtWidgets.QLineEdit(); self.in_exp.setPlaceholderText("expediente")
        grid.addWidget(QtWidgets.QLabel("Año (ano_eje):"), 0, 0)
        grid.addWidget(self.in_ano, 0, 1)
        grid.addWidget(QtWidgets.QLabel("Certificado:"), 0, 2)
        grid.addWidget(self.in_cert, 0, 3)
        grid.addWidget(QtWidgets.QLabel("Expediente:"), 1, 0)
        grid.addWidget(self.in_exp, 1, 1)

        group_out = QtWidgets.QGroupBox("Salida")
        go_lay = QtWidgets.QFormLayout(group_out)
        self.ff_outdir = FileField("Carpeta de salida:", mode="dir")
        self.in_basename = QtWidgets.QLineEdit(DEFAULT_OUTPUT_BASENAME)
        go_lay.addRow(self.ff_outdir)
        go_lay.addRow("Nombre de archivo (sin extensión):", self.in_basename)

        left_lay.addWidget(group_files)
        left_lay.addWidget(group_filters)
        left_lay.addWidget(group_out)

        btns = QtWidgets.QHBoxLayout()
        self.btn_generate = QtWidgets.QPushButton("Generar Reporte PDF")
        self.btn_export_excel = QtWidgets.QPushButton("Exportar a Excel")
        self.btn_open_dir = QtWidgets.QPushButton("Abrir carpeta de salida")
        btns.addWidget(self.btn_generate)
        btns.addWidget(self.btn_export_excel)
        btns.addWidget(self.btn_open_dir)
        left_lay.addLayout(btns)

        left_lay.addStretch(1)

        # Right panel (preview)
        right_widget = QtWidgets.QWidget()
        right_lay = QtWidgets.QVBoxLayout(right_widget)
        right_lay.setContentsMargins(8, 8, 8, 8)

        self.tabs = QtWidgets.QTabWidget()
        self.tab_mpp18 = QtWidgets.QWidget(); self.tab_adm16 = QtWidgets.QWidget()
        self.tabs.addTab(self.tab_mpp18, "Preview Notas de certificación")
        self.tabs.addTab(self.tab_adm16, "Preview Certificado de compromiso")

        for tab in (self.tab_mpp18, self.tab_adm16):
            lay = QtWidgets.QVBoxLayout(tab)
            table = QtWidgets.QTableView()
            table.setSortingEnabled(True)
            table.horizontalHeader().setStretchLastSection(True)
            table.verticalHeader().setVisible(False)
            lay.addWidget(table)
        self.table_mpp18: QtWidgets.QTableView = self.tab_mpp18.findChild(QtWidgets.QTableView)
        self.table_adm16: QtWidgets.QTableView = self.tab_adm16.findChild(QtWidgets.QTableView)

        self.model_mpp18 = PreviewTableModel()
        self.model_adm16 = PreviewTableModel()
        self.table_mpp18.setModel(self.model_mpp18)
        self.table_adm16.setModel(self.model_adm16)

        right_lay.addWidget(self.tabs)

        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)

        # Bottom log/status
        self.log = LogTextEdit()
        dock = QtWidgets.QDockWidget("Estado")
        dock.setWidget(self.log)
        dock.setFeatures(QtWidgets.QDockWidget.DockWidgetFloatable | QtWidgets.QDockWidget.DockWidgetMovable)
        self.addDockWidget(QtCore.Qt.BottomDockWidgetArea, dock)

        # Toolbar & menu
        self._build_actions()
        self._build_menu_and_toolbar()

        # Defaults
        self.ff_outdir.setText(os.getcwd())

        # Signals
        self.btn_generate.clicked.connect(self.on_generate)
        self.btn_export_excel.clicked.connect(self.on_export_excel)
        self.btn_open_dir.clicked.connect(self.on_open_output_dir)
        self.ff_mpp18.edit.textChanged.connect(self.on_paths_changed)
        self.ff_adm16.edit.textChanged.connect(self.on_paths_changed)

    def _build_actions(self):
        self.act_open_mpp18 = QtGui.QAction("Abrir MPP18", self)
        self.act_open_mpp18.triggered.connect(self.ff_mpp18.on_browse)
        self.act_open_adm16 = QtGui.QAction("Abrir ADM16", self)
        self.act_open_adm16.triggered.connect(self.ff_adm16.on_browse)
        self.act_open_out = QtGui.QAction("Cambiar salida", self)
        self.act_open_out.triggered.connect(self.ff_outdir.on_browse)
        self.act_generate = QtGui.QAction("Generar PDF", self)
        self.act_generate.setShortcut("Ctrl+G")
        self.act_generate.triggered.connect(self.on_generate)
        self.act_export_excel = QtGui.QAction("Exportar a Excel", self)
        self.act_export_excel.setShortcut("Ctrl+E")
        self.act_export_excel.triggered.connect(self.on_export_excel)
        self.act_exit = QtGui.QAction("Salir", self)
        self.act_exit.setShortcut("Ctrl+Q")
        self.act_exit.triggered.connect(self.close)

    def _build_menu_and_toolbar(self):
        menubar = self.menuBar()
        m_file = menubar.addMenu("Archivo")
        m_file.addAction(self.act_open_mpp18)
        m_file.addAction(self.act_open_adm16)
        m_file.addSeparator()
        m_file.addAction(self.act_open_out)
        m_file.addSeparator()
        m_file.addAction(self.act_generate)
        m_file.addAction(self.act_export_excel)
        m_file.addSeparator()
        m_file.addAction(self.act_exit)

        toolbar = self.addToolBar("Main")
        toolbar.setMovable(False)
        for act in (self.act_open_mpp18, self.act_open_adm16, self.act_open_out, self.act_generate, self.act_export_excel):
            toolbar.addAction(act)

    def _log(self, text: str):
        self.log.log(text)

    def _read_frames(self) -> tuple[pd.DataFrame, pd.DataFrame]:
        mpp18_path = self.ff_mpp18.text()
        adm16_path = self.ff_adm16.text()
        if not mpp18_path or not os.path.isfile(mpp18_path):
            raise FileNotFoundError("Seleccione un archivo MPP18 válido.")
        if not adm16_path or not os.path.isfile(adm16_path):
            raise FileNotFoundError("Seleccione un archivo ADM16 válido.")
        self._log("Cargando datos...")
        mpp18, adm16 = read_inputs(mpp18_path, adm16_path)
        self._log(f"MPP18: {mpp18.shape} | ADM16: {adm16.shape}")
        return mpp18, adm16

    def on_paths_changed(self):
        # Preview small sample of each
        try:
            if self.ff_mpp18.text() and os.path.isfile(self.ff_mpp18.text()):
                mpp18, _ = read_inputs(self.ff_mpp18.text(), self.ff_adm16.text()) if (self.ff_adm16.text() and os.path.isfile(self.ff_adm16.text())) else (pd.read_excel(self.ff_mpp18.text()), None)
                self.model_mpp18.setFrame(mpp18.head(200) if isinstance(mpp18, pd.DataFrame) else None)
            if self.ff_adm16.text() and os.path.isfile(self.ff_adm16.text()):
                adm16 = pd.read_excel(self.ff_adm16.text())
                self.model_adm16.setFrame(adm16.head(200))
        except Exception as e:
            self._log(f"Aviso de preview: {e}")

    def _collect_filters(self) -> dict:
        return {
            "ano_eje": self.in_ano.text().strip(),
            "certificado": self.in_cert.text().strip(),
            "expediente": self.in_exp.text().strip(),
        }

    def on_open_output_dir(self):
        path = self.ff_outdir.text()
        if not path:
            QtWidgets.QMessageBox.information(self, APP_TITLE, "Seleccione una carpeta de salida.")
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(path)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                os.system(f'open "{path}"')
            else:
                os.system(f'xdg-open "{path}"')
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, APP_TITLE, f"No se pudo abrir la carpeta.\n{e}")

    def on_export_excel(self):
        try:
            mpp18, adm16 = self._read_frames()
            filtros = self._collect_filters()
            self._log("Aplicando filtros...")
            df_unif = construir_df_unificado(mpp18, adm16, filtros)
            self._log(f"Unificado: {df_unif.shape}")
            if df_unif.empty:
                QtWidgets.QMessageBox.information(self, APP_TITLE, "No hay datos tras aplicar los filtros. Ajuste los criterios e intente nuevamente.")
                return
            out_dir = self.ff_outdir.text().strip() or os.getcwd()
            os.makedirs(out_dir, exist_ok=True)
            basename = self.in_basename.text().strip() or DEFAULT_OUTPUT_BASENAME
            xlsx_path = os.path.join(out_dir, f"{basename}.xlsx")
            self._log(f"Exportando Excel: {xlsx_path}")
            with pd.ExcelWriter(xlsx_path, engine='openpyxl') as writer:
                detalle = df_unif.copy()
                # Completar valores repetidos para Excel (no dejar celdas vacías)
                for col in ['certificado', 'fuente_financ', 'glosa', 'monto_certificado']:
                    if col in detalle.columns:
                        detalle[col] = detalle[col].replace('', pd.NA).ffill()
                # Asegurar tipos numéricos en columnas monetarias
                for col in ['monto_certificado', 'compromiso', 'devengado', 'girado', 'saldo']:
                    if col in detalle.columns:
                        detalle[col] = pd.to_numeric(detalle[col], errors='coerce')
                detalle.to_excel(writer, sheet_name='Detalle', index=False)

                tmp = detalle.copy()
                tmp['cert_ref'] = tmp['certificado']
                tmp['cert_ref'] = tmp['cert_ref'].replace('', pd.NA).ffill()
                totales = tmp.groupby('cert_ref', dropna=True).agg(
                    fuente_financ=('fuente_financ', lambda s: next((v for v in s if str(v).strip()), '')),
                    glosa=('glosa', lambda s: next((v for v in s if str(v).strip()), '')),
                    monto_certificado=('monto_certificado', 'max'),
                    devengado=('devengado', 'sum'),
                ).reset_index().rename(columns={'cert_ref': 'certificado'})
                totales['saldo'] = (totales['monto_certificado'] - totales['devengado']).round(2)
                totales.to_excel(writer, sheet_name='Totales', index=False)
            self._log("Excel exportado correctamente.")
            if QtWidgets.QMessageBox.question(self, APP_TITLE, f"Excel generado:\n{xlsx_path}\n\n¿Desea abrir el archivo ahora?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) == QtWidgets.QMessageBox.Yes:
                try:
                    if sys.platform.startswith("win"):
                        os.startfile(xlsx_path)  # type: ignore[attr-defined]
                    elif sys.platform == "darwin":
                        os.system(f'open "{xlsx_path}"')
                    else:
                        os.system(f'xdg-open "{xlsx_path}"')
                except Exception as e:
                    QtWidgets.QMessageBox.critical(self, APP_TITLE, f"No se pudo abrir el archivo.\n{e}")
        except Exception as e:
            self._log("Error durante la exportación a Excel.")
            self._log(str(e))
            self._log(traceback.format_exc())
            QtWidgets.QMessageBox.critical(self, APP_TITLE, f"Ocurrió un error en la exportación:\n{e}")

    def on_generate(self):
        try:
            mpp18, adm16 = self._read_frames()
            filtros = self._collect_filters()
            self._log("Aplicando filtros...")
            df_m, df_a = apply_filters(mpp18, adm16, filtros)
            self._log(f"Filtrado MPP18: {df_m.shape} | Filtrado ADM16: {df_a.shape}")
            if df_m.empty and df_a.empty:
                QtWidgets.QMessageBox.information(self, APP_TITLE, "No hay datos tras aplicar los filtros. Ajuste los criterios e intente nuevamente.")
                return
            out_dir = self.ff_outdir.text().strip() or os.getcwd()
            os.makedirs(out_dir, exist_ok=True)
            basename = self.in_basename.text().strip() or DEFAULT_OUTPUT_BASENAME
            pdf_path = os.path.join(out_dir, f"{basename}.pdf")
            self._log(f"Generando PDF: {pdf_path}")
            generar_pdf(df_m, df_a, filtros, pdf_path)
            self._log("Reporte generado correctamente.")
            if QtWidgets.QMessageBox.question(self, APP_TITLE, f"Reporte generado:\n{pdf_path}\n\n¿Desea abrir el reporte ahora?", QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) == QtWidgets.QMessageBox.Yes:
                try:
                    if sys.platform.startswith("win"):
                        os.startfile(pdf_path)  # type: ignore[attr-defined]
                    elif sys.platform == "darwin":
                        os.system(f'open "{pdf_path}"')
                    else:
                        os.system(f'xdg-open "{pdf_path}"')
                except Exception as e:
                    QtWidgets.QMessageBox.critical(self, APP_TITLE, f"No se pudo abrir el reporte.\n{e}")
        except Exception as e:
            self._log("Error durante la generación.")
            self._log(str(e))
            self._log(traceback.format_exc())
            QtWidgets.QMessageBox.critical(self, APP_TITLE, f"Ocurrió un error:\n{e}")


def main() -> None:
    app = QtWidgets.QApplication(sys.argv)
    # Fusion style para una apariencia limpia y profesional
    app.setStyle("Fusion")
    pal = app.palette()
    pal.setColor(QtGui.QPalette.Highlight, QtGui.QColor("#0A84FF"))
    app.setPalette(pal)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
