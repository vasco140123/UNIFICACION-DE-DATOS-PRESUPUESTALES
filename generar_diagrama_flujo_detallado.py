from PIL import Image, ImageDraw, ImageFont
import math

# Generador de diagrama de flujo detallado (Pillow)
# Salida: Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png

W, H = 2800, 2000
bg_color = (255,255,255)
img = Image.new('RGB', (W, H), bg_color)
d = ImageDraw.Draw(img)

# Try to load nice fonts, fallback to default
def load_font(name, size):
    try:
        return ImageFont.truetype(name, size)
    except Exception:
        return ImageFont.load_default()

font_h = load_font('arialbd.ttf', 36)
font_s = load_font('arial.ttf', 20)
font_m = load_font('arial.ttf', 24)

# Styles
primary = (10, 61, 98)      # #0A3D62
accent = (232, 241, 250)     # #E8F1FA
box_fill = (245, 250, 255)
box_outline = (20, 80, 140)
decision_fill = (255, 250, 230)
decision_outline = (180, 140, 20)
arrow_color = (30,30,30)
connector_width = 6
radius = 20

# Helpers
def rounded_rect(draw, xy, r, fill, outline, width=2):
    x0,y0,x1,y1 = xy
    draw.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=width)

def arrow(draw, p_from, p_to, color=(0,0,0), width=4, head=18):
    # simple straight arrow
    draw.line([p_from, p_to], fill=color, width=width)
    # head (triangle)
    x1,y1 = p_from
    x2,y2 = p_to
    ang = math.atan2(y2-y1, x2-x1)
    hx = x2 - head*math.cos(ang)
    hy = y2 - head*math.sin(ang)
    left = (hx + head*0.4*math.sin(ang), hy - head*0.4*math.cos(ang))
    right = (hx - head*0.4*math.sin(ang), hy + head*0.4*math.cos(ang))
    draw.polygon([ (x2,y2), left, right ], fill=color)

def diamond(draw, center, w, h, fill, outline, width=2):
    cx,cy = center
    points = [(cx, cy-h/2),(cx+w/2, cy),(cx, cy+h/2),(cx-w/2, cy)]
    draw.polygon(points, fill=fill, outline=outline)

# Header
d.rectangle([(0,0),(W,160)], fill=accent)
d.text((40,28), 'Diagrama de Flujo Detallado — Comparativo: Antes vs. Después', fill=primary, font=font_h)
d.text((40,80), 'Incluye validaciones, checkpoints, decisiones y puntos de unión para un diseño profesional', fill=(60,60,60), font=font_m)

# Panels
pad = 80
panel_w = (W - 3*pad)/2
left_x = pad
right_x = pad*2 + panel_w
top_y = 200
panel_h = H - top_y - 240

# Draw panels background
d.rectangle([(left_x-10, top_y-10),(left_x+panel_w+10, top_y+panel_h+10)], outline=(220,220,220), width=2)

# Left: Antes (manual) - Swimlane sections
d.text((left_x+20, top_y+10), 'ANTES: Proceso Manual', fill=(0,0,0), font=font_m)

lane_h = 120
lanes = ['Operador', 'Hoja Excel', 'Supervisor']
for i, lane in enumerate(lanes):
    y0 = top_y + 60 + i*lane_h
    d.rectangle([(left_x+10, y0),(left_x+panel_w-10, y0+lane_h-10)], outline=(230,230,230), width=2)
    d.text((left_x+20, y0+10), lane, fill=(80,80,80), font=font_s)

# Left boxes with positions
lbx = left_x + 60
lby = top_y + 100
box_w = 420
box_h = 110
spacing_v = 40
steps_antes = [
    ('Recolectar datos', 'Operador'),
    ('Validar y limpiar filas (chequeo manual)', 'Operador'),
    ('Consolidar hojas (multiple tabs)', 'Hoja Excel'),
    ('Revisar cálculos (conciliación)', 'Supervisor'),
    ('Generar reporte (Word/PDF manual)', 'Operador')
]
# Map lane to y offset
lane_positions = { 'Operador': top_y+60, 'Hoja Excel': top_y+60+lane_h, 'Supervisor': top_y+60+2*lane_h }

