from PIL import Image, ImageDraw, ImageFont

# Simple script to draw a side-by-side comparative flowchart
# Output: Figura 02 - Diagrama de flujo comparativo - Antes vs Despues.png

W, H = 1400, 900
img = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(img)

# Fonts - fallback to default if truetype not available
try:
    font_h = ImageFont.truetype('arial.ttf', 22)
    font = ImageFont.truetype('arial.ttf', 16)
except Exception:
    font_h = ImageFont.load_default()
    font = ImageFont.load_default()

# Colors
primary = (10, 61, 98)      # #0A3D62
accent = (232, 241, 250)     # #E8F1FA
box_fill = (240, 248, 255)
box_outline = (60, 120, 180)
arrow_color = (50, 50, 50)

# Titles
d.rectangle([(0,0),(W,120)], fill=accent)
d.text((30,20), 'Diagrama de Flujo Comparativo: Antes vs. Después (Programa Propuesto)', fill=primary, font=font_h)
d.text((30,60), 'Fecha de generación: revisa tu informe para la versión final', fill=(80,80,80), font=font)

# Left (Antes)
lx, ly = 60, 160
lw = 620
col_gap = 40

# Draw panel title
d.rectangle([(lx, ly-40),(lx+lw, ly-10)], fill=(255,255,255))
d.text((lx+10, ly-36), 'ANTES: Proceso Manual', fill=(0,0,0), font=font_h)

# Boxes for antes
box_w = 220
box_h = 60
box_x = lx + 40
box_y = ly + 30
steps_antes = [
    'Recolección manual de datos (Excel)',
    'Validación manual y limpieza (operador revisa filas)',
    'Consolidación en hojas separadas',
    'Cálculos y conciliaciones manuales',
    'Generación de reportes en Word/PDF (manual)'
]

for i, text in enumerate(steps_antes):
    x0 = box_x
    y0 = box_y + i*(box_h+30)
    x1 = x0 + box_w
    y1 = y0 + box_h
    d.rectangle([(x0,y0),(x1,y1)], fill=box_fill, outline=box_outline, width=2)
    d.text((x0+10, y0+12), text, fill=(20,20,20), font=font)
    # arrow to next
    if i < len(steps_antes)-1:
        ax = x0 + box_w + 10
        ay = y0 + box_h/2
        d.line([(x1, ay), (x1+30, ay)], fill=arrow_color, width=3)
        d.polygon([(x1+30, ay),(x1+18, ay-8),(x1+18, ay+8)], fill=arrow_color)

# Right (Despues)
rx = lx + lw + col_gap
ry = ly
rw = 640

# Panel title
d.rectangle([(rx, ry-40),(rx+rw, ry-10)], fill=(255,255,255))
d.text((rx+10, ry-36), 'DESPUÉS: Con Programa Propuesto', fill=(0,0,0), font=font_h)

# Boxes for despues
box_x = rx + 40
box_y = ry + 30
steps_despues = [
    'Importación automática desde Excel/CSV',
    'ETL y normalización automática (Pandas)',
    'Validaciones automáticas y alertas',
    'Generación de PDF/Word automatizado (ReportLab/python-docx)',
    'Resumen y exportación (csv/xlsx/pdf)'
]

for i, text in enumerate(steps_despues):
    x0 = box_x
    y0 = box_y + i*(box_h+30)
    x1 = x0 + box_w
    y1 = y0 + box_h
    d.rectangle([(x0,y0),(x1,y1)], fill=(230,255,240), outline=(20,120,80), width=2)
    d.text((x0+10, y0+12), text, fill=(10,40,10), font=font)
    # arrow to next
    if i < len(steps_despues)-1:
        ax = x1
        ay = y0 + box_h/2
        d.line([(x1, ay), (x1+30, ay)], fill=arrow_color, width=3)
        d.polygon([(x1+30, ay),(x1+18, ay-8),(x1+18, ay+8)], fill=arrow_color)

# Add comparison highlights between panels (benefits)
benefits_x = lx + 200
benefits_y = H - 220

d.text((benefits_x, benefits_y-30), 'Beneficios clave al usar el programa:', fill=primary, font=font_h)
benefits = [
    '- Reducción de tiempo (≥70%)',
    '- Menos errores humanos',
    '- Repetibilidad y trazabilidad',
    '- Fácil regeneración del reporte'
]
for i, b in enumerate(benefits):
    d.text((benefits_x, benefits_y + i*24), b, fill=(40,40,40), font=font)

# Footer note
d.text((30, H-40), 'Generado automáticamente. Inserta la imagen en tu informe con título y leyenda.', fill=(80,80,80), font=font)

# Save (file name adapted for report)
out_name = 'Figura 02 - Diagrama de flujo comparativo - Antes vs Despues.png'
img.save(out_name)
print('Generado: ' + out_name)
