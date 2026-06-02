#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generar imagen PNG del diseño del reporte PDF"""

from PIL import Image, ImageDraw, ImageFont

# Crear imagen
width, height = 1400, 1800
img = Image.new('RGB', (width, height), color='white')
draw = ImageDraw.Draw(img)

# Colores corporativos
DARK_BLUE = (10, 61, 98)
LIGHT_BLUE = (232, 241, 250)
ACCENT_BLUE = (25, 118, 210)
TEXT_DARK = (50, 50, 50)
TEXT_LIGHT = (200, 200, 200)
GREEN = (76, 175, 80)

# Intentar usar una fuente
try:
    title_font = ImageFont.truetype("arial.ttf", 32)
    heading_font = ImageFont.truetype("arial.ttf", 20)
    text_font = ImageFont.truetype("arial.ttf", 14)
    small_font = ImageFont.truetype("arial.ttf", 11)
except:
    title_font = heading_font = text_font = small_font = ImageFont.load_default()

y = 40

# TITULO PRINCIPAL
draw.rectangle([(0, 0), (width, 100)], fill=DARK_BLUE)
draw.text((width//2, 50), "INSERTA AQUI 7: DISEÑO DEL REPORTE PDF", 
          fill='white', font=title_font, anchor="mm")

y = 130

# SECCION 1: WIREFRAME
draw.rectangle([(30, y), (width-30, y+40)], fill=ACCENT_BLUE)
draw.text((50, y+20), "1. ESTRUCTURA DEL WIREFRAME", fill='white', font=heading_font, anchor="lm")
y += 60

# Boxes del wireframe
sections = [
    ("CABECERA", "Logo | Titulo | Fecha/Hora", DARK_BLUE, 0.15),
    ("METADATOS", "Nota N. | Fecha | Hora | Pagina", ACCENT_BLUE, 0.05),
    ("CUERPO", "Tabla Principal | 9 Columnas | Datos Dinamicos", LIGHT_BLUE, 0.70),
    ("RESUMEN", "Tabla Agregada | Por Certificado", ACCENT_BLUE, 0.07),
    ("PIE", "Credito Automatico | Metadatos", DARK_BLUE, 0.03),
]

for section_name, desc, color, percent in sections:
    section_h = int(300 * percent)
    # Dibujar caja
    draw.rectangle([(50, y), (width-50, y+section_h)], fill=color, outline=DARK_BLUE, width=2)
    # Texto
    text_color = 'white' if color in [DARK_BLUE, ACCENT_BLUE] else TEXT_DARK
    draw.text((70, y+10), section_name, fill=text_color, font=text_font, anchor="lm")
    draw.text((70, y+35), desc, fill=text_color, font=small_font, anchor="lm")
    y += section_h + 2

y += 30

# SECCION 2: ESPECIFICACIONES
draw.rectangle([(30, y), (width-30, y+40)], fill=ACCENT_BLUE)
draw.text((50, y+20), "2. ESPECIFICACIONES TECNICAS", fill='white', font=heading_font, anchor="lm")
y += 50

specs = [
    ("Orientacion", "Horizontal (Landscape A4)"),
    ("Tipografia", "Helvetica 9-11pt"),
    ("Color Corporativo", "Azul #0A3D62"),
    ("Margenes", "14mm (todos lados)"),
]

for spec_name, spec_value in specs:
    draw.rectangle([(50, y), (width-50, y+35)], fill=LIGHT_BLUE, outline=ACCENT_BLUE, width=1)
    draw.text((70, y+8), spec_name, fill=DARK_BLUE, font=text_font, anchor="lm")
    draw.text((70, y+22), spec_value, fill=TEXT_DARK, font=small_font, anchor="lm")
    y += 40

y += 20

# SECCION 3: LAS 9 COLUMNAS
draw.rectangle([(30, y), (width-30, y+40)], fill=ACCENT_BLUE)
draw.text((50, y+20), "3. LAS 9 COLUMNAS DE LA TABLA", fill='white', font=heading_font, anchor="lm")
y += 50

columns = [
    "1. No. Certificado",
    "2. Fuente Financ.",
    "3. Expediente",
    "4. Glosa",
    "5-9. Montos (Alineados RIGHT)",
]

for i, col in enumerate(columns):
    draw.rectangle([(50, y), (width-50, y+30)], fill=LIGHT_BLUE if i % 2 == 0 else ACCENT_BLUE, 
                   outline=DARK_BLUE, width=1)
    text_color = 'white' if i % 2 == 1 else TEXT_DARK
    draw.text((70, y+15), col, fill=text_color, font=text_font, anchor="lm")
    y += 32

y += 20

# SECCION 4: RETOS RESUELTOS
draw.rectangle([(30, y), (width-30, y+40)], fill=GREEN)
draw.text((50, y+20), "4. RETOS RESUELTOS (SEMANA 8)", fill='white', font=heading_font, anchor="lm")
y += 50

retos = [
    ("Alineacion de Columnas", "Columnas de texto: LEFT | Columnas numericas: RIGHT"),
    ("Salto Pagina Automatico", "repeatRows=1 | SimpleDocTemplate | Margenes dinamicos"),
]

for reto_name, reto_desc in retos:
    draw.rectangle([(50, y), (width-50, y+50)], fill=LIGHT_BLUE, outline=GREEN, width=2)
    draw.text((70, y+8), "CHK " + reto_name, fill=GREEN, font=text_font, anchor="lm")
    draw.text((70, y+30), reto_desc, fill=TEXT_DARK, font=small_font, anchor="lm")
    y += 55

y += 20

# SECCION 5: CARACTERISTICAS
draw.rectangle([(30, y), (width-30, y+40)], fill=ACCENT_BLUE)
draw.text((50, y+20), "5. CARACTERISTICAS AVANZADAS", fill='white', font=heading_font, anchor="lm")
y += 50

features = [
    "* Calculo dinamico del Saldo (running sum)",
    "* Asignacion inteligente de Fuentes Financieras",
    "* Encabezados repetidos automaticamente",
    "* Conversion segura de datos numericos",
    "* Soporte completo de caracteres UTF-8",
]

for feature in features:
    draw.text((70, y), feature, fill=DARK_BLUE, font=text_font, anchor="lm")
    y += 30

y += 20

# FOOTER
draw.rectangle([(0, height-50), (width, height)], fill=DARK_BLUE)
draw.text((width//2, height-25), "Reportes Presupuestales - Motor PDF ReportLab | Semana 8", 
          fill='white', font=small_font, anchor="mm")

# Guardar
out_name = 'Figura 04 - Diseño de reporte - Visualización interactiva.png'
img.save(out_name)
print(f'OK Imagen PNG creada: {out_name}')