for i, (title, lane) in enumerate(steps_antes):
    y0 = lane_positions[lane] + 30 + (i%2)*0  # simple local offset
    x0 = lbx
    x1 = x0 + box_w
    y1 = y0 + box_h
    rounded_rect(d, (x0,y0,x1,y1), 14, fill=box_fill, outline=box_outline, width=3)
    d.text((x0+18, y0+18), title, fill=(20,20,20), font=font_s)

# Connectors left (manual straight chain with decision)
# From Recolectar -> Validar
arrow(d, (lbx+box_w, top_y+100+box_h/2), (lbx+box_w+90, top_y+100+box_h/2), color=arrow_color, width=6)
# A decision
diamond_center = (lbx+box_w+200, top_y+100+box_h/2)
diamond(d, diamond_center, 160, 110, fill=decision_fill, outline=decision_outline)
d.text((diamond_center[0]-36, diamond_center[1]-12), 'OK?', fill=(60,60,60), font=font_s)
# Yes -> Consolidar
arrow(d, (diamond_center[0]+80, diamond_center[1]), (right_x-40, diamond_center[1]), color=arrow_color, width=6)

# Right: Despues (automatizado)
d.text((right_x+20, top_y+10), 'DESPUÉS: Con Programa Propuesto', fill=(0,0,0), font=font_m)

# Right flow boxes (vertical)
rbx = right_x + 80
rby = top_y + 120
r_box_w = 520
r_box_h = 120
steps_despues = [
    'Importación automática (Excel/CSV)',
    'ETL: Normalización y tipado (Pandas)',
    'Checks automáticos y reglas de validación',
    'Decisiones automáticas con logs (reintentos / alertas)',
    'Generación automática: PDF/Word (ReportLab / python-docx)',
    'Publicación y exportación (PDF, XLSX, CSV)'
]
for i, text in enumerate(steps_despues):
    x0 = rbx
    y0 = rby + i*(r_box_h+40)
    x1 = x0 + r_box_w
    y1 = y0 + r_box_h
    rounded_rect(d, (x0,y0,x1,y1), 16, fill=(235,255,240), outline=(20,120,80), width=3)
    d.text((x0+18, y0+18), text, fill=(10,40,10), font=font_s)
    if i < len(steps_despues)-1:
        arrow(d, (x0 + r_box_w/2, y1), (x0 + r_box_w/2, y1+40), color=arrow_color, width=6)

# Draw connectors from left decision to right ETL start (visual join)
start_etl = (rbx + r_box_w/2, rby + 10)
# Arrow already drawn earlier; add a label
d.text(( (diamond_center[0]+start_etl[0])/2 - 80, diamond_center[1]-36), 'Si OK -> Inicia ETL automática', fill=(50,50,50), font=font_s)

# Add side legend with benefits and metrics
legend_x = left_x + 20
legend_y = H - 180
d.rectangle([(legend_x, legend_y),(legend_x+panel_w-40, legend_y+140)], fill=(250,250,255), outline=(200,200,220))
d.text((legend_x+12, legend_y+10), 'Beneficios del Programa Propuesto', fill=primary, font=font_m)
benefs = [
    '• Tiempo reducido: ≥70% en generación',
    '• Menos errores manuales',
    '• Logs y trazabilidad',
    '• Regeneración rápida de reportes'
]
for i, b in enumerate(benefs):
    d.text((legend_x+18, legend_y+50 + i*26), b, fill=(40,40,40), font=font_s)

# Footer
d.text((40,H-60), 'Archivo generado: generar_diagrama_flujo_detallado.py — Resolución: 2800×2000 px', fill=(90,90,90), font=font_s)

# Save
out = 'Figura 03 - Diagrama de flujo detallado - ETL y validaciones.png'
img.save(out)
print('Generado:', out)
